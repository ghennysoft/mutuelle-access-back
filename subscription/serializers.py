from rest_framework import serializers
from .models import Subscription, Package, SubscriptionBeneficiary
from clients.serializers import ClientSerializer



class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class SubscriptionBeneficiarySerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionBeneficiary
        fields = '__all__'
        read_only_fields = ('subscription', 'created_at', 'updated_at')

    def create(self, validated_data):
        validated_data['subscription_id'] = self.context['subscription_id']
        return super().create(validated_data)


class SubscriptionSerializer(serializers.ModelSerializer):
    client_details      = ClientSerializer(source='client', read_only=True)
    package_details     = PackageSerializer(source='package', read_only=True)
    beneficiaries       = SubscriptionBeneficiarySerializer(many=True, read_only=True)
    beneficiaries_count = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def get_beneficiaries_count(self, obj):
        return obj.beneficiaries.filter(is_active=True).count()
