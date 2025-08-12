from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import ChatRoom, Message
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, OuterRef, Subquery

User = get_user_model()

# @login_required
# def chat_home(request):
#     chat_rooms = request.user.chat_rooms.all()
    
#     return render(request, 'chat/chat_home.html', {
#         'chat_rooms': chat_rooms
#     })


@login_required
def chat_home(request):
    latest_message_subquery = Message.objects.filter(
        room=OuterRef('pk')
    ).order_by('-created_at')

    chat_rooms = request.user.chat_rooms.all().annotate(
        last_message_content=Subquery(latest_message_subquery.values('content')[:1]),
        last_message_timestamp=Subquery(latest_message_subquery.values('created_at')[:1]),
    )

    users = User.objects.exclude(id=request.user.id)

    return render(request, 'chat/chat_home.html', {
        'chat_rooms': chat_rooms,
        'users': users,
        'user': request.user,
    })

# @login_required
# def chat_home(request):
#     chat_rooms = request.user.chat_rooms.all()  # Get the user's chat rooms
#     users = User.objects.exclude(id=request.user.id)  # Exclude the current user

#     return render(request, 'chat/chat_home.html', {
#         'chat_rooms': chat_rooms,
#         'users': users,  # Pass all users to the template
#         'user': request.user
#     })


@login_required
def chat_room(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    # messages = room.messages.all()
    messages = room.messages.all()  # Get all messages
    last_message = room.messages.last()  # Get the latest message
    latest_message_subquery = Message.objects.filter(
        room=OuterRef('pk')
    ).order_by('-created_at')

    chat_rooms = request.user.chat_rooms.all().annotate(
        last_message_content=Subquery(latest_message_subquery.values('content')[:1]),
        last_message_timestamp=Subquery(latest_message_subquery.values('created_at')[:1]),
    )

    users = User.objects.exclude(id=request.user.id)
    context = {
        'chat_rooms': chat_rooms,
        'users': users,
        'room': room,
        'messages': messages,  # Ensure this is a queryset
        'last_message': [last_message] if last_message else []  # Wrap in a list to make it iterable
    }
    return render(request, 'chat/chat_room.html', context)

@login_required
def send_message(request, room_id):
    if request.method == 'POST':
        content = request.POST.get('content')
        room = get_object_or_404(ChatRoom, id=room_id)
        
        if content:
            message = Message.objects.create(
                room=room,
                sender=request.user,
                content=content
            )
            
            return JsonResponse({
                'status': 'success',
                'message': {
                    'id': message.id,
                    'content': message.content,
                    'sender': message.sender.username,
                    'created_at': message.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
            })
    
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def get_messages(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    messages = room.messages.all()
    
    return JsonResponse({
        'messages': [{
            'id': msg.id,
            'content': msg.content,
            'sender': msg.sender.username,
            'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M:%S')
        } for msg in messages]
    })

# @login_required
# def create_chat_room(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         participants = request.POST.getlist('participants[]')
        
#         if name and participants:
#             room = ChatRoom.objects.create(name=name)
#             room.participants.add(request.user)
            
#             for user_id in participants:
#                 try:
#                     user = User.objects.get(id=user_id)
#                     room.participants.add(user)
#                 except User.DoesNotExist:
#                     pass
            
#             return JsonResponse({
#                 'status': 'success',
#                 'room': {
#                     'id': room.id,
#                     'name': room.name
#                 }
#             })
    
#     return JsonResponse({'status': 'error'}, status=400)


@login_required
def create_room(request):
    if request.method == 'POST':
        room_name = request.POST.get('room_name')
        participants = request.POST.getlist('participants')
        
        # Create the room
        room = ChatRoom.objects.create(name=room_name)
        
        # Add participants including the creator
        room.participants.add(request.user)
        room.participants.add(*participants)
        if 'room_pic' in request.FILES:
            room.chat_profile_picture = request.FILES['room_pic']
            room.save()
        messages.success(request, 'Chat room created successfully!')
        return redirect('chat_room', room_id=room.id)
    
    return redirect('chat_home')

@login_required
def get_or_create_chat_room(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    # Get participants sorted by their user ids to ensure uniqueness and order
    participants = sorted([request.user, other_user], key=lambda u: u.id)

    # Check if a chat room already exists for these two participants
    chat_room = ChatRoom.objects.filter(participants__in=[request.user, other_user]) \
                                .annotate(num_participants=Count('participants')) \
                                .filter(num_participants=2) \
                                .first()

    if not chat_room:
        # If no chat room exists, create one
        chat_room = ChatRoom.objects.create(
            name=f'Chat between {request.user.username} and {other_user.username}'
        )
        chat_room.participants.add(request.user, other_user)
    
    # Redirect to the existing or newly created chat room
    return redirect('chat_room', room_id=chat_room.id)
