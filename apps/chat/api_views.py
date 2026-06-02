from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from apps.chat.models import ChatRoom, Message
from apps.chat.serializers import (
    ChatRoomListSerializer, ChatRoomDetailSerializer,
    ChatRoomCreateSerializer, ChatRoomUpdateSerializer,
    MessageSerializer, MessageCreateSerializer
)
from apps.accounts.models import User


class ChatRoomViewSet(viewsets.ModelViewSet):
    queryset = ChatRoom.objects.select_related('created_by', 'course').prefetch_related('members').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return ChatRoomCreateSerializer
        if self.action in ['update', 'partial_update']:
            return ChatRoomUpdateSerializer
        if self.action == 'retrieve':
            return ChatRoomDetailSerializer
        return ChatRoomListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return ChatRoom.objects.all()
        return ChatRoom.objects.filter(members=user)

    def perform_create(self, serializer):
        chat_room = serializer.save(created_by=self.request.user)
        chat_room.members.add(self.request.user)
        member_ids = serializer.validated_data.get('member_ids', [])
        for member_id in member_ids:
            try:
                member = User.objects.get(id=member_id)
                chat_room.members.add(member)
            except User.DoesNotExist:
                continue

    @action(detail=True, methods=['post'])
    def add_member(self, request, pk=None):
        chat_room = self.get_object()
        if request.user != chat_room.created_by and request.user.role != 'admin':
            raise PermissionDenied('Only the room creator or admin can add members.')
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'detail': 'user_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            member = User.objects.get(id=user_id)
            chat_room.members.add(member)
            return Response({'detail': 'Member added.'})
        except User.DoesNotExist:
            return Response({'detail': 'Member not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def remove_member(self, request, pk=None):
        chat_room = self.get_object()
        if request.user != chat_room.created_by and request.user.role != 'admin':
            raise PermissionDenied('Only the room creator or admin can remove members.')
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'detail': 'user_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            member = User.objects.get(id=user_id)
            chat_room.members.remove(member)
            return Response({'detail': 'Member removed.'})
        except User.DoesNotExist:
            return Response({'detail': 'Member not found.'}, status=status.HTTP_404_NOT_FOUND)


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.select_related('room', 'sender').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Message.objects.all()
        return Message.objects.filter(room__members=user)

    def perform_create(self, serializer):
        room = serializer.validated_data.get('room')
        if not room.members.filter(id=self.request.user.id).exists():
            raise PermissionDenied('You must be a member of the chat room to send messages.')
        serializer.save(sender=self.request.user)
