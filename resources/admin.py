from django.contrib import admin
from .models import Resource, UserResourceInteraction
# Register your models here.

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'resource_type', 'uploaded_by', 'uploaded_at')
    list_filter = ('resource_type', 'uploaded_by', 'uploaded_at')
    search_fields = ('title', 'description', 'uploaded_by__username')
    readonly_fields = ('uploaded_at',)
    ordering = ('-uploaded_at',)
    date_hierarchy = 'uploaded_at'
    list_per_page = 20
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'tags','size', 'file', 'url', 'resource_type')
        }),
        ('Upload Information', {
            'fields': ('uploaded_by', 'uploaded_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(UserResourceInteraction)
class UserResourceInteractionAdmin(admin.ModelAdmin):
    list_display = ('user', 'resource', 'interaction_type', 'timestamp', 'progress')
    list_filter = ('interaction_type', 'timestamp')
    search_fields = ('user__username', 'resource__title')
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)
    date_hierarchy = 'timestamp'
    list_per_page = 20
