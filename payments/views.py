from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Payment, PaymentHistory
from clients.models import Client
from agents.models import Agent
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import PaymentSerializer, PaymentHistorySerializer

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'method', 'client', 'agent', 'manager']
    search_fields = ['reference', 'client__first_name', 'client__last_name']
    ordering_fields = ['created_at']
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Payment.objects.all()
        elif user.role == 'manager':
            return Payment.objects.filter(manager__user=user)
        elif user.role == 'agent':
            return Payment.objects.filter(agent__user=user)
        else:
            return Payment.objects.filter(client__user=user)

    # def perform_create(self, serializer):
    #     user = self.request.user
    #     agent = Agent.objects.get(user=user)
    #     # Si c'est un agent qui fait l'action, il est automatiquement défini comme l'agent du dépôt
    #     if user.role == 'agent':
    #         serializer.save(agent=agent, created_by=user)
    #     else:
    #         # Si un admin crée le paiement, il peut spécifier l'agent ou être défini par défaut
    #         agent = serializer.validated_data.get('agent', user)
    #         serializer.save(agent=agent, created_by=user)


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
        payments = Payment.objects.filter(client=clientId.client_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class PaymentAgentView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, agent):
        payments = Payment.objects.filter(agent=agent).order_by('-created_at')
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
    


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