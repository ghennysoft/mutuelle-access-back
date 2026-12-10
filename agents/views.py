from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q
from rest_framework.views import APIView
from .models import Agent
from .serializers import AgentSerializer

class AgentViewSet(viewsets.ModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['created_by', 'is_active']
    ordering_fields = ['created_at']
    search_fields = ['first_name', 'last_name', 'agent_id']
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'staff'):
            return Agent.objects.all()
        if user.role == 'manager':
            # Le manager voit sa propre fiche + ses agents
            return Agent.objects.filter(
                Q(user=user) | Q(manager__user=user)
            ).distinct()
        if user.role == 'agent':
            return Agent.objects.filter(user=user)
        return Agent.objects.none()
        
    # Ajoutez cette méthode pour la recherche
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.GET.get('q', '')
        if not query:
            return Response([])
        
        # Filtrage selon les permissions de l'utilisateur
        agents = self.get_queryset().filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query)
        )
        
        serializer = self.get_serializer(agents, many=True)
        return Response(serializer.data)


class AgentView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, user):
        agent = Agent.objects.get(user=user)
        serializer = AgentSerializer(agent)
        return Response(serializer.data)
    
    def patch(self, request, user, format=None):
        try:
            agent_instance = Agent.objects.get(pk=user) 
        except Agent.DoesNotExist:
            return Response({"error": "Agent introuvable"}, status=404)
        
        serializer = AgentSerializer(
            instance=agent_instance, 
            data=request.data,
            partial=True,
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer._errors, status=status.HTTP_400_BAD_REQUEST)
