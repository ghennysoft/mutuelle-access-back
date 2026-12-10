from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models.functions import TruncMonth

from subscription.models import Subscription, Package
from clients.models import Client
from agents.models import Agent
from payments.models import Payment, PaymentHistory

from accounts.serializers import UserSerializer
from clients.serializers import ClientSerializer
from payments.serializers import PaymentSerializer
from subscription.serializers import SubscriptionSerializer



class PaymentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        payments = Payment.objects.all()
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


# views.py
from django.db.models import Sum, Count
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        handlers = {
            'admin':   self._admin,
            'staff':   self._admin,
            'manager': self._manager,
            'agent':   self._agent,
            'client':  self._client,
        }
        handler = handlers.get(user.role, self._default)
        return Response({"role": user.role, **handler(user)})

    # --- Helpers ---
    def _agg(self, qs):
        return qs.aggregate(
            count=Count('id'),
            total=Sum('amount'),
            platform=Sum('platform_amount'),
            agent_comm=Sum('agent_commission'),
            manager_comm=Sum('manager_commission'),
            charges=Sum('charge_amount'),
        )

    def _profile_solde(self, user):
        try:
            return float(Agent.objects.get(user=user).solde)
        except Agent.DoesNotExist:
            return 0.0

    def _trend(self, qs, commission_field="agent_commission"):
        return list(
            qs.annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(total=Sum("amount"), commissions=Sum(commission_field))
            .order_by("month")
        )

    # --- Admin ---
    def _admin(self, user):
        agg = self._agg(Payment.objects.all())
        return {
            "stats": {
                "total_managers": Agent.objects.filter(user__role='manager', is_active=True).count(),
                "total_agents":   Agent.objects.filter(user__role='agent',   is_active=True).count(),
                "total_clients":  Client.objects.filter(is_active=True).count(),
                "total_subscriptions": Subscription.objects.filter(is_active=True).count(),
                "total_packages": Package.objects.filter(is_active=True).count(),
            },
            "finances": {
                "total_collected":     float(agg['total'] or 0),
                "platform_revenue":    float(agg['platform'] or 0),
                "agent_commissions":   float(agg['agent_comm'] or 0),
                "manager_commissions": float(agg['manager_comm'] or 0),
                "total_transactions":  agg['count'] or 0,
                "trend": self._trend(Payment.objects.all()),
            },
            "recent_payments": PaymentSerializer(
                Payment.objects.select_related('client', 'subscription')
                               .order_by('-created_at')[:10], many=True
            ).data,
        }

    # --- Manager ---
    def _manager(self, user):
        my_agents = Agent.objects.filter(created_by=user, user__role='agent')
        agent_users = list(my_agents.values_list('user_id', flat=True))
        my_clients = Client.objects.filter(created_by_id__in=agent_users)

        payments = Payment.objects.filter(manager__user=user)
        agg = self._agg(payments)

        deposits = PaymentHistory.objects.filter(manager=user, action='DEPOT')
        dep = deposits.aggregate(total=Sum('amount'), count=Count('id'))

        return {
            "profile": {"solde": self._profile_solde(user)},
            "stats": {
                "my_agents":  my_agents.count(),
                "my_clients": my_clients.count(),
                "my_active_subscriptions": Subscription.objects
                    .filter(client__in=my_clients, is_active=True).count(),
            },
            "finances": {
                "commissions_earned": float(agg['manager_comm'] or 0),
                "total_handled":      float(agg['total'] or 0),
                "total_transactions": agg['count'] or 0,
                "total_deposited":    float(dep['total'] or 0),
                "deposit_count":      dep['count'] or 0,
                "trend": self._trend(payments, "manager_commission"),
            },
            "recent_payments": PaymentSerializer(
                payments.select_related('client', 'agent')
                        .order_by('-created_at')[:10], many=True
            ).data,
        }

    # --- Agent ---
    def _agent(self, user):
        my_clients = Client.objects.filter(created_by=user)
        payments   = Payment.objects.filter(agent__user=user)
        agg = self._agg(payments)

        deposits = PaymentHistory.objects.filter(agent=user, action='DEPOT')
        dep = deposits.aggregate(total=Sum('amount'), count=Count('id'))

        return {
            "profile": {"solde": self._profile_solde(user)},
            "stats": {
                "my_clients": my_clients.count(),
                "my_active_subscriptions": Subscription.objects
                    .filter(client__in=my_clients, is_active=True).count(),
            },
            "finances": {
                "commissions_earned": float(agg['agent_comm'] or 0),
                "total_collected":    float(agg['total'] or 0),
                "total_transactions": agg['count'] or 0,
                "total_deposited":    float(dep['total'] or 0),
                "deposit_count":      dep['count'] or 0,
                "trend": self._trend(payments, "agent_commission"),
            },
            "recent_payments": PaymentSerializer(
                payments.select_related('client').order_by('-created_at')[:10], many=True
            ).data,
        }

    # --- Client ---
    def _client(self, user):
        subs = Subscription.objects.filter(client__user=user)
        pays = Payment.objects.filter(client__user=user)
        agg  = self._agg(pays)

        return {
            "stats": {
                "my_subscriptions":     subs.count(),
                "active_subscriptions": subs.filter(is_active=True).count(),
                "my_payments_count":    agg['count'] or 0,
            },
            "finances": {"total_paid": float(agg['total'] or 0), "trend": self._trend(pays)},
            "subscriptions": SubscriptionSerializer(
                subs.select_related('package__assurance_type'), many=True
            ).data,
            "recent_payments": PaymentSerializer(
                pays.order_by('-created_at')[:10], many=True
            ).data,
        }

    def _default(self, user):
        return {"stats": {}, "finances": {}}
