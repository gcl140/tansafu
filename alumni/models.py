from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import os

User = get_user_model()
def rename_personal_statement(instance, filename):
    ext = filename.split('.')[-1]
    user_name = instance.user.get_full_name().replace(" ", "_").lower() or instance.user.username
    new_filename = f"{user_name}_personal_statement.{ext}"
    return os.path.join("alumni/personal_statements/", new_filename)

def rename_supplements(instance, filename):
    ext = filename.split('.')[-1]
    user_name = instance.user.get_full_name().replace(" ", "_").lower() or instance.user.username
    new_filename = f"{user_name}_supplements.{ext}"
    return os.path.join("alumni/supplements/", new_filename)

class AlumniProfile(models.Model):
    UNIVERSITY_CHOICES = sorted([
        ('Amherst University', 'Amherst University'),
        ('American University of Paris', 'American University of Paris'),
        ('Babson College', 'Babson College'),
        ('Baylor University', 'Baylor University'),
        ('Bentley University', 'Bentley University'),
        ('Boston University', 'Boston University'),
        ('Bucknell University', 'Bucknell University'),
        ('Brown University', 'Brown University'),
        ('Clark University', 'Clark University'),
        ('Colgate University', 'Colgate University'),
        ('Columbia University', 'Columbia University'),
        ('Connecticut College', 'Connecticut College'),
        ('Cornell University', 'Cornell University'),
        ('Dartmouth College', 'Dartmouth College'),
        ('Davidson College', 'Davidson College'),
        ('Drexel University', 'Drexel University'),
        ('Duke University', 'Duke University'),
        ('Florida Institute of Technology', 'Florida Institute of Technology'),
        ('Georgia Institute of Technology', 'Georgia Institute of Technology'),
        ('Gettysburg College', 'Gettysburg College'),
        ('Grinnell College', 'Grinnell College'),
        ('Harvard University', 'Harvard University'),
        ('Illinois Institute of Technology', 'Illinois Institute of Technology'),
        ('John Hopkins University', 'John Hopkins University'),
        ('Lafayette College', 'Lafayette College'),
        ('Lake Forest University', 'Lake Forest University'),
        ('Lehigh University', 'Lehigh University'),
        ('Lewis & Clark University', 'Lewis & Clark University'),
        ('Loyola Marymount University', 'Loyola Marymount University'),
        ('Macalester College', 'Macalester College'),
        ('Memorial University', 'Memorial University'),
        ('Middlebury College', 'Middlebury College'),
        ('MIT', 'MIT (Massachusetts Institute of Technology)'),
        ('Michigan State University', 'Michigan State University'),
        ('Mount Holyoke College', 'Mount Holyoke College'),
        ('NYU', 'New York University (NYU)'),
        ('Northeastern University', 'Northeastern University'),
        ('Northwestern University', 'Northwestern University'),
        ('Pomona College', 'Pomona College'),
        ('Princeton University', 'Princeton University'),
        ('Purdue University', 'Purdue University'),
        ('Smith College', 'Smith College'),
        ('St. Olaf College', 'St. Olaf College'),
        ('Stanford University', 'Stanford University'),
        ('Suffolk University', 'Suffolk University'),
        ('Texas Christian University', 'Texas Christian University'),
        ('Trinity University', 'Trinity University'),
        ('Tufts University', 'Tufts University'),
        ('UC Davis', 'UC Davis (University of California, Davis)'),
        ('UCLA', 'UCLA (University of California, Los Angeles)'),
        ('UC San Diego', 'UC San Diego (University of California, San Diego)'),
        ('Union College', 'Union College'),
        ('University of Alberta', 'University of Alberta'),
        ('University of British Columbia', 'University of British Columbia'),
        ('University of Chicago', 'University of Chicago'),
        ('University of Edinburgh', 'University of Edinburgh'),
        ('The University of Hong Kong', 'The University of Hong Kong'),
        ('University of Minnesota', 'University of Minnesota'),
        ('University of Pennsylvania', 'University of Pennsylvania'),
        ('University of Portsmouth', 'University of Portsmouth'),
        ('University of Rochester', 'University of Rochester'),
        ('University of South Florida', 'University of South Florida'),
        ('University of Tampa', 'University of Tampa'),
        ('University of Toronto', 'University of Toronto'),
        ('University of Washington', 'University of Washington'),
        ('Virginia Tech', 'Virginia Tech'),
        ('Vassar College', 'Vassar College'),
        ('Wartburg College', 'Wartburg College'),
        ('Wheaton College', 'Wheaton College'),
        ('Whitman College', 'Whitman College'),
        ('Williams College', 'Williams College'),
        ('Yale-NUS College', 'Yale-NUS College'),
        ('Yale University', 'Yale University'),
        ('Alfred University', 'Alfred University'),
    ], key=lambda x: x[1])  # Sort by the display name (second element)

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='alumni_profile')
    university = models.CharField(
        max_length=255,
        choices=UNIVERSITY_CHOICES,
        help_text="University the alumni got accepted to"
    )
    graduating_year = models.PositiveIntegerField(help_text="Year of university acceptance")
    app_personal_statement = models.FileField(
        upload_to=rename_personal_statement,
        blank=True,
        null=True,
        help_text="Personal statement used"
    )
    
    app_supplements = models.FileField(
        upload_to=rename_supplements,
        blank=True,
        null=True,
        help_text="Supplements used during application"
    )
    bio = models.TextField(blank=True, null=True, help_text="General description/about the alumni")
    profile_picture = models.ImageField(upload_to='alumni/profile_pics/', blank=True, null=True)
    background_image = models.ImageField(upload_to='alumni/backgrounds/', blank=True, null=True)
    instagram_url = models.CharField(max_length=255,
    blank=True, null=True, 
    help_text="Enter your Instagram username only, e.g. 'yourusername'."
    )
    twitter_url = models.URLField(
        blank=True, null=True, 
        help_text="Enter your Twitter username only, e.g. 'yourusername'."
    )
    facebook_url = models.URLField(blank=True, null=True)
    whatsapp_url = models.CharField(max_length=255,
        blank=True, null=True, 
        help_text="Enter your phone number with country code, e.g. 255758523353.(No '+')"
    )
    linkedin_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.university} ({self.graduating_year})"

class AlumniGalleryImage(models.Model):
    alumni = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ImageField(upload_to='alumni/gallery/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.alumni.user.get_full_name()}"

class InspireStory(models.Model):
    alumni = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE, related_name='inspire_stories')
    title = models.CharField(max_length=255)
    description = models.TextField(help_text="Inspirational story/achievement details")
    achievement_date = models.DateField(default=timezone.now)
    image = models.ImageField(upload_to='alumni/inspire_images/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Inspire Stories"
        ordering = ['-achievement_date']

    def __str__(self):
        return f"{self.title} by {self.alumni.user.get_full_name()}"