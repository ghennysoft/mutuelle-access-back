from rest_framework import serializers
from .models import Payment, Deposit, PaymentHistory
from subscription.serializers import SubscriptionSerializer
from .services import process_payment, process_deposit


class DepositSerializer(serializers.ModelSerializer):
    beneficiary_details = serializers.SerializerMethodField()
    initiated_by_details = serializers.SerializerMethodField()

    class Meta:
        model = Deposit
        fields = '__all__'
        read_only_fields = ('old_solde', 'new_solde', 'reference', 'created_at', 'initiated_by')

    def get_beneficiary_details(self, obj):
        a = obj.beneficiary
        return {"id": str(a.id), "name": f"{a.first_name} {a.last_name}".strip(), "solde": str(a.solde)}

    def get_initiated_by_details(self, obj):
        u = obj.initiated_by
        return {"id": str(u.id), "email": u.email, "role": u.role}

    def create(self, validated_data):
        request = self.context['request']
        return process_deposit(
            initiated_by=request.user,
            beneficiary=validated_data['beneficiary'],
            amount=validated_data['amount'],
            source=validated_data['source'],
            method=validated_data.get('method', 'cash'),
            note=validated_data.get('note', ''),
        )


class PaymentSerializer(serializers.ModelSerializer):
    subscription_details = serializers.SerializerMethodField()
    client_details       = serializers.SerializerMethodField()
    agent_details        = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = (
            'created_at', 'updated_at', 'charge_amount', 'platform_amount',
            'agent_commission', 'manager_commission', 'agent', 'manager',
            'created_by', 'status',
        )

    def get_client_details(self, obj):
        c = obj.client
        return c and {"id": str(c.id), "client_id": c.client_id,
                      "name": f"{c.first_name or ''} {c.last_name or ''}".strip()}

    def get_agent_details(self, obj):
        a = obj.agent
        if not a: return None
        return {"id": str(a.id), "name": f"{a.first_name or ''} {a.last_name or ''}".strip(),
                "solde": str(a.solde)}

    def get_subscription_details(self, obj):
        s = obj.subscription
        return s and {"id": str(s.id), "package": s.package.name if s.package else None}

    def create(self, validated_data):
        request = self.context['request']
        client = validated_data.get('client')
        if not client:
            raise serializers.ValidationError({"client": "Client requis."})
        return process_payment(
            agent_user=request.user,
            client=client,
            amount=validated_data['amount'],
            subscription=validated_data.get('subscription'),
            method=validated_data.get('method', 'cash'),
            created_by=request.user,
        )


class PaymentHistorySerializer(serializers.ModelSerializer):
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    
    class Meta:
        model = PaymentHistory
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')