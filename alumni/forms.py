from django import forms
from .models import AlumniProfile, AlumniGalleryImage, InspireStory

class AlumniProfileForm(forms.ModelForm):
    class Meta:
        model = AlumniProfile
        exclude = ['user', 'created_at', 'updated_at']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'year_accepted': forms.NumberInput(attrs={'min': 1900, 'max': 2100}),
        }

class AlumniGalleryImageForm(forms.ModelForm):
    class Meta:
        model = AlumniGalleryImage
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.Textarea(attrs={'placeholder': 'Enter a description for your image...'}),
        }

class InspireStoryForm(forms.ModelForm):
    class Meta:
        model = InspireStory
        exclude = ['alumni', 'created_at']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'achievement_date': forms.DateInput(attrs={'type': 'date'}),
        } 