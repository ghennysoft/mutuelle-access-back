from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Payment, PaymentPlan
from clients.models import Client
from accounts.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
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
            return Payment.objects.filter(client__created_by=user)  # <-- corriger ici
        else:
            return Payment.objects.filter(client__user=user)



class PaymentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        payments = Payment.objects.all()
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class PaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        clientId = Client.objects.get(id=client)
        payments = Payment.objects.filter(client=clientId.unique_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class PaymentClientView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        clientId = Client.objects.get(id=client)
        payments = Payment.objects.filter(client=clientId.unique_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class PaymentAgentView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, agent):
        try:
            user = User.objects.get(id=agent)  # ou unique_id selon ton modèle
        except User.DoesNotExist:
            return Response({"error": "Agent introuvable"}, status=404)

        payments = Payment.objects.filter(agent=user)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
    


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