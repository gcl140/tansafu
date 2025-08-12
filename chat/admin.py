from django.contrib import admin
from .models import ChatRoom, Message

@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'get_participants_count')
    list_filter = ('created_at',)
    search_fields = ('name', 'participants__username')
    filter_horizontal = ('participants',)
    readonly_fields = ('created_at',)
    
    def get_participants_count(self, obj):
        return obj.participants.count()
    get_participants_count.short_description = 'Participants'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'room', 'content_preview', 'created_at', 'is_read')
    list_filter = ('room', 'sender', 'created_at', 'is_read')
    search_fields = ('content', 'sender__username', 'room__name')
    readonly_fields = ('created_at',)
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Message'
