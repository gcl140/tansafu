from django.forms import inlineformset_factory
from django import forms
from .models import Assignment, AssignmentQuestion, AssignmentAnswer
from django.forms import modelformset_factory
from .models import Question, QuestionChoice
from resources.models import Resource
from staff.models import CalendarEvent
from django.contrib.auth import get_user_model

User = get_user_model()


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_number', 'question_text', 'description']

class QuestionChoiceForm(forms.ModelForm):
    class Meta:
        model = QuestionChoice
        fields = ['choice_text', 'is_correct']

class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ['title', 'description', 'file', 'resource_type']


class CalendarEventForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user and not self.user.is_staff:
            self.fields['is_public'].widget = forms.HiddenInput()
    
    class Meta:
        model = CalendarEvent
        fields = [
            'title', 
            'description', 
            'start_date', 
            'end_date', 
            'event_type', 
            'is_public',
            'participants'
        ]
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if end_date and start_date and end_date < start_date:
            raise forms.ValidationError("End date cannot be before start date.")
        
        return cleaned_data




class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['assignment_name', 'assignment_type', 'description', 'due_date', 'is_public']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

class AssignmentQuestionForm(forms.ModelForm):
    class Meta:
        model = AssignmentQuestion
        fields = ['qntype', 'question_text', 'options', 'required']
        widgets = {
            'question_text': forms.Textarea(attrs={'rows': 2}),
        }

AssignmentQuestionFormSet = inlineformset_factory(
    Assignment, AssignmentQuestion,
    fields=['qntype', 'question_text', 'options', 'required'],
    extra=1,
    can_delete=True
)


class AssignmentAnswerForm(forms.ModelForm):
    class Meta:
        model = AssignmentAnswer
        fields = ['answer_text', 'file']
        widgets = {
            'answer_text': forms.Textarea(attrs={
                'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm',
                'rows': 3
            }),
            'file': forms.ClearableFileInput(attrs={'class': 'block w-full mt-1'}),
        }

AssignmentAnswerFormSet = modelformset_factory(
    AssignmentAnswer,
    form=AssignmentAnswerForm,
    extra=0,
    can_delete=False
)