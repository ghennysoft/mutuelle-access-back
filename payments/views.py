from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Payment, PaymentPlan
from .serializers import PaymentSerializer, PaymentPlanSerializer

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'method', 'client']
    search_fields = ['reference', 'client__first_name', 'client__last_name']
    ordering_fields = ['created_at']
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Payment.objects.all()
        elif user.role == 'agent':
            return Payment.objects.filter(client__agent=user)
        else:
            return Payment.objects.filter(client__user=user)


class PaymentPlanViewSet(viewsets.ModelViewSet):
    queryset = PaymentPlan.objects.all()
    serializer_class = PaymentPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return PaymentPlan.objects.all()
        elif user.role == 'agent':
            return PaymentPlan.objects.filter(client__agent=user)
        else:
            return PaymentPlan.objects.filter(client__user=user)