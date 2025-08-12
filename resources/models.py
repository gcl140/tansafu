from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator

User = get_user_model()

# # Create your models here.
# class Resource(models.Model):
#     RESOURCE_TYPES = (
#         ('document', 'Document'),
#         ('image', 'Image'),
#         ('video', 'Video'),
#     )
#     title = models.CharField(max_length=200)
#     description = models.TextField()
#     file = models.FileField(upload_to='resources/')
#     tag = models.CharField(max_length=100)
#     resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES)
#     uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
#     uploaded_at = models.DateTimeField(auto_now_add=True)

class Resource(models.Model):
    RESOURCE_TYPES = (
        ('Document', 'Document'),
        ('Video', 'Video'),
        ('Link', 'Link'),
        ('Image', 'Image'),
        ('Audio', 'Audio'),
        ('Other', 'Other'),
    )
    
    DOCUMENT_TYPES = (
        ('pdf', 'PDF'),
        ('doc', 'Word'),
        ('ppt', 'PowerPoint'),
        ('xls', 'Excel'),
        ('txt', 'Text'),
        ('zip', 'Archive'),
    )
    TAG_TYPES = (
        ('othersapps', 'Others applications'),
        ('SAT', 'SAT'),
        ('TOEFL', 'TOEFL'),
        ('IELTS', 'IELTS'),
        ('chapter', 'Chapter'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    file = models.FileField(
        upload_to='resources/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'txt', 'zip', 'mp4', 'mov', 'avi', 'jpg', 'jpeg', 'png', 'mp3', 'wav'])]
    )
    url = models.URLField(blank=True, null=True)  # For link resources
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES)
    # document_type = models.CharField(max_length=10, choices=DOCUMENT_TYPES, blank=True, null=True)
    # course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_resources')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    size = models.PositiveIntegerField(help_text="Size in bytes", blank=True, null=True)
    duration = models.PositiveIntegerField(help_text="Duration in seconds for videos/audio", blank=True, null=True)
    thumbnail = models.ImageField(upload_to='resource-thumbnails/', blank=True, null=True)
    is_favorite = models.BooleanField(default=False)
    is_new = models.BooleanField(default=True)
    tags = models.CharField(max_length=50, choices=TAG_TYPES, blank=True)
    
    # For tracking views/downloads
    view_count = models.PositiveIntegerField(default=0)
    download_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.title} ({self.get_resource_type_display()})"

    def get_size_display(self):
        if self.size is None:
            return "Unknown size"
        if self.size >= 1048576:
            return f"{self.size / 1048576:.1f} MB"
        elif self.size >= 1024:
            return f"{self.size / 1024:.1f} KB"
        else:
            return f"{self.size} bytes"

    def save(self, *args, **kwargs):
        if self.file and not self.size:
            self.size = self.file.size
        super().save(*args, **kwargs)
    
    def get_file_extension(self):
        if self.file:
            return self.file.name.split('.')[-1].lower()
        return None

# class Tag(models.Model):
#     name = models.CharField(max_length=50, unique=True)
#     color = models.CharField(max_length=7, default='#6b7280')  # hex color
    
#     def __str__(self):
#         return self.name

class UserResourceInteraction(models.Model):
    INTERACTION_TYPES = (
        ('view', 'View'),
        ('download', 'Download'),
        ('favorite', 'Favorite'),
        ('complete', 'Complete'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_interactions')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='user_interactions')
    interaction_type = models.CharField(max_length=10, choices=INTERACTION_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)
    progress = models.PositiveSmallIntegerField(default=0, help_text="Percentage completed for videos/courses")
    
    class Meta:
        unique_together = ('user', 'resource', 'interaction_type')
    
    def __str__(self):
        return f"{self.user.username} - {self.resource.title} ({self.get_interaction_type_display()})"