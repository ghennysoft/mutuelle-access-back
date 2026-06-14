from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Hospital, Disease, HospitalDisease
from .serializers import HospitalSerializer, DiseaseSerializer

class HospitalViewSet(viewsets.ModelViewSet):
    queryset = Hospital.objects.filter(is_active=True)
    serializer_class = HospitalSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['type', 'speciality']
    search_fields = ['name', 'address', 'contact_person']


class DiseaseViewSet(viewsets.ModelViewSet):
    queryset = Disease.objects.filter(is_covered=True)
    serializer_class = DiseaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code', 'category']


# class HospitalDiseaseViewSet(viewsets.ModelViewSet):
#     queryset = HospitalDisease.objects.all()
#     serializer_class = HospitalDiseaseSerializer
#     permission_classes = [permissions.IsAuthenticated]
#     filter_backends = [DjangoFilterBackend]
#     filterset_fields = ['hospital', 'disease', 'covered']