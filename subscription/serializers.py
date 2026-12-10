from rest_framework import serializers
from .models import Subscription, Package
from clients.serializers import ClientSerializer


class SubscriptionSerializer(serializers.ModelSerializer):
    client_details = ClientSerializer(source='client', read_only=True) 

    class Meta:
        model = Subscription
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def create(self, validated_data):
        return super().create(validated_data)

    # def update(self, instance, validated_data):
    #     agent_id = validated_data.pop('agent_id', None)
    #     if agent_id:
    #         try:
    #             agent = Agent.objects.get(agent_id=agent_id)
    #             validated_data['agent'] = agent
    #         except Agent.DoesNotExist:
    #             raise serializers.ValidationError({"agent_id": "Agent avec cet ID n'existe pas."})
    #     return super().update(instance, validated_data)
    

class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')
