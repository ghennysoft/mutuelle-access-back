from rest_framework import serializers
from .models import Hospital, Disease
# from diseases.serializers import DiseaseSerializer

class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class DiseaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disease
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


# class HospitalDiseaseSerializer(serializers.ModelSerializer):
#     hospital_details = HospitalSerializer(source='hospital', read_only=True)
#     disease_details = DiseaseSerializer(source='disease', read_only=True)
    
#     class Meta:
#         model = HospitalDisease
#         fields = '__all__'
#         read_only_fields = ('created_at', 'updated_at')
