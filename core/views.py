from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.views import APIView
from rest_framework.response import Response

from accounts.models import User
from clients.models import Client
from agents.models import Agent
from payments.models import Payment

from accounts.serializers import UserSerializer
from clients.serializers import ClientSerializer
from payments.serializers import PaymentSerializer



class PaymentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        payments = Payment.objects.all()
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class CoreView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        agent = Agent.objects.get(user=request.user)
        agents = Agent.objects.all()
        clients = Client.objects.filter(created_by=request.user)
        payments = Payment.objects.all()

        agents_data = UserSerializer(agents, many=True).data
        clients_data = ClientSerializer(clients, many=True).data
        payments_data = PaymentSerializer(payments, many=True).data

        return Response({
            "agents": agents_data,
            "clients": clients_data,
            "payments": payments_data
        })
