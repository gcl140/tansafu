from django.contrib import admin
from .models import SATTest, Question, Choice, TestAttempt, Answer, Application, AcademicCourseReport, Activity, Distinction

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4
    max_num = 4

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('test', 'module', 'number', 'text')
    list_filter = ('test', 'module')
    search_fields = ('text',)
    ordering = ('test', 'module', 'number')
    inlines = [ChoiceInline]

@admin.register(SATTest)
class SATTestAdmin(admin.ModelAdmin):
    list_display = ('name', 'test_type', 'release_date', 'deadline')
    list_filter = ('test_type', 'release_date')
    search_fields = ('name',)
    ordering = ('-release_date',)

class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    readonly_fields = ('question', 'selected_choice')
    can_delete = False

@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'test', 'current_module', 'current_question', 'completed', 'started_at', 'completed_at')
    list_filter = ('completed', 'test', 'current_module', 'started_at')
    search_fields = ('user__username', 'test__name')
    readonly_fields = ('started_at',)
    ordering = ('-started_at',)
    date_hierarchy = 'started_at'
    inlines = [AnswerInline]

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_choice')
    list_filter = ('attempt__test', 'question__module')
    search_fields = ('attempt__user__username', 'question__text')

class AcademicCourseReportInline(admin.TabularInline):
    model = AcademicCourseReport
    extra = 0
    fields = ('subject', 'name', 'level', 'leaving_exam_date', 'leaving_exam_score', 'score_type', 'leaving_exam_exam_board')
    show_change_link = True

class ActivityInline(admin.TabularInline):
    model = Activity
    extra = 0
    fields = ('activity_type', 'organization_name', 'leadership_position', 'hoursperweek', 'weeksperyear', 'start_year', 'end_year', 'outside_school')
    show_change_link = True

class DistinctionInline(admin.TabularInline):
    model = Distinction
    extra = 0
    fields = ('distinction_name', 'level_of_rec', 'year')
    show_change_link = True

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('get_username', 'submitted', 'first_name', 'last_name', 'adv_school_name')
    inlines = [AcademicCourseReportInline, ActivityInline, DistinctionInline]

    def get_username(self, obj):
        return obj.user.username if obj.user else 'N/A'
    get_username.short_description = 'Username'

