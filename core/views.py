from rest_framework.views import APIView
from rest_framework import permissions
from rest_framework.response import Response

from accounts.models import User
from clients.models import Client
from payments.models import Payment


class CoreView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        agent = User.objects.all()
        client = Client.objects.all()
        payment = Payment.objects.all()
        return Response({agent, client, payment})

