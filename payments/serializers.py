from rest_framework import serializers
from .models import Payment, PaymentPlan
from accounts.serializers import UserSerializer
from clients.models import Client
from subscription.serializers import SubscriptionSerializer
from clients.serializers import ClientSerializer

class PaymentSerializer(serializers.ModelSerializer):
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    client_details = ClientSerializer(source='client', read_only=True)
    agent_details = UserSerializer(source='agent', read_only=True)
    
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('reference', 'created_at', 'updated_at')

    def create(self, validated_data):
        print("data: ",validated_data)
        code = validated_data.pop('code', None)
        if code:
            try:
                client = Client.objects.get(unique_id=code)
                validated_data['client'] = client
            except Client.DoesNotExist:
                raise serializers.ValidationError({"code": "client avec cet ID n'existe pas."})
        # client = User.objects.get(id=code)
        # validated_data['code'] = client
        return super().create(validated_data)


class PaymentPlanSerializer(serializers.ModelSerializer):
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    
    class Meta:
        model = PaymentPlan
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')