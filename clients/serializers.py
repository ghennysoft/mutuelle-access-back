from rest_framework import serializers
from .models import Client, ClientHistory
from accounts.serializers import UserSerializer
from accounts.models import User

class ClientSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source='user', read_only=True)
    created_by = serializers.CharField(write_only=True, required=False)  # Champ pour l'écriture
    created_by_details = UserSerializer(source='user', read_only=True)  # Sérialiseur pour l'agent    

    class Meta:
        model = Client
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def create(self, validated_data):
        print("data: ",validated_data)
        created_by = validated_data.pop('created_by', None)
        agent = User.objects.get(id=created_by)
        validated_data['created_by'] = agent
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # created_by = validated_data.pop('created_by', None)
        # if created_by:
        #     try:
        #         agent = Agent.objects.get(created_by=created_by)
        #         validated_data['agent'] = agent
        #     except Agent.DoesNotExist:
        #         raise serializers.ValidationError({"created_by": "Agent avec cet ID n'existe pas."})
        return super().update(instance, validated_data)


class ClientHistorySerializer(serializers.ModelSerializer):
    performed_by_details = UserSerializer(source='performed_by', read_only=True)
    
    class Meta:
        model = ClientHistory
        fields = '__all__'
        read_only_fields = ('created_at',)