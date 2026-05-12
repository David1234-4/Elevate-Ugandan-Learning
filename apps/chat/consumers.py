import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        await self.channel_layer.group_send(
            self.room_group_name,
            {'type': 'user_join', 'username': self.user.get_full_name()}
        )

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get('message', '').strip()
        if not message:
            return

        saved = await self.save_message(message)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'sender': self.user.get_full_name(),
                'sender_id': str(self.user.id),
                'avatar': str(self.user.avatar.url) if self.user.avatar else '',
                'timestamp': timezone.now().strftime('%H:%M'),
                'message_id': str(saved.id),
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({'type': 'message', **event}))

    async def user_join(self, event):
        await self.send(text_data=json.dumps({'type': 'user_join', 'username': event['username']}))

    @database_sync_to_async
    def save_message(self, content):
        from .models import Message, ChatRoom
        room = ChatRoom.objects.get(id=self.room_id)
        return Message.objects.create(room=room, sender=self.user, content=content)
