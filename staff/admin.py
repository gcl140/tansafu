from django.contrib import admin
from .models import CalendarEvent, Notification, UserNotificationStatus, Universities, Assignment, AssignmentQuestion, AssignmentAnswer, AssignmentFeedback, AssignmentStatus
# Register your models here.
@admin.register(Universities)
class UniversitiesAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'ed_deadline', 'rd_deadline', 'need_blind', 'average_sat', 'average_eng', 'website_url', 'created_at', 'updated_at'
    )
    list_filter = ('need_blind',)
    search_fields = ('name', 'description', 'website_url')
    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')

@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'event_type', 'status', 'is_public')
    list_filter = ('event_type', 'status', 'is_public')
    search_fields = ('title', 'description')
    ordering = ('start_date',)
    date_hierarchy = 'start_date'
    list_per_page = 20

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at')
    list_filter = ('created_at', 'is_public')
    search_fields = ('title', 'message', 'user__username')
    ordering = ('-created_at',)

@admin.register(UserNotificationStatus)
class UserNotificationStatusAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification', 'is_read', 'read_at')
    list_filter = ('is_read', 'read_at')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('assignment_name', 'assignment_type', 'due_date', 'is_public')
    list_filter = ('assignment_type', 'is_public')
    search_fields = ('assignment_name', 'description')
    ordering = ('due_date',)
    date_hierarchy = 'due_date'
    list_per_page = 20

@admin.register(AssignmentQuestion)
class AssignmentQuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'assignment',  'qntype')
    list_filter = ('assignment', 'qntype')
    search_fields = ('question_text',)
    ordering = ('assignment',)
    list_per_page = 20

@admin.register(AssignmentAnswer)
class AssignmentAnswerAdmin(admin.ModelAdmin):
    list_display = ('question', 'user', 'answer_text', 'submitted_at')
    list_filter = ('question', 'user')
    search_fields = ('answer_text',)
    ordering = ('question',)
    list_per_page = 20

@admin.register(AssignmentFeedback)
class AssignmentFeedbackAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'staff', 'feedback_text')
    list_filter = ('assignment', 'student', 'staff')
    search_fields = ('feedback_text',)
    ordering = ('assignment',)
    list_per_page = 20

@admin.register(AssignmentStatus)
class AssignmentStatusAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'user', 'status', 'last_updated')
    list_filter = ('assignment', 'user', 'status')
    search_fields = ('user__username', 'assignment__assignment_name')
    ordering = ('-last_updated',)
    list_per_page = 20
