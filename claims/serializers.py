from rest_framework import serializers
from .models import Claim, ClaimEvidence
from accounts.serializers import UserSerializer
from hospitals.serializers import HospitalSerializer, DiseaseSerializer
from accounts.serializers import UserSerializer

class ClaimEvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClaimEvidence
        fields = '__all__'
        read_only_fields = ('uploaded_at',)


class ClaimSerializer(serializers.ModelSerializer):
    client_details = UserSerializer(source='client', read_only=True)
    hospital_details = HospitalSerializer(source='hospital', read_only=True)
    disease_details = DiseaseSerializer(source='disease', read_only=True)
    submitted_by_details = UserSerializer(source='submitted_by', read_only=True)
    reviewed_by_details = UserSerializer(source='reviewed_by', read_only=True)
    evidences = ClaimEvidenceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Claim
        fields = '__all__'
        read_only_fields = ('claim_number', 'created_at', 'updated_at')
