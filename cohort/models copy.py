from datetime import date
from django.db import models
from django.conf import settings
from django.utils import timezone

def user_upload_path(instance, filename):
    return f"{instance.username}/{filename}"

def user_upload_path(instance, filename):
    return f"{instance.user.username}/{filename}"


class SATTest(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    test_type = models.CharField(max_length=50)
    release_date = models.DateTimeField()
    deadline = models.DateTimeField()
    
    def get_module_questions(self, module):
        """Get all questions for a specific module, ordered by number"""
        return self.question_set.filter(module=module).order_by('number')
    
    def __str__(self):
        return self.name

class Question(models.Model):
    MODULE_CHOICES = [
        ('english_1', 'English Module 1'),
        ('english_2', 'English Module 2'),
        ('math_1', 'Math Module 1'),
        ('math_2', 'Math Module 2'),
    ]
    
    test = models.ForeignKey(SATTest, on_delete=models.CASCADE)
    module = models.CharField(max_length=20, choices=MODULE_CHOICES)
    number = models.IntegerField()
    text = models.TextField()
    explanation = models.TextField(blank=True)
    image = models.ImageField(upload_to='questions/', null=True, blank=True)
    
    class Meta:
        ordering = ['module', 'number']
        unique_together = ['test', 'module', 'number']
    
    def __str__(self):
        return f"{self.get_module_display()} - Question {self.number}"

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return self.text

class TestAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    test = models.ForeignKey(SATTest, on_delete=models.CASCADE)
    current_module = models.CharField(max_length=20, choices=Question.MODULE_CHOICES, default='english_1')
    current_question = models.IntegerField(default=1)
    completed = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Module scores
    english_module_1 = models.IntegerField(null=True, blank=True)
    english_module_2 = models.IntegerField(null=True, blank=True)
    math_module_1 = models.IntegerField(null=True, blank=True)
    math_module_2 = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.test.name}"
        
    class Meta:
        unique_together = ['user', 'test']

class Answer(models.Model):
    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        unique_together = ['attempt', 'question']
    
    @property
    def is_correct(self):
        """Check if the selected choice is correct"""
        return self.selected_choice and self.selected_choice.is_correct
    
    def __str__(self):
        return f"{self.attempt} - {self.question}"


class Application(models.Model):
    # user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    user = models.ForeignKey('yuzzaz.CustomUser', on_delete=models.CASCADE)
    NATIONALITIES = [
        ('AF', 'Afghanistan'), ('AL', 'Albania'), ('DZ', 'Algeria'), ('AS', 'American Samoa'), ('AD', 'Andorra'),
        ('AO', 'Angola'), ('AI', 'Anguilla'), ('AQ', 'Antarctica'), ('AG', 'Antigua and Barbuda'),
        ('AR', 'Argentina'), ('AM', 'Armenia'), ('AW', 'Aruba'), ('AU', 'Australia'), ('AT', 'Austria'),
        ('AZ', 'Azerbaijan'), ('BS', 'Bahamas'), ('BH', 'Bahrain'), ('BD', 'Bangladesh'), ('BB', 'Barbados'),
        ('BY', 'Belarus'), ('BE', 'Belgium'), ('BZ', 'Belize'), ('BJ', 'Benin'), ('BM', 'Bermuda'),
        ('BT', 'Bhutan'), ('BO', 'Bolivia'), ('BA', 'Bosnia and Herzegovina'), ('BW', 'Botswana'), ('BR', 'Brazil'),
        ('IO', 'British Indian Ocean Territory'), ('BN', 'Brunei Darussalam'), ('BG', 'Bulgaria'),
        ('BF', 'Burkina Faso'), ('BI', 'Burundi'), ('CV', 'Cabo Verde'), ('KH', 'Cambodia'), ('CM', 'Cameroon'),
        ('CA', 'Canada'), ('KY', 'Cayman Islands'), ('CF', 'Central African Republic'), ('TD', 'Chad'),
        ('CL', 'Chile'), ('CN', 'China'), ('CO', 'Colombia'), ('KM', 'Comoros'), ('CG', 'Congo'), ('CD', 'Congo (DRC)'),
        ('CR', 'Costa Rica'), ('HR', 'Croatia'), ('CU', 'Cuba'), ('CW', 'Curaçao'), ('CY', 'Cyprus'),
        ('CZ', 'Czech Republic'), ('DK', 'Denmark'), ('DJ', 'Djibouti'), ('DM', 'Dominica'), ('DO', 'Dominican Republic'),
        ('EC', 'Ecuador'), ('EG', 'Egypt'), ('SV', 'El Salvador'), ('GQ', 'Equatorial Guinea'), ('ER', 'Eritrea'),
        ('EE', 'Estonia'), ('SZ', 'Eswatini'), ('ET', 'Ethiopia'), ('FJ', 'Fiji'), ('FI', 'Finland'), ('FR', 'France'),
        ('GA', 'Gabon'), ('GM', 'Gambia'), ('GE', 'Georgia'), ('DE', 'Germany'), ('GH', 'Ghana'), ('GR', 'Greece'),
        ('GD', 'Grenada'), ('GU', 'Guam'), ('GT', 'Guatemala'), ('GN', 'Guinea'), ('GW', 'Guinea-Bissau'),
        ('GY', 'Guyana'), ('HT', 'Haiti'), ('VA', 'Holy See'), ('HN', 'Honduras'), ('HK', 'Hong Kong'),
        ('HU', 'Hungary'), ('IS', 'Iceland'), ('IN', 'India'), ('ID', 'Indonesia'), ('IR', 'Iran'), ('IQ', 'Iraq'),
        ('IE', 'Ireland'), ('IL', 'Israel'), ('IT', 'Italy'), ('JM', 'Jamaica'), ('JP', 'Japan'), ('JO', 'Jordan'),
        ('KZ', 'Kazakhstan'), ('KE', 'Kenya'), ('KI', 'Kiribati'), ('KP', 'Korea (North)'), ('KR', 'Korea (South)'),
        ('KW', 'Kuwait'), ('KG', 'Kyrgyzstan'), ('LA', 'Laos'), ('LV', 'Latvia'), ('LB', 'Lebanon'), ('LS', 'Lesotho'),
        ('LR', 'Liberia'), ('LY', 'Libya'), ('LI', 'Liechtenstein'), ('LT', 'Lithuania'), ('LU', 'Luxembourg'),
        ('MO', 'Macau'), ('MG', 'Madagascar'), ('MW', 'Malawi'), ('MY', 'Malaysia'), ('MV', 'Maldives'), ('ML', 'Mali'),
        ('MT', 'Malta'), ('MH', 'Marshall Islands'), ('MR', 'Mauritania'), ('MU', 'Mauritius'), ('MX', 'Mexico'),
        ('FM', 'Micronesia'), ('MD', 'Moldova'), ('MC', 'Monaco'), ('MN', 'Mongolia'), ('ME', 'Montenegro'),
        ('MS', 'Montserrat'), ('MA', 'Morocco'), ('MZ', 'Mozambique'), ('MM', 'Myanmar'), ('NA', 'Namibia'),
        ('NR', 'Nauru'), ('NP', 'Nepal'), ('NL', 'Netherlands'), ('NZ', 'New Zealand'), ('NI', 'Nicaragua'),
        ('NE', 'Niger'), ('NG', 'Nigeria'), ('MK', 'North Macedonia'), ('NO', 'Norway'), ('OM', 'Oman'),
        ('PK', 'Pakistan'), ('PW', 'Palau'), ('PS', 'Palestine'), ('PA', 'Panama'), ('PG', 'Papua New Guinea'),
        ('PY', 'Paraguay'), ('PE', 'Peru'), ('PH', 'Philippines'), ('PL', 'Poland'), ('PT', 'Portugal'),
        ('QA', 'Qatar'), ('RO', 'Romania'), ('RU', 'Russia'), ('RW', 'Rwanda'), ('KN', 'Saint Kitts and Nevis'),
        ('LC', 'Saint Lucia'), ('VC', 'Saint Vincent and the Grenadines'), ('WS', 'Samoa'), ('SM', 'San Marino'),
        ('ST', 'Sao Tome and Principe'), ('SA', 'Saudi Arabia'), ('SN', 'Senegal'), ('RS', 'Serbia'), ('SC', 'Seychelles'),
        ('SL', 'Sierra Leone'), ('SG', 'Singapore'), ('SK', 'Slovakia'), ('SI', 'Slovenia'), ('SB', 'Solomon Islands'),
        ('SO', 'Somalia'), ('ZA', 'South Africa'), ('SS', 'South Sudan'), ('ES', 'Spain'), ('LK', 'Sri Lanka'),
        ('SD', 'Sudan'), ('SR', 'Suriname'), ('SE', 'Sweden'), ('CH', 'Switzerland'), ('SY', 'Syria'),
        ('TW', 'Taiwan'), ('TJ', 'Tajikistan'), ('TZ', 'Tanzania'), ('TH', 'Thailand'), ('TL', 'Timor-Leste'),
        ('TG', 'Togo'), ('TO', 'Tonga'), ('TT', 'Trinidad and Tobago'), ('TN', 'Tunisia'), ('TR', 'Turkey'),
        ('TM', 'Turkmenistan'), ('TV', 'Tuvalu'), ('UG', 'Uganda'), ('UA', 'Ukraine'), ('AE', 'United Arab Emirates'),
        ('GB', 'United Kingdom'), ('US', 'United States'), ('UY', 'Uruguay'), ('UZ', 'Uzbekistan'), ('VU', 'Vanuatu'),
        ('VE', 'Venezuela'), ('VN', 'Vietnam'), ('YE', 'Yemen'), ('ZM', 'Zambia'), ('ZW', 'Zimbabwe')
    ]
    # general_contact_info_completed
    submitted = models.BooleanField(default=False)
    first_name = models.CharField(max_length=500)
    middle_name = models.CharField(max_length=500, blank=True, null=True)
    last_name = models.CharField(max_length=500)
    dob = models.DateField(default=date(2025, 1, 1))
    gender = models.CharField(max_length=50, choices=[('M', 'Male'), ('F', 'Female')], default='M')
    nationality = models.CharField(max_length=500, choices=NATIONALITIES, default='TZ')
    place_of_birth = models.CharField(max_length=500)
    residency = models.TextField(max_length=500)
    tel1 = models.CharField(max_length=17)
    tel2 = models.CharField(blank=True, max_length=17,  null=True)
    email1 = models.EmailField()
    email2 = models.EmailField(blank=True, null=True)

    # school_info_completed
    olv_school_name = models.CharField(max_length=500)
    olv_school_phone = models.CharField(max_length=17)
    olv_school_email = models.EmailField()
    olv_curriculum = models.CharField(max_length=500, choices=[ ('NECTA', 'NECTA'), ('IB', 'IB'), ('CAMBRIDGE', 'Cambridge'), ('OTHER', 'Other'), ], default='NECTA' )
    olv_school_location = models.TextField()
    gs_olv_subject = models.BooleanField(default=False) 
    acc_olv_subject = models.BooleanField(default=False) 
    bios_olv_subject = models.BooleanField(default=False) 
    phy_olv_subject = models.BooleanField(default=False) 
    art_olv_subject = models.BooleanField(default=False) 
    chem_olv_subject = models.BooleanField(default=False) 
    music_olv_subject = models.BooleanField(default=False) 
    business_olv_subject = models.BooleanField(default=False) 
    econ_olv_subject = models.BooleanField(default=False) 
    math_olv_subject = models.BooleanField(default=False) 
    phy_edu_olv_subject = models.BooleanField(default=False) 
    hist_olv_subject = models.BooleanField(default=False) 
    geo_olv_subject = models.BooleanField(default=False) 
    other_olv_subject = models.BooleanField(default=False) 
    other_olv_subject_descr = models.CharField(max_length=255) 
    adv_school_name = models.CharField(max_length=500)
    adv_school_phone = models.CharField(max_length=17)
    adv_school_email = models.EmailField()
    adv_school_location = models.TextField()
    adv_curriculum = models.CharField(max_length=500, choices=[ ('NECTA', 'NECTA'), ('IB', 'IB'), ('CAMBRIDGE', 'Cambridge'), ('OTHER', 'Other'), ], default='NECTA')
    pure_math_adv_subject = models.BooleanField(default=False) 
    basic_math_adv_subject = models.BooleanField(default=False) 
    chem_adv_subject = models.BooleanField(default=False) 
    phy_adv_subject = models.BooleanField(default=False) 
    acc_adv_subject = models.BooleanField(default=False) 
    econ_adv_subject = models.BooleanField(default=False) 
    gs_adv_subject = models.BooleanField(default=False) 
    bios_adv_subject = models.BooleanField(default=False) 
    
    #major_uni_completed
    business_finance_pursue = models.BooleanField(default=False) 
    engineering_pursue = models.BooleanField(default=False) 
    cs_tech_pursue = models.BooleanField(default=False) 
    health_bios_pursue = models.BooleanField(default=False) 
    law_pursue = models.BooleanField(default=False) 
    other_pursue = models.BooleanField(default=False) 
    other_descr = models.CharField(max_length=255, blank=True, null=True)
    pref_course_1 = models.CharField(max_length=255)
    pref_course_2 = models.CharField(max_length=255)
    pref_course_3 = models.CharField(max_length=255)
    pref_course_4 = models.CharField(max_length=255, blank=True, null=True)
    pref_course_5 = models.CharField(max_length=255, blank=True, null=True)
    career_plan = models.TextField()
    plan_utilize = models.TextField()
    what_inspires = models.TextField()
    has_passport = models.BooleanField(default=False)
    pref_uni_1 = models.CharField(max_length=255)
    pref_uni_2 = models.CharField(max_length=255)
    pref_uni_3 = models.CharField(max_length=255)
    pref_uni_4 = models.CharField(max_length=255)
    pref_uni_5 = models.CharField(max_length=255)
    pref_uni_6 = models.CharField(max_length=255, null=True, blank=True)
    pref_uni_7 = models.CharField(max_length=255, null=True, blank=True)
    pref_uni_8 = models.CharField(max_length=255, null=True, blank=True)
    pref_uni_9 = models.CharField(max_length=255, null=True, blank=True)
    pref_uni_10 = models.CharField(max_length=255, null=True, blank=True)


    # parents_info_completed
    par1_full_name = models.CharField(max_length=500)
    par1_email = models.EmailField()
    par1_phone = models.CharField(max_length=17)
    report_other_par = models.BooleanField(default=False)
    par2_full_name = models.CharField(max_length=500)
    par2_email = models.EmailField()
    par2_phone = models.CharField(max_length=17)

    # recommendations_completed
    rec_tr1_full_name = models.CharField(max_length=500)
    rec_tr1_phone = models.CharField(max_length=500)
    rec_tr1_email = models.CharField(max_length=500)
    rec_letter1 = models.FileField(upload_to=user_upload_path)
    rec_tr2_full_name = models.CharField(max_length=500)
    rec_tr2_phone = models.CharField(max_length=500)
    rec_tr2_email = models.CharField(max_length=500)
    rec_letter2 = models.FileField(upload_to=user_upload_path)
    rec_tr3_full_name = models.CharField(max_length=500, blank=True, null=True)
    rec_tr3_phone = models.CharField(max_length=500, blank=True, null=True)
    rec_tr3_email = models.CharField(max_length=500, blank=True, null=True)
    rec_letter3 = models.FileField(upload_to=user_upload_path, blank=True, null=True)

    #files_completed
    csee_certificate = models.FileField(upload_to=user_upload_path)
    acsee_certificate = models.FileField(upload_to=user_upload_path)
    olvl_transcripts = models.FileField(upload_to=user_upload_path)
    adv_transcripts = models.FileField(upload_to=user_upload_path)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


    # Form Completion Tracking
    general_contact_info_completed = models.BooleanField(default=False)
    school_info_completed = models.BooleanField(default=False)
    major_uni_completed = models.BooleanField(default=False)
    parents_info_completed = models.BooleanField(default=False)
    recommendations_completed = models.BooleanField(default=False)
    files_completed = models.BooleanField(default=False)
    
    def get_completion_status(self):
        """Returns a dictionary with the completion status of each form section"""
        return {
            'general_info': {
                'completed': self.general_contact_info_completed,
                'url': 'general_info_view'
            },
            'school_info': {
                'completed': self.school_info_completed,
                'url': 'school_info_view'
            },
            'family_info': {
                'completed': self.parents_info_completed,
                'url': 'parent_info_view'
            },
            'major_uni': {
                'completed': self.major_uni_completed,
                'url': 'major_info_view'
            },
            'recommendations': {
                'completed': self.recommendations_completed,
                'url': 'recs_info_view'
            },
            'files': {
                'completed': self.files_completed,
                'url': 'results_info_view'
            },
        }

    def update_completion_status(self):
        """Updates completion status for all sections based on field completion."""
        self.general_contact_info_completed = all([
            self.first_name, 
            self.last_name, 
            self.dob != date(2025, 1, 1),
            self.gender, 
            self.nationality, 
            self.place_of_birth,
            self.residency, 
            self.tel1, 
            self.email1
        ])
        self.school_info_completed = all([
            self.adv_school_name,
            self.adv_school_phone,
            self.adv_school_email,
            self.adv_curriculum,
            self.adv_school_location,
            self.olv_school_name,
            self.olv_school_phone,
            self.olv_school_email,
            self.olv_curriculum,
            self.olv_school_location,
        ])
        self.parents_info_completed = all([
            self.par1_full_name,
            self.par1_phone,
            self.par1_email
        ])
        self.major_uni_completed = all([
            self.par1_full_name,
            self.par1_phone,
            self.par1_email
        ])
        self.files_completed = all([
            self.csee_certificate and self.csee_certificate.name != '',  # Check if file is uploaded
            self.rec_letter1 and self.rec_letter1.name != '',
            self.rec_letter2 and self.rec_letter2.name != '',
            # self.rec_letter3 and self.rec_letter3.name != '',
            self.csee_certificate and self.csee_certificate.name != '',
            self.acsee_certificate and self.acsee_certificate.name != '',
            self.adv_transcripts and self.adv_transcripts.name != '',
            self.olvl_transcripts and self.olvl_transcripts.name != ''
        ])

        self.save()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
