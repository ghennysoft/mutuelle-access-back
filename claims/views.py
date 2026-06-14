from rest_framework import viewsets, permissions, filters, status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Claim, ClaimEvidence
from .serializers import ClaimSerializer, ClaimEvidenceSerializer

class ClaimViewSet(viewsets.ModelViewSet):
    queryset = Claim.objects.all()
    serializer_class = ClaimSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'hospital', 'disease', 'client']
    search_fields = ['claim_number', 'client__user__first_name', 'client__user__last_name']
    ordering_fields = ['created_at', 'date_of_incident', 'amount_claimed']
    
    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Claim.objects.all()
        elif user.role == 'agent':
            return Claim.objects.filter(client__agent=user)
        else:
            return Claim.objects.filter(client__user=user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        claim = self.get_object()
        if request.user.role not in ['admin', 'manager']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        claim.status = 'approved'
        claim.reviewed_by = request.user
        claim.save()
        
        serializer = self.get_serializer(claim)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        claim = self.get_object()
        if request.user.role not in ['admin', 'manager']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        claim.status = 'rejected'
        claim.reviewed_by = request.user
        claim.save()
        
        serializer = self.get_serializer(claim)
        return Response(serializer.data)


class ClaimEvidenceViewSet(viewsets.ModelViewSet):
    serializer_class = ClaimEvidenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        claim_id = self.kwargs['claim_pk']
        return ClaimEvidence.objects.filter(claim_id=claim_id)
    
    def perform_create(self, serializer):
        claim_id = self.kwargs['claim_pk']
        serializer.save(claim_id=claim_id)