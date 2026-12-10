from rest_framework import serializers
from .models import Payment, PaymentHistory
from agents.serializers import AgentSerializer
from clients.models import Client
from subscription.serializers import SubscriptionSerializer
from clients.serializers import ClientSerializer

class PaymentSerializer(serializers.ModelSerializer):
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    client_details = ClientSerializer(source='client', read_only=True)
    agent_details = AgentSerializer(source='agent', read_only=True)
    
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = (
            'created_at', 
            'updated_at', 
            'charge_amount',
            'platform_amount', 
            'agent_commission',
            'manager_commission',
            'agent',
            'manager',
            'created_by'
        )

    def create(self, validated_data):
        code = validated_data.pop('code', None)
        if code:
            try:
                # Vérifiez si le champ sur Client est 'unique_id' ou 'client_id'
                client = Client.objects.get(client_id=code) 
                validated_data['client'] = client
            except Client.DoesNotExist:
                raise serializers.ValidationError({"code": "Un client avec cet ID n'existe pas."})
        
        # if not validated_data.get('client'):
        #     raise serializers.ValidationError({"client": "Vous devez fournir un client ou un code client valide."})

        return super().create(validated_data)


class PaymentHistorySerializer(serializers.ModelSerializer):
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    
    class Meta:
        model = PaymentHistory
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')