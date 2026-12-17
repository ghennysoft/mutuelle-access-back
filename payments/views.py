from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Payment, Deposit, PaymentHistory
from .serializers import PaymentSerializer, DepositSerializer, PaymentHistorySerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django_filters import rest_framework as df_filters

from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response
from datetime import datetime
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth, TruncYear


class DepositViewSet(viewsets.ModelViewSet):
    queryset = Deposit.objects.select_related('beneficiary__user', 'initiated_by')
    serializer_class = DepositSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']
    filter_backends = [DjangoFilterBackend]              # ← AJOUT
    filterset_fields = ['source', 'beneficiary', 'initiated_by']  # ← AJOUT

    def get_queryset(self):
        u = self.request.user
        if u.role in ('admin', 'staff'):
            return self.queryset
        if u.role == 'manager':
            return self.queryset.filter(Q(initiated_by=u) | Q(beneficiary__user=u))
        if u.role == 'agent':
            return self.queryset.filter(beneficiary__user=u)
        return Deposit.objects.none()

    @action(detail=False, methods=['get'], url_path='beneficiaries')
    def beneficiaries(self, request):
        """
        - admin/staff : tous les managers
        - manager     : UNIQUEMENT ses propres agents (via Agent.manager)
        - autres      : liste vide
        """
        from agents.models import Agent
        from agents.serializers import AgentSerializer

        u = request.user
        if u.role in ('admin', 'staff'):
            qs = Agent.objects.filter(user__role='manager', is_active=True)
        elif u.role == 'manager':
            manager_agent = Agent.objects.filter(user=u).first()
            if not manager_agent:
                return Response([])
            qs = Agent.objects.filter(
                manager=manager_agent,
                user__role='agent',
                is_active=True,
            )
        else:
            qs = Agent.objects.none()
        return Response(AgentSerializer(qs, many=True).data)

    def perform_create(self, serializer):
        if self.request.user.role not in ('admin', 'staff', 'manager'):
            raise PermissionDenied("Rôle non autorisé.")
        serializer.save()


# --- Filtre custom qui accepte l'UUID Client.id malgré to_field='client_id' ---
class PaymentFilter(df_filters.FilterSet):
    client = df_filters.UUIDFilter(field_name='client__id')   # ← lookup par UUID
    agent  = df_filters.UUIDFilter(field_name='agent__id')
    manager = df_filters.UUIDFilter(field_name='manager__id')

    class Meta:
        model = Payment
        fields = ['status', 'method']

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related(
        'client', 'agent__user', 'manager__user', 'subscription'
    )
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = PaymentFilter          # ← remplace filterset_fields

    def get_queryset(self):
        u = self.request.user
        if u.role in ('admin', 'staff'):
            return self.queryset
        if u.role == 'manager':
            return self.queryset.filter(manager__user=u)
        if u.role == 'agent':
            return self.queryset.filter(agent__user=u)
        if u.role == 'client':
            return self.queryset.filter(client__user=u)
        return Payment.objects.none()

    def perform_create(self, serializer):
        u = self.request.user
        if u.role not in ('agent', 'admin', 'staff'):
            raise PermissionDenied("Seul un agent peut initier un paiement client.")
        serializer.save()

    @action(detail=False, methods=['get'])
    def stats(self, request):
        from .models import Agent, Client, Payment, Deposit, Subscription
        u = request.user
        now = timezone.now()
        m0 = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        if u.role in ('admin', 'staff'):
            from agents.models import Agent
            from clients.models import Client
            from subscription.models import Package, Subscription

            pays = Payment.objects.all()
            now = timezone.now()
            m0 = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

            # 🔑 Comptage robuste
            # Managers = agents sans manager au-dessus (racine de hiérarchie)
            # Agents   = agents avec un manager parent
            managers_qs = Agent.objects.filter(is_active=True, manager__isnull=True)
            agents_qs   = Agent.objects.filter(is_active=True, manager__isnull=False)
            clients_qs  = Client.objects.all()   # is_active peut être False par défaut, on compte tout

            # Top 5 agents par collecte
            top_agents = (
                Payment.objects
                .values('agent__first_name', 'agent__last_name')
                .annotate(total=Sum('amount'), count=Count('id'))
                .order_by('-total')[:5]
            )

            # Packages avec compteur de souscriptions
            packages_data = [
                {
                    "id": str(p.id),
                    "name": p.name,
                    "amount": float(p.amount),
                    "currency": p.currency,
                    "frequency": p.frequency,
                    "plafond": p.plafond,
                    "subscriptions_count": Subscription.objects.filter(package=p).count(),
                    "active_subscriptions": Subscription.objects.filter(
                        package=p, is_active=True).count(),
                }
                for p in Package.objects.filter(is_active=True).order_by('-created_at')
            ]

            return Response({
                "revenue_total":     pays.aggregate(s=Sum('amount'))['s'] or 0,
                "revenue_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "charges_total":     pays.aggregate(s=Sum('charge_amount'))['s'] or 0,       # ← NEW
                "charges_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('charge_amount'))['s'] or 0,  # ← NEW
                "solde_total":       Agent.objects.aggregate(s=Sum('solde'))['s'] or 0,
                "commissions_total": pays.aggregate(
                    s=Sum('agent_commission') + Sum('manager_commission'))['s'] or 0,
                "platform_total":    pays.aggregate(s=Sum('platform_amount'))['s'] or 0,
                "deposits_month":    Deposit.objects.filter(created_at__gte=m0)
                                        .aggregate(s=Sum('amount'))['s'] or 0,
                "agents_count":      agents_qs.count(),
                "managers_count":    managers_qs.count(),
                "clients_count":     clients_qs.count(),
                "active_clients":    clients_qs.filter(is_active=True).count(),
                "subscriptions_count": Subscription.objects.count(),
                "active_subscriptions": Subscription.objects.filter(is_active=True).count(),
                "payments_month":    pays.filter(created_at__gte=m0).count(),
                "top_agents":        list(top_agents),
                "packages":          packages_data,
            })

        if u.role == 'manager':
            me = Agent.objects.filter(user=u).first()
            pays = Payment.objects.filter(manager__user=u)
            dep  = Deposit.objects.filter(initiated_by=u)
            return Response({
                "solde":             me.solde if me else 0,
                "commission_solde":  me.commission_solde if me else 0,
                "revenue_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "commissions_total": pays.aggregate(s=Sum('manager_commission'))['s'] or 0,   # ← TOTAL
                "deposits_month":    dep.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_month":    pays.filter(created_at__gte=m0).count(),
                "agents_count":      Agent.objects.filter(manager=me).count() if me else 0,
            })

        if u.role == 'agent':
            me = Agent.objects.filter(user=u).first()
            pays = Payment.objects.filter(agent__user=u)
            dep  = Deposit.objects.filter(beneficiary__user=u)
            return Response({
                "solde":             me.solde if me else 0,
                "revenue_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "commissions_total": pays.aggregate(s=Sum('agent_commission'))['s'] or 0,   # ← TOTAL
                "deposits_month":    dep.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_month":    pays.filter(created_at__gte=m0).count(),
                "clients_count":     Client.objects.filter(created_by=u).count(),
            })

        if u.role == 'client':
            pays = Payment.objects.filter(client__user=u)
            return Response({
                "total_paid":           pays.aggregate(s=Sum('amount'))['s'] or 0,
                "paid_month":           pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_count":       pays.count(),
                "subscriptions_active": Subscription.objects.filter(client__user=u, is_active=True).count(),
            })
        return Response({})

    @action(detail=False, methods=['get'])
    def transactions(self, request):
        """
        Retourne une liste unifiée (dépôts + paiements), filtrée par ?tab=
        selon le rôle. Les identités clients sont masquées pour manager/agent.
        """
        from .models import Deposit, Payment
        u = request.user
        tab = request.query_params.get('tab', 'all')
        out = []

        # ---------- DÉPÔTS ----------
        if u.role in ('admin', 'staff'):
            dep_qs = Deposit.objects.all()
            dep_filter = {
                'all':        Q(),
                'managers':   Q(source='admin_to_manager'),
                'agents':     Q(source='manager_to_agent'),
                'clients':    Q(pk__in=[]),   # pas de dépôt client
            }[tab]
        elif u.role == 'manager':
            dep_qs = Deposit.objects.filter(initiated_by=u)
            dep_filter = {'all': Q(), 'agents': Q(), 'clients': Q(pk__in=[])}.get(tab, Q())
        elif u.role == 'agent':
            dep_qs = Deposit.objects.filter(beneficiary__user=u)
            dep_filter = {'all': Q(), 'agents': Q(), 'clients': Q(pk__in=[])}.get(tab, Q())
        else:
            dep_qs = Deposit.objects.none()
            dep_filter = Q()

        for d in dep_qs.filter(dep_filter).select_related('beneficiary__user', 'initiated_by'):
            out.append({
                'id': str(d.id),
                'type': 'deposit',
                'source': d.source,
                'reference': d.reference,
                'amount': d.amount,
                'status': 'completed',
                'created_at': d.created_at,
                'beneficiary_name': f"{d.beneficiary.first_name} {d.beneficiary.last_name}".strip(),
                'beneficiary_role': d.beneficiary.user.role,
                'initiator_name': d.initiated_by.email,
                'method': d.method,
            })

        # ---------- PAIEMENTS ----------
        if u.role in ('admin', 'staff'):
            pay_qs = Payment.objects.all()
            pay_filter = {'all': Q(), 'managers': Q(pk__in=[]),
                          'agents': Q(), 'clients': Q()}[tab]
        elif u.role == 'manager':
            pay_qs = Payment.objects.filter(manager__user=u)
            pay_filter = {'all': Q(), 'agents': Q(pk__in=[]), 'clients': Q()}.get(tab, Q())
        elif u.role == 'agent':
            pay_qs = Payment.objects.filter(agent__user=u)
            pay_filter = {'all': Q(), 'agents': Q(pk__in=[]), 'clients': Q()}.get(tab, Q())
        elif u.role == 'client':
            pay_qs = Payment.objects.filter(client__user=u)
            pay_filter = Q()
        else:
            pay_qs = Payment.objects.none()
            pay_filter = Q()

        show_real_client = u.role in ('admin', 'staff', 'client')

        for p in pay_qs.filter(pay_filter).select_related('client', 'agent__user'):
            client_display = (
                f"{p.client.first_name or ''} {p.client.last_name or ''}".strip()
                if show_real_client and p.client
                else f"Client #{p.reference[-4:]}"
            )
            out.append({
                'id': str(p.id),
                'type': 'payment',
                'reference': p.reference,
                'amount': p.amount,
                'status': p.status,
                'created_at': p.created_at,
                'client_display': client_display,
                'agent_name': f"{p.agent.first_name} {p.agent.last_name}".strip() if p.agent else '—',
                'method': p.method,
            })

        out.sort(key=lambda x: x['created_at'], reverse=True)
        return Response(out)
    
    # @action(detail=False, methods=['get'])
    # def transactions(self, request):
    #     """
    #     Liste unifiée (dépôts + paiements) filtrable par ?tab=all|managers|agents|clients
    #     Retourne uniquement ce que le rôle peut voir, avec anonymisation client.
    #     """
    #     from .models import Deposit, Payment
    #     from .serializers import DepositSerializer, PaymentSerializer

    #     u = request.user
    #     tab = request.query_params.get('tab', 'all')
    #     out = []

    #     # ---- Dépôts ----
    #     dep_qs = DepositViewSet().get_queryset() if False else Deposit.objects.none()
    #     if u.role in ('admin', 'staff'):
    #         dep_qs = Deposit.objects.all()
    #     elif u.role == 'manager':
    #         dep_qs = Deposit.objects.filter(initiated_by=u)

    #     if tab in ('all', 'managers', 'agents'):
    #         for d in dep_qs.select_related('beneficiary__user', 'initiated_by'):
    #             if tab == 'managers' and d.source != 'admin_to_manager':    continue
    #             if tab == 'agents'   and d.source != 'manager_to_agent':    continue
    #             out.append({
    #                 'id': str(d.id),
    #                 'type': 'deposit',
    #                 'reference': d.reference,
    #                 'amount': d.amount,
    #                 'status': 'completed',
    #                 'created_at': d.created_at,
    #                 'beneficiary_name': f"{d.beneficiary.first_name} {d.beneficiary.last_name}".strip(),
    #                 'beneficiary_role': d.beneficiary.user.role,
    #                 'initiator_name': d.initiated_by.email,
    #                 'method': d.method,
    #             })

    #     # ---- Paiements ----
    #     pay_qs = Payment.objects.none()
    #     if u.role in ('admin', 'staff'):
    #         pay_qs = Payment.objects.all()
    #     elif u.role == 'manager':
    #         pay_qs = Payment.objects.filter(manager__user=u)
    #     elif u.role == 'agent':
    #         pay_qs = Payment.objects.filter(agent__user=u)
    #     elif u.role == 'client':
    #         pay_qs = Payment.objects.filter(client__user=u)

    #     if tab in ('all', 'agents', 'clients'):
    #         for p in pay_qs.select_related('client', 'agent__user'):
    #             if tab == 'agents'  and u.role == 'admin': continue   # ici les vues « agents » = dépôts
    #             if tab == 'managers': continue                        # pas de paiement catégorie « managers »

    #             # Anonymisation : manager/agent ne voit pas l'identité client
    #             show_real = u.role in ('admin', 'staff', 'client')
    #             client_display = (
    #                 f"{p.client.first_name or ''} {p.client.last_name or ''}".strip()
    #                 if show_real and p.client else f"Client #{p.reference[-4:]}"
    #             )
    #             out.append({
    #                 'id': str(p.id),
    #                 'type': 'payment',
    #                 'reference': p.reference,
    #                 'amount': p.amount,
    #                 'status': p.status,
    #                 'created_at': p.created_at,
    #                 'client_display': client_display,
    #                 'agent_name': f"{p.agent.first_name} {p.agent.last_name}".strip() if p.agent else '—',
    #                 'method': p.method,
    #             })

    #     out.sort(key=lambda x: x['created_at'], reverse=True)
    #     return Response(out)
    

class PaymentHistoryViewSet(viewsets.ModelViewSet):
    queryset = PaymentHistory.objects.select_related(
        'agent', 'manager', 'client', 'reference'
    )
    serializer_class = PaymentHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['action', 'agent', 'manager', 'client']
    ordering_fields = ['created_at']

    def get_queryset(self):
        u = self.request.user
        if u.role in ('admin', 'staff'):
            return self.queryset
        if u.role == 'manager':
            return self.queryset.filter(Q(manager=u) | Q(agent=u))
        if u.role == 'agent':
            return self.queryset.filter(agent=u)
        # client
        return self.queryset.filter(client__user=u)


def _empty_total():
    return {"deposits": 0.0, "deposit_count": 0,
            "collections": 0.0, "payment_count": 0, "commissions": 0.0}

@action(detail=False, methods=['get'], url_path='history-summary')
def history_summary(self, request):
    """
    Retourne une série temporelle groupée par `period` avec :
      - totals par bloc (deposits, collections, commissions, counts)
      - grand_total global
    Périodes : day (défaut), week, month, year, all
    """
    period = request.query_params.get('period', 'day')
    if period not in ('day', 'week', 'month', 'year', 'all'):
        return Response({"detail": "Période invalide."}, status=400)

    u = request.user

    # --- Scope par rôle ---
    if u.role in ('admin', 'staff'):
        pays = Payment.objects.all()
        deps = Deposit.objects.all()
    elif u.role == 'manager':
        pays = Payment.objects.filter(manager__user=u)
        deps = Deposit.objects.filter(initiated_by=u)
    elif u.role == 'agent':
        pays = Payment.objects.filter(agent__user=u)
        deps = Deposit.objects.filter(beneficiary__user=u)
    elif u.role == 'client':
        pays = Payment.objects.filter(client__user=u)
        deps = Deposit.objects.none()
    else:
        return Response({"series": [], "grand_total": _empty_total()})

    # --- Totaux globaux (toujours calculés) ---
    gp = pays.aggregate(
        collections=Sum('amount'),
        commissions=Sum('agent_commission') + Sum('manager_commission'),
        count=Count('id'),
    )
    gd = deps.aggregate(deposits=Sum('amount'), count=Count('id'))

    grand_total = {
        "deposits":      float(gd['deposits'] or 0),
        "deposit_count": gd['count'] or 0,
        "collections":   float(gp['collections'] or 0),
        "payment_count": gp['count'] or 0,
        "commissions":   float(gp['commissions'] or 0),
    }

    # --- Cas spécial : "all" ---
    if period == 'all':
        return Response({
            "period": period,
            "series": [{
                "period_start":  None,
                "period_label":  "Tout",
                "totals":        grand_total,
            }],
            "grand_total": grand_total,
        })

    # --- Groupement ---
    trunc = {
        'day': TruncDay, 'week': TruncWeek,
        'month': TruncMonth, 'year': TruncYear,
    }[period]

    pays_g = list(
        pays.annotate(p=trunc('created_at')).values('p')
            .annotate(
                collections=Sum('amount'),
                commissions=Sum('agent_commission') + Sum('manager_commission'),
                count=Count('id'),
            ).order_by('p')
    )
    deps_g = list(
        deps.annotate(p=trunc('created_at')).values('p')
            .annotate(deposits=Sum('amount'), count=Count('id'))
            .order_by('p')
    )

    merged = {}
    for row in pays_g:
        k = row['p']
        merged.setdefault(k, _empty_total())
        merged[k]['collections']   = float(row['collections'] or 0)
        merged[k]['commissions']   = float(row['commissions'] or 0)
        merged[k]['payment_count'] = row['count']

    for row in deps_g:
        k = row['p']
        merged.setdefault(k, _empty_total())
        merged[k]['deposits']      = float(row['deposits'] or 0)
        merged[k]['deposit_count'] = row['count']

    def label(dt):
        if period == 'day':   return dt.strftime('%d %b %Y')
        if period == 'week':  return f"Semaine du {dt.strftime('%d %b %Y')}"
        if period == 'month': return dt.strftime('%B %Y')
        if period == 'year':  return dt.strftime('%Y')

    series = [
        {
            "period_start": k.isoformat(),
            "period_label": label(k),
            "totals":       merged[k],
        }
        for k in sorted(merged.keys())
    ]

    return Response({
        "period": period,
        "series": series,
        "grand_total": grand_total,
    })
