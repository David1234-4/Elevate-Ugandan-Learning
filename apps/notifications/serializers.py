from rest_framework import serializers
from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model"""
    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'message', 'notification_type', 'category',
            'is_read', 'action_url', 'created_at'
        ]
        read_only_fields = ['id', 'recipient', 'created_at']


class NotificationListSerializer(NotificationSerializer):
    """Serializer for Notification list view"""
    class Meta(NotificationSerializer.Meta):
        pass


class NotificationDetailSerializer(NotificationSerializer):
    """Detailed serializer for Notification model"""
    class Meta(NotificationSerializer.Meta):
        pass


class NotificationMarkReadSerializer(serializers.Serializer):
    """Serializer for marking Notification as read"""
    is_read = serializers.BooleanField()

    def update(self, instance, validated_data):
        instance.is_read = validated_data.get('is_read', instance.is_read)
        instance.save()
        return instance
