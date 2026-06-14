from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, permissions, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q
from .models import Client, ClientHistory
from .serializers import ClientSerializer, ClientHistorySerializer

class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['created_by', 'is_active']
    ordering_fields = ['created_at']
    search_fields = ['first_name', 'last_name', 'unique_id']
    # ordering_fields = ['registration_date', 'activation_date', 'user__first_name']
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Client.objects.all()
        elif user.role == 'agent':
            return Client.objects.filter(created_by=user)
        
    # Ajoutez cette méthode pour la recherche
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.GET.get('q', '')
        if not query:
            return Response([])
        
        # Filtrage selon les permissions de l'utilisateur
        clients = self.get_queryset().filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query)
        )
        
        serializer = self.get_serializer(clients, many=True)
        return Response(serializer.data)


class ClientHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ClientHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        client_id = self.kwargs['client_pk']
        return ClientHistory.objects.filter(client_id=client_id)