from rest_framework import serializers
from apps.chat.models import ChatRoom, Message


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    sender_avatar = serializers.ImageField(source='sender.avatar', read_only=True)
    file_name = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            'id', 'room', 'sender', 'sender_name', 'sender_avatar', 'content',
            'file', 'file_name', 'is_edited', 'created_at'
        ]
        read_only_fields = ['id', 'sender', 'created_at']

    def get_file_name(self, obj):
        return obj.file.name.split('/')[-1] if obj.file else None


class ChatRoomListSerializer(serializers.ModelSerializer):
    """Serializer for ChatRoom list view"""
    members_count = serializers.SerializerMethodField()
    latest_message = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id', 'name', 'room_type', 'members_count', 'latest_message',
            'is_member', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_members_count(self, obj):
        return obj.members.count()

    def get_latest_message(self, obj):
        latest = obj.messages.first()
        if latest:
            return MessageSerializer(latest).data
        return None

    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.members.filter(id=request.user.id).exists()
        return False


class ChatRoomDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for ChatRoom model"""
    members = serializers.SerializerMethodField()
    messages = MessageSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True
    )
    is_member = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id', 'name', 'room_type', 'course', 'members', 'messages',
            'created_by', 'created_by_name', 'is_active', 'is_member',
            'can_edit', 'created_at'
        ]
        read_only_fields = [
            'id', 'messages', 'created_by', 'created_at'
        ]

    def get_members(self, obj):
        members = obj.members.all()
        return [
            {
                'id': str(member.id),
                'name': member.get_full_name(),
                'email': member.email,
                'avatar': member.avatar.url if member.avatar else None,
                'role': member.role
            }
            for member in members
        ]

    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.members.filter(id=request.user.id).exists()
        return False

    def get_can_edit(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.created_by.id == request.user.id or request.user.role == 'admin'
        return False


class ChatRoomCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating ChatRoom"""
    member_ids = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = ChatRoom
        fields = ['name', 'room_type', 'course', 'member_ids']

    def create(self, validated_data):
        member_ids = validated_data.pop('member_ids', [])
        room = ChatRoom.objects.create(
            created_by=self.context['request'].user,
            **validated_data
        )
        # Add creator as member
        room.members.add(self.context['request'].user)
        # Add other members
        for member_id in member_ids:
            try:
                from apps.accounts.models import User
                member = User.objects.get(id=member_id)
                room.members.add(member)
            except:
                pass
        return room


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Message"""
    class Meta:
        model = Message
        fields = ['room', 'content', 'file']

    def create(self, validated_data):
        return Message.objects.create(
            sender=self.context['request'].user,
            **validated_data
        )


class ChatRoomUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating ChatRoom"""
    class Meta:
        model = ChatRoom
        fields = ['name', 'is_active']
