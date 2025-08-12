from django.contrib import admin
from .models import AlumniProfile, AlumniGalleryImage, InspireStory

class AlumniGalleryImageInline(admin.TabularInline):
    model = AlumniGalleryImage
    extra = 1

class InspireStoryInline(admin.StackedInline):
    model = InspireStory
    extra = 1
    fields = ('title', 'description', 'achievement_date', 'image', 'is_featured')

@admin.register(AlumniProfile)
class AlumniProfileAdmin(admin.ModelAdmin):
    list_display = ('user_full_name', 'university', 'graduating_year', 'created_at')
    list_filter = ('graduating_year', 'university')
    search_fields = ('user__first_name', 'user__last_name', 'university')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('User Info', {
            'fields': ('user', 'university', 'graduating_year')
        }),
        ('Application Files', {
            'fields': ('app_personal_statement', 'app_supplements')
        }),
        ('Bio and Media', {
            'fields': ('bio', 'profile_picture', 'background_image')
        }),
        ('Social Links', {
            'fields': ('instagram_url', 'twitter_url', 'facebook_url', 'whatsapp_url')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    inlines = [AlumniGalleryImageInline, InspireStoryInline]

    def user_full_name(self, obj):
        return obj.user.get_full_name()
    user_full_name.short_description = 'Alumni Name'

# Optional: if you still want to manage these separately
@admin.register(InspireStory)
class InspireStoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'alumni', 'achievement_date', 'is_featured')
    list_filter = ('is_featured', 'achievement_date')
    search_fields = ('title', 'alumni__user__first_name', 'alumni__user__last_name')

@admin.register(AlumniGalleryImage)
class AlumniGalleryImageAdmin(admin.ModelAdmin):
    list_display = ('alumni', 'caption', 'uploaded_at')
    search_fields = ('alumni__user__first_name', 'alumni__user__last_name', 'caption')
