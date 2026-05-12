from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ChatRoom, Message


@login_required
def chat_list(request):
    rooms = request.user.chat_rooms.filter(is_active=True).prefetch_related('members')
    return render(request, 'chat/list.html', {'rooms': rooms, 'page_title': 'Chat'})


@login_required
def chat_room(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    if request.user not in room.members.all():
        messages.error(request, 'You are not a member of this chat room.')
        return redirect('chat:list')
    chat_messages = Message.objects.filter(room=room).select_related('sender').order_by('created_at')[:100]
    return render(request, 'chat/room.html', {
        'room': room, 'messages': chat_messages, 'page_title': room.name
    })
