from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.views import APIView
from rest_framework.response import Response

from accounts.models import User
from clients.models import Client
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
        users = User.objects.all()
        clients = Client.objects.all()
        payments = Payment.objects.all()

        users_data = UserSerializer(users, many=True).data
        clients_data = ClientSerializer(clients, many=True).data
        payments_data = PaymentSerializer(payments, many=True).data

        return Response({
            "users": users_data,
            "clients": clients_data,
            "payments": payments_data
        })
