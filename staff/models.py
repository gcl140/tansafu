from email.policy import default
from django.utils import timezone
from datetime import date
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Question(models.Model):
    question_number = models.IntegerField()
    question_text = models.TextField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

class QuestionChoice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    choice_text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)


class CalendarEvent(models.Model):
    EVENT_STATUS_CHOICES = [
        ('upcoming', 'Upcoming (within 7 days)'),
        ('far', 'Far (more than 7 days away)'),
        ('past', 'Past Deadline'),
    ]
    
    EVENT_TYPE_CHOICES = [
        ('exam', 'Exam'),
        ('assignment', 'Assignment'),
        ('project', 'Project'),
        ('meeting', 'Meeting'),
        ('other', 'Other'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(blank=True, null=True)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=EVENT_STATUS_CHOICES, editable=False)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_events')
    is_public = models.BooleanField(default=False)
    participants = models.ManyToManyField(User, related_name='calendar_events', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['start_date']
    
    def save(self, *args, **kwargs):
        now = timezone.now()
        delta = self.start_date - now
        
        if delta.days < 0:
            self.status = 'past'
        elif delta.days <= 7:
            self.status = 'upcoming'
        else:
            self.status = 'far'
            
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.title} ({self.get_event_type_display()})"

class Notification(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
        help_text="Target user for the notification. Leave blank for public announcements."
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    # is_read = models.BooleanField(default=False)
    is_public = models.BooleanField(default=False, help_text="Public announcements visible to all users.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

    def __str__(self):
        recipient = self.user.get_full_name() if self.user else "All Users"
        return f"{self.title} → {recipient}"


class UserNotificationStatus(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notification_statuses')
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='statuses')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'notification')
    
    def __str__(self):
        return f"{self.user.username} - {self.notification.title} ({'Read' if self.is_read else 'Unread'})"


def default_ed_deadline():
    return date(timezone.now().year, 11, 1)

def default_rd_deadline():
    return date(timezone.now().year, 12, 31)

class Universities(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    ed_deadline = models.DateField(default=default_ed_deadline)
    rd_deadline = models.DateField(default=default_rd_deadline)
    supplement_1 = models.TextField(blank=True)
    supplement_2 = models.TextField(blank=True)
    supplement_3 = models.TextField(blank=True)
    supplement_4 = models.TextField(blank=True)
    supplement_5 = models.TextField(blank=True)
    supplement_6 = models.TextField(blank=True, help_text="Describe all other prompts")
    need_blind = models.BooleanField(default=False)
    website_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    average_sat = models.PositiveIntegerField(null=True, blank=True)
    average_eng = models.PositiveIntegerField(null=True, blank=True)
    
    def __str__(self):
        return self.name
        


class Assignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Creator (staff)
    assignment_name = models.CharField(max_length=500, null=True, blank=True)
    
    ASSIGNMENT_TYPE = [
        ('Essay', 'Essay'),
        ('SATs', 'SATs'),
        ('IELTS', 'IELTS'),
        ('Summary', 'Summary'),
        ('Reading', 'Reading'),
    ]
    assignment_type = models.CharField(max_length=50, choices=ASSIGNMENT_TYPE)
    due_date = models.DateField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.assignment_name or "Untitled Assignment"


class AssignmentQuestion(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='questions')

    QUESTION_TYPE_CHOICES = [
        ('multiple_choice', 'Multiple Choice'),
        ('file_upload', 'Submit File'),
        ('short_answer', 'Short Answer'),
        ('long_text', 'Essay/Text Field'),
    ]
    qntype = models.CharField(max_length=30, choices=QUESTION_TYPE_CHOICES)
    question_text = models.TextField()
    options = models.JSONField(null=True, blank=True)  # For multiple choice
    required = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.assignment.assignment_name} - {self.qntype}"


class AssignmentAnswer(models.Model):
    question = models.ForeignKey(AssignmentQuestion, on_delete=models.CASCADE, related_name='answers')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignment_answers')
    answer_text = models.TextField()
    file = models.FileField(upload_to='assignment_answers/', blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.question.question_text}"


class AssignmentStatus(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='statuses')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignment_statuses')

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('started', 'Started'),
        ('submitted', 'Submitted'),
        ('completed', 'Completed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('assignment', 'user')

    def __str__(self):
        return f"{self.user.username} - {self.assignment.assignment_name} ({self.status})"

class AssignmentFeedback(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='feedbacks')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignment_feedbacks')
    staff = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_feedbacks')
    
    feedback_text = models.TextField()
    graded_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('assignment', 'student')

    def __str__(self):
        return f"Feedback for {self.student.username} on {self.assignment.assignment_name}"