from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Payment, Deposit, PaymentHistory
from .serializers import PaymentSerializer, DepositSerializer, PaymentHistorySerializer

from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from datetime import datetime


class DepositViewSet(viewsets.ModelViewSet):
    queryset = Deposit.objects.select_related('beneficiary__user', 'initiated_by')
    serializer_class = DepositSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        u = self.request.user
        if u.role in ('admin', 'staff'):
            return self.queryset
        if u.role == 'manager':
            return self.queryset.filter(
                Q(beneficiary__manager__user=u) | Q(initiated_by=u)
            ).distinct()
        if u.role == 'agent':
            return self.queryset.filter(beneficiary__user=u)
        return Deposit.objects.none()

    @action(detail=False, methods=['get'], url_path='beneficiaries')
    def beneficiaries(self, request):
        """
        Retourne la liste des agents que l'utilisateur peut créditer.
        - Admin/staff → tous les managers
        - Manager     → ses agents
        - Agent/client → liste vide (pas de dépôt possible)
        """
        from agents.models import Agent
        from agents.serializers import AgentSerializer

        u = request.user
        if u.role in ('admin', 'staff'):
            qs = Agent.objects.filter(user__role='manager', is_active=True).select_related('user')
        elif u.role == 'manager':
            qs = Agent.objects.filter(
                manager__user=u, user__role='agent', is_active=True
            ).select_related('user')
        else:
            qs = Agent.objects.none()
        return Response(AgentSerializer(qs, many=True, context={'request': request}).data)

    def perform_create(self, serializer):
        if self.request.user.role not in ('admin', 'staff', 'manager'):
            raise PermissionDenied("Votre rôle ne permet pas d'effectuer un dépôt.")
        serializer.save()


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related('client', 'agent__user', 'manager__user', 'subscription')
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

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
        """Indicateurs financiers affichés au-dessus du tableau, selon le rôle."""
        from .models import Agent, Client, Payment, Deposit, Subscription
        u = request.user
        now = timezone.now()
        m0 = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        if u.role in ('admin', 'staff'):
            pays = Payment.objects.all()
            all_agents = Agent.objects.filter(is_active=True)
            return Response({
                "revenue_total":   pays.aggregate(s=Sum('amount'))['s'] or 0,
                "revenue_month":   pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "solde_total":     all_agents.aggregate(s=Sum('solde'))['s'] or 0,
                "commissions_month": pays.filter(created_at__gte=m0).aggregate(
                    s=Sum('agent_commission') + Sum('manager_commission'))['s'] or 0,
                "platform_month":  pays.filter(created_at__gte=m0).aggregate(s=Sum('platform_amount'))['s'] or 0,
                "deposits_month":  Deposit.objects.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "agents_count":    all_agents.filter(user__role='agent').count(),
                "managers_count":  all_agents.filter(user__role='manager').count(),
                "clients_count":   Client.objects.filter(is_active=True).count(),
                "payments_month":  pays.filter(created_at__gte=m0).count(),
            })

        if u.role == 'manager':
            me = Agent.objects.filter(user=u).first()
            pays = Payment.objects.filter(manager__user=u)
            dep  = Deposit.objects.filter(initiated_by=u)
            return Response({
                "solde":             me.solde if me else 0,
                "revenue_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "commissions_month": pays.filter(created_at__gte=m0).aggregate(s=Sum('manager_commission'))['s'] or 0,
                "deposits_month":    dep.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_month":    pays.filter(created_at__gte=m0).count(),
                "agents_count":      Agent.objects.filter(manager__user=u).count(),
            })

        if u.role == 'agent':
            me = Agent.objects.filter(user=u).first()
            pays = Payment.objects.filter(agent__user=u)
            dep  = Deposit.objects.filter(beneficiary__user=u)
            return Response({
                "solde":             me.solde if me else 0,
                "revenue_month":     pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "commissions_month": pays.filter(created_at__gte=m0).aggregate(s=Sum('agent_commission'))['s'] or 0,
                "deposits_month":    dep.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_month":    pays.filter(created_at__gte=m0).count(),
                "clients_count":     Client.objects.filter(created_by=u).count(),
            })

        if u.role == 'client':
            pays = Payment.objects.filter(client__user=u)
            return Response({
                "total_paid":    pays.aggregate(s=Sum('amount'))['s'] or 0,
                "paid_month":    pays.filter(created_at__gte=m0).aggregate(s=Sum('amount'))['s'] or 0,
                "payments_count": pays.count(),
                "subscriptions_active": Subscription.objects.filter(
                    client__user=u, is_active=True).count(),
            })
        return Response({})

    @action(detail=False, methods=['get'])
    def transactions(self, request):
        """
        Liste unifiée (dépôts + paiements) filtrable par ?tab=all|managers|agents|clients
        Retourne uniquement ce que le rôle peut voir, avec anonymisation client.
        """
        from .models import Deposit, Payment
        from .serializers import DepositSerializer, PaymentSerializer

        u = request.user
        tab = request.query_params.get('tab', 'all')
        out = []

        # ---- Dépôts ----
        dep_qs = DepositViewSet().get_queryset() if False else Deposit.objects.none()
        if u.role in ('admin', 'staff'):
            dep_qs = Deposit.objects.all()
        elif u.role == 'manager':
            dep_qs = Deposit.objects.filter(initiated_by=u)

        if tab in ('all', 'managers', 'agents'):
            for d in dep_qs.select_related('beneficiary__user', 'initiated_by'):
                if tab == 'managers' and d.source != 'admin_to_manager':    continue
                if tab == 'agents'   and d.source != 'manager_to_agent':    continue
                out.append({
                    'id': str(d.id),
                    'type': 'deposit',
                    'reference': d.reference,
                    'amount': d.amount,
                    'status': 'completed',
                    'created_at': d.created_at,
                    'beneficiary_name': f"{d.beneficiary.first_name} {d.beneficiary.last_name}".strip(),
                    'beneficiary_role': d.beneficiary.user.role,
                    'initiator_name': d.initiated_by.email,
                    'method': d.method,
                })

        # ---- Paiements ----
        pay_qs = Payment.objects.none()
        if u.role in ('admin', 'staff'):
            pay_qs = Payment.objects.all()
        elif u.role == 'manager':
            pay_qs = Payment.objects.filter(manager__user=u)
        elif u.role == 'agent':
            pay_qs = Payment.objects.filter(agent__user=u)
        elif u.role == 'client':
            pay_qs = Payment.objects.filter(client__user=u)

        if tab in ('all', 'agents', 'clients'):
            for p in pay_qs.select_related('client', 'agent__user'):
                if tab == 'agents'  and u.role == 'admin': continue   # ici les vues « agents » = dépôts
                if tab == 'managers': continue                        # pas de paiement catégorie « managers »

                # Anonymisation : manager/agent ne voit pas l'identité client
                show_real = u.role in ('admin', 'staff', 'client')
                client_display = (
                    f"{p.client.first_name or ''} {p.client.last_name or ''}".strip()
                    if show_real and p.client else f"Client #{p.reference[-4:]}"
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
    


class PaymentHistoryViewSet(viewsets.ModelViewSet):
    queryset = PaymentHistory.objects.all()
    serializer_class = PaymentHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'staff']:
            return PaymentHistory.objects.all()
        elif user.role == 'agent':
            return PaymentHistory.objects.filter(client__agent=user)
        else:
            return PaymentHistory.objects.filter(client__user=user)