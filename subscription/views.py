from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, permissions, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from .models import Subscription, Package, SubscriptionBeneficiary
from .serializers import SubscriptionBeneficiarySerializer, SubscriptionSerializer, PackageSerializer

class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['package', 'created_at', 'created_by']
    # ordering_fields = ['registration_date', 'activation_date']
    search_fields = ['client__first_name', 'client__last_name', 'unique_id']
    # ordering_fields = ['registration_date', 'activation_date', 'user__first_name']
    
    def get_queryset(self): 
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Subscription.objects.all()
        elif user.role == 'agent':
            return Subscription.objects.filter(created_by=user)
        else:
            return Subscription.objects.filter(user=user)
        
    # Ajoutez cette méthode pour la recherche
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.GET.get('q', '')
        if not query:
            return Response([])
        
        # Filtrage selon les permissions de l'utilisateur
        subscriptions = self.get_queryset().filter(
            Q(client__first_name__icontains=query) | Q(client__last_name__icontains=query)
        )
        
        serializer = self.get_serializer(subscriptions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get', 'post'], url_path='beneficiaries')
    def beneficiaries(self, request, pk=None):
        """
        GET  → liste les bénéficiaires de la souscription
        POST → ajoute un bénéficiaire
        Autorisé : admin/staff, agent propriétaire du client, client propriétaire
        """
        sub = self.get_object()

        # Vérification d'appartenance
        u = request.user
        if u.role in ('admin', 'staff'):
            pass
        elif u.role == 'agent' and sub.client.created_by_id != u.id:
            raise PermissionDenied("Cette souscription n'est pas liée à vos clients.")
        elif u.role == 'client' and sub.client.user_id != u.id:
            raise PermissionDenied("Cette souscription ne vous appartient pas.")
        elif u.role == 'manager':
            raise PermissionDenied("Un manager ne gère pas directement les bénéficiaires.")
        else:
            raise PermissionDenied("Action non autorisée.")

        if request.method == 'GET':
            qs = sub.beneficiaries.all()
            return Response(SubscriptionBeneficiarySerializer(qs, many=True).data)

        # POST
        s = SubscriptionBeneficiarySerializer(
            data=request.data,
            context={'subscription_id': sub.id},
        )
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data, status=201)


class SubscriptionBeneficiaryViewSet(viewsets.ModelViewSet):
    queryset = SubscriptionBeneficiary.objects.all()
    serializer_class = SubscriptionBeneficiarySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        u = self.request.user
        if u.role in ('admin', 'staff'):
            return self.queryset
        if u.role == 'agent':
            return self.queryset.filter(subscription__client__created_by=u)
        if u.role == 'client':
            return self.queryset.filter(subscription__client__user=u)
        return SubscriptionBeneficiary.objects.none()

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()

class SubscriptionView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, client):
        subscriptions = Subscription.objects.get(client=client)
        serializer = SubscriptionSerializer(subscriptions)
        return Response(serializer.data)
    
    # def post(self, request):
    #     serializer = SubscriptionSerializer(data=request.data)
    #     if serializer.is_valid():
    #         user = serializer.validated_data['user']
    #         refresh = RefreshToken.for_user(user)
            
    #         user_data = SubscriptionSerializer(user).data
            
    #         return Response({
    #             'user': user_data,
    #             'refresh': str(refresh),
    #             'access': str(refresh.access_token)
    #         })
    #     return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)
    
    # def put(self, request):
    #     serializer = SubscriptionSerializer(request.user, data=request.data, partial=True)
    #     if serializer.is_valid():
    #         serializer.save()
    #         return Response(serializer.data)
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PackageViewSet(viewsets.ModelViewSet):
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Package.objects.all()