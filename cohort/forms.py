from django import forms
from django.utils import timezone
from phonenumber_field.formfields import PhoneNumberField
from .models import Application, AcademicCourseReport, Activity, Distinction
from staff.models import Universities

class GeneralInfoForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            'first_name', 'middle_name', 'last_name', 'dob',
            'gender', 'tel1', 'email1'
        ]
        labels = {
            'first_name': 'First Name',
            'middle_name': 'Middle Name',
            'last_name': 'Last Name',
            'gender': 'Gender',
            'dob': 'Date of Birth',
            'tel1': 'Primary Phone',
            'email1': 'Primary Email',
        }
        widgets = {
            'gender': forms.Select(),
            'first_name': forms.TextInput(attrs={'placeholder': 'Enter your first name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Enter your last name'}),
            'middle_name': forms.TextInput(attrs={'placeholder': 'Enter your middle name (optional)', 'required': False}),
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'tel1': forms.TextInput(attrs={'placeholder': 'Enter your primary phone number'}),
            'email1': forms.EmailInput(attrs={'placeholder': 'Enter your primary email address'}),
        }
        help_texts = {
            'tel1': 'Include country code (e.g. +255123456789)',
        }

    def clean_dob(self):
        dob = self.cleaned_data.get('dob')
        if dob and dob > timezone.now().date():
            raise forms.ValidationError("Date of birth cannot be in the future")
        return dob


class SchoolInfoForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            'olv_school_name', 'olv_school_phone', 'olv_school_email', 
            'olv_curriculum', 'olv_location', 'adv_school_name', 
            'adv_school_phone', 'adv_school_email', 'adv_curriculum',
            'adv_location', 'school_scheduling_system', 'high_school_edu_path'
        ]
        widgets = {
            'olv_curriculum': forms.Select(),
            'adv_curriculum': forms.Select(),
            'school_scheduling_system': forms.Select(),
            'high_school_edu_path': forms.Select(),
            'olv_location': forms.Textarea(attrs={'rows': 2}),
            'adv_location': forms.Textarea(attrs={'rows': 2}),
        }
        # labels = {
        #     'olv_school_name': 'Previous School Name',
        #     'adv_school_name': 'Current School Name',
        # }
        labels = {
            'olv_school_name': 'O-Level School Name',
            'olv_school_phone': 'O-Level School Phone',
            'olv_school_email': 'O-Level School Email',
            'olv_curriculum': 'O-Level Curriculum',
            'olv_location': 'O-Level School Location',
            'adv_school_name': 'A-Level School Name',
            'adv_school_phone': 'A-Level School Phone',
            'adv_school_email': 'A-Level School Email',
            'adv_curriculum': 'A-Level Curriculum',
            'adv_location': 'A-Level School Location',
            'school_scheduling_system': 'School Scheduling System',
            'high_school_edu_path': 'High School Education Path',
        }


class AcademicInfoForm(forms.ModelForm):
    class_rank = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'min': 1})
    )
    graduating_class_size = forms.IntegerField(
        widget=forms.NumberInput(attrs={'min': 1})
    )
    gap_year_essay = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 4}),
        help_text="Explain your gap year experience (if applicable)"
    )
    school_transition_essay = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        help_text="Explain why you changed schools"
    )

    class Meta:
        model = Application
        fields = [
            'graduating_class_size', 'class_rank_reporting', 'class_rank',
            'rank_weighting', 'on_gap_year', 'gap_year_essay', 'school_transition_essay'
        ]
        widgets = {
            'class_rank_reporting': forms.Select(),
            'rank_weighting': forms.Select(),
            'on_gap_year': forms.CheckboxInput(),
        }


class CareerInfoForm(forms.ModelForm):
    preferred_course_2 = forms.ChoiceField(
        required=False,
        choices=Application.CAREER_CHOICES,
        widget=forms.Select(attrs={'class': 'select2'})
    )
    preferred_course_3 = forms.ChoiceField(
        required=False,
        choices=Application.CAREER_CHOICES,
        widget=forms.Select(attrs={'class': 'select2'})
    )

    class Meta:
        model = Application
        fields = [
            'preferred_course_1', 'preferred_course_2', 'preferred_course_3',
            'preferred_university_1', 'preferred_university_2', 'preferred_university_3'
        ]
        widgets = {
            'preferred_course_1': forms.Select(attrs={'class': 'select2'}),
            'preferred_university_1': forms.Select(attrs={
            'class': 'form-select',
            'aria-label': 'Select your university'
            }),
            'preferred_university_2': forms.Select(attrs={'class': 'select2'}),
            'preferred_university_3': forms.Select(attrs={'class': 'select2'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preferred_university_1'].queryset = Universities.objects.all()
        self.fields['preferred_university_2'].queryset = Universities.objects.all()
        self.fields['preferred_university_3'].queryset = Universities.objects.all()


class TestScoresForm(forms.ModelForm):
    sat_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    eng_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    class Meta:
        model = Application
        fields = [
            'sat_for_sat', 'sat_type', 'sat_rw_score', 'sat_math_score', 'sat_date',
            'sat_for_eng', 'eng_type', 'eng_reading_score', 'eng_writing_score',
            'eng_listening_score', 'eng_speaking_score', 'eng_date'
        ]
        widgets = {
            'sat_for_sat': forms.CheckboxInput(),
            'sat_for_eng': forms.CheckboxInput(),
            'sat_rw_score': forms.NumberInput(attrs={'min': 200, 'max': 800}),
            'sat_math_score': forms.NumberInput(attrs={'min': 200, 'max': 800}),
            'eng_reading_score': forms.NumberInput(attrs={'min': 0, 'max': 120}),
            'eng_writing_score': forms.NumberInput(attrs={'min': 0, 'max': 120}),
            'eng_listening_score': forms.NumberInput(attrs={'min': 0, 'max': 120}),
            'eng_speaking_score': forms.NumberInput(attrs={'min': 0, 'max': 120}),
            'sat_date': forms.DateInput(attrs={'type': 'date'}),
            'eng_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        
        # SAT validation
        if cleaned_data.get('sat_for_sat'):
            if not cleaned_data.get('sat_type'):
                self.add_error('sat_type', 'This field is required')
            if not cleaned_data.get('sat_rw_score'):
                self.add_error('sat_rw_score', 'This field is required')
            if not cleaned_data.get('sat_math_score'):
                self.add_error('sat_math_score', 'This field is required')
            if not cleaned_data.get('sat_date'):
                self.add_error('sat_date', 'This field is required')
        
        # English test validation
        if cleaned_data.get('sat_for_eng'):
            if not cleaned_data.get('eng_type'):
                self.add_error('eng_type', 'This field is required')
            if not cleaned_data.get('eng_date'):
                self.add_error('eng_date', 'This field is required')
        
        return cleaned_data
 

class WritingForm(forms.ModelForm):
    personal_statement = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'h-[480px] w-full rounded-md border border-gray-300 px-4 py-3 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400',
            'placeholder': 'Write your personal statement...'
        }),
        help_text="Write your personal statement (500–1000 words)"
    )

    class Meta:
        model = Application
        fields = ['personal_statement_type', 'personal_statement']
        widgets = {
            'personal_statement_type': forms.Select(attrs={
                'class': 'w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400'
            }),
            'personal_statement': forms.Textarea(attrs={
                'class': 'h-[480px] w-full rounded-md border border-gray-300 px-4 py-3 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400',
                'placeholder': 'Write your personal statement...'
            }),
        }


class AdditionalInfoForm(forms.ModelForm):
    covid_impact_details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )
    disciplinary_details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )
    additional_circumstances_details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )

    class Meta:
        model = Application
        fields = [
            'has_passport', 'covid_impact', 'covid_impact_details',
            'has_disciplinary_violation', 'disciplinary_details',
            'additional_circumstances', 'additional_circumstances_details'
        ]
        widgets = {
            'has_passport': forms.CheckboxInput(),
            'covid_impact': forms.CheckboxInput(),
            'has_disciplinary_violation': forms.CheckboxInput(),
            'additional_circumstances': forms.CheckboxInput(),
        }


class RecommendationsForm(forms.ModelForm):
    rec_letter1 = forms.FileField(
        required=True,
        help_text="Upload first recommendation letter (PDF preferred)"
    )
    rec_letter2 = forms.FileField(
        required=True,
        help_text="Upload second recommendation letter (PDF preferred)"
    )
    rec_letter3 = forms.FileField(
        required=False,
        help_text="Upload third recommendation letter (optional)"
    )

    class Meta:
        model = Application
        fields = [
            'rec_tr1_full_name', 'rec_tr1_phone', 'rec_tr1_email', 'rec_letter1',
            'rec_tr2_full_name', 'rec_tr2_phone', 'rec_tr2_email', 'rec_letter2',
            'rec_tr3_full_name', 'rec_tr3_phone', 'rec_tr3_email', 'rec_letter3',
        ]
        widgets = {
            'rec_tr1_phone': forms.TextInput(attrs={'placeholder': '+255123456789'}),
            'rec_tr2_phone': forms.TextInput(attrs={'placeholder': '+255123456789'}),
            'rec_tr3_phone': forms.TextInput(attrs={'placeholder': '+255123456789'}),
        }


class DocumentsForm(forms.ModelForm):
    csee_certificate = forms.FileField(
        required=True,
        help_text="Upload your CSEE certificate (PDF or image)"
    )
    acsee_certificate = forms.FileField(
        required=True,
        help_text="Upload your ACSEE certificate (PDF or image)"
    )
    olvl_transcripts = forms.FileField(
        required=True,
        help_text="Upload your O-Level transcripts (PDF preferred)"
    )
    adv_transcripts = forms.FileField(
        required=True,
        help_text="Upload your A-Level/Advanced transcripts (PDF preferred)"
    )
    resume = forms.FileField(
        required=False,
        help_text="Upload your resume/CV (optional)"
    )
    signature = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Type your full name'}),
        help_text="By entering your name, you certify that all information provided is accurate"
    )
    signdate = forms.DateField(
        # widget=forms.HiddenInput(),
        widget=forms.DateInput(attrs={'type': 'date', 'readonly': 'readonly'}),
        initial=timezone.now().date()
    )
    class Meta:
        model = Application
        fields = [
            'csee_certificate', 'acsee_certificate', 
            'olvl_transcripts', 'adv_transcripts', 'resume',
            'signature', 'signdate'
        ]

        widgets = {
            'signdate': forms.DateInput(attrs={'type': 'date', 'readonly': 'readonly'}),
        }



# Inline formsets for related models
class AcademicCourseReportForm(forms.ModelForm):
    leaving_exam_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    class Meta:
        model = AcademicCourseReport
        fields = '__all__'
        widgets = {
            'subject': forms.Select(attrs={'class': 'select2'}),
            'level': forms.Select(attrs={'class': 'select2'}),
            'leaving_exam_score': forms.Select(),
            'score_type': forms.Select(),
        }


class ActivityForm(forms.ModelForm):
    activity_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'maxlength': 150}),
        help_text="Max 150 characters"
    )

    class Meta:
        model = Activity
        fields = '__all__'
        widgets = {
            'activity_type': forms.Select(attrs={'class': 'select2'}),
            'start_year': forms.Select(),
            'end_year': forms.Select(),
            'outside_school': forms.CheckboxInput(),
        }


class DistinctionForm(forms.ModelForm):
    class Meta:
        model = Distinction
        fields = '__all__'
        widgets = {
            'level_of_rec': forms.Select(),
            'year': forms.Select(),
        }


# Formsets for inline editing
AcademicCourseReportFormSet = forms.inlineformset_factory(
    Application,
    AcademicCourseReport,
    form=AcademicCourseReportForm,
    extra=1,
    can_delete=True
)

ActivityFormSet = forms.inlineformset_factory(
    Application,
    Activity,
    form=ActivityForm,
    extra=1,
    can_delete=True
)

DistinctionFormSet = forms.inlineformset_factory(
    Application,
    Distinction,
    form=DistinctionForm,
    extra=1,
    can_delete=True
)