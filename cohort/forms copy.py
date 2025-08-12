from django import forms
from .models import Application

class GeneralInfoForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'first_name', 'middle_name', 'last_name', 'dob',
             'gender', 'nationality', 'place_of_birth', 'residency', 'tel1', 'tel2', 'email1'
             ,'email2'
        ]

class SchoolInfoForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'olv_school_name', 'olv_school_phone', 'olv_school_email', 'olv_curriculum', 'olv_school_location',
            'gs_olv_subject', 'acc_olv_subject', 'bios_olv_subject',
             'phy_olv_subject', 'art_olv_subject', 'chem_olv_subject', 'music_olv_subject', 'business_olv_subject', 'math_olv_subject', 
             'phy_edu_olv_subject', 'hist_olv_subject', 'geo_olv_subject', 'other_olv_subject', 'other_olv_subject_descr',
             'adv_school_name', 'adv_school_phone', 'adv_school_email', 'adv_school_location', 'adv_curriculum',
             'pure_math_adv_subject', 'basic_math_adv_subject', 'chem_adv_subject', 'phy_adv_subject', 'acc_adv_subject',
             'econ_adv_subject', 'gs_adv_subject', 'bios_adv_subject'
        ]

class MajorForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'business_finance_pursue', 'engineering_pursue', 'cs_tech_pursue', 'health_bios_pursue', 'gs_olv_subject', 'law_pursue', 'other_pursue',
             'other_descr', 'pref_course_1', 'pref_course_2', 'pref_course_3', 'pref_course_4', 'pref_course_5', 
             'career_plan', 'plan_utilize', 'what_inspires', 'pref_uni_1', 'pref_uni_2',
             'pref_uni_3', 'pref_uni_4', 'pref_uni_5', 'pref_uni_6', 'pref_uni_7',
             'pref_uni_8', 'pref_uni_9', 'pref_uni_10'
        ]

class ParentsInfoForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'par1_full_name', 'par1_phone', 'par1_email', 'par2_full_name', 'par2_email', 'par2_phone'
             ]
        
class RecsForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'rec_tr1_full_name', 'rec_tr1_phone', 'rec_tr1_email', 'rec_letter1',
             'rec_tr2_full_name', 'rec_tr2_phone', 'rec_tr2_email', 'rec_letter2',
             'rec_tr3_full_name', 'rec_tr3_phone', 'rec_tr3_email', 'rec_letter3',
             ]

class ResultsForm(forms.ModelForm):
    class Meta:
        model =  Application
        fields = [
             'csee_certificate', 'acsee_certificate', 'olvl_transcripts', 'adv_transcripts',
             ]

