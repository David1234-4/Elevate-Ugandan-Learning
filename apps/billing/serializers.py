from rest_framework import serializers
from apps.billing.models import (
    SubscriptionPlan, Subscription, Transaction
)


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for SubscriptionPlan model"""
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'plan_type', 'price', 'currency', 'duration_days',
            'description', 'features', 'is_active'
        ]
        read_only_fields = ['id']


class SubscriptionListSerializer(serializers.ModelSerializer):
    """Serializer for Subscription list view"""
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    plan_price = serializers.DecimalField(
        source='plan.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    subject_name = serializers.CharField(source='subject.name', read_only=True, allow_null=True)
    days_remaining = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'plan_name', 'plan_price', 'subject', 'subject_name',
            'status', 'started_at', 'expires_at', 'days_remaining', 'is_active',
            'auto_renew'
        ]
        read_only_fields = [
            'id', 'user', 'status', 'started_at', 'expires_at', 'is_active'
        ]

    def get_days_remaining(self, obj):
        from datetime import datetime
        if obj.status == 'active' and obj.expires_at:
            delta = obj.expires_at - datetime.now(obj.expires_at.tzinfo)
            return max(0, delta.days)
        return 0


class SubscriptionDetailSerializer(SubscriptionListSerializer):
    """Detailed serializer for Subscription model"""
    plan_details = SubscriptionPlanSerializer(source='plan', read_only=True)

    class Meta(SubscriptionListSerializer.Meta):
        fields = SubscriptionListSerializer.Meta.fields + ['plan_details']


class SubscriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Subscription"""
    class Meta:
        model = Subscription
        fields = ['plan', 'subject', 'auto_renew']

    def create(self, validated_data):
        return Subscription.objects.create(
            user=self.context['request'].user,
            **validated_data
        )


class TransactionListSerializer(serializers.ModelSerializer):
    """Serializer for Transaction list view"""
    subscription_plan = serializers.CharField(
        source='subscription.plan.name',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Transaction
        fields = [
            'id', 'subscription', 'subscription_plan', 'amount', 'currency',
            'payment_method', 'status', 'created_at'
        ]
        read_only_fields = [
            'id', 'user', 'created_at'
        ]


class TransactionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Transaction model"""
    subscription_plan = serializers.CharField(
        source='subscription.plan.name',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Transaction
        fields = [
            'id', 'subscription', 'subscription_plan', 'amount', 'currency',
            'payment_method', 'status', 'phone_number', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'created_at', 'updated_at'
        ]


class TransactionInitiateSerializer(serializers.ModelSerializer):
    """Serializer for initiating Transaction"""
    class Meta:
        model = Transaction
        fields = [
            'subscription', 'amount', 'currency', 'payment_method', 'phone_number'
        ]

    def create(self, validated_data):
        return Transaction.objects.create(
            user=self.context['request'].user,
            **validated_data
        )


class SubscriptionCancelSerializer(serializers.Serializer):
    """Serializer for cancelling Subscription"""
    reason = serializers.CharField(required=False, allow_blank=True)

    def update(self, instance, validated_data):
        instance.status = 'cancelled'
        instance.auto_renew = False
        instance.save()
        return instance
