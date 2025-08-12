from django.core.validators import MaxLengthValidator
from datetime import date
from phonenumber_field.modelfields import PhoneNumberField
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()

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

def user_upload_path(instance, filename):
    # Replace '@' with an underscore or any other character
    username = instance.user.username.replace('@', '_')
    return f"{username}/{filename}"


class Application(models.Model):
    user = models.ForeignKey('yuzzaz.CustomUser', on_delete=models.CASCADE)
    submitted = models.BooleanField(default=False)
    first_name = models.CharField(max_length=500)
    middle_name = models.CharField(max_length=500, blank=True, null=True)
    last_name = models.CharField(max_length=500)
    dob = models.DateField(default=date(2025, 1, 1))
    gender = models.CharField(max_length=50, choices=[('M', 'Male'), ('F', 'Female')], default='M')
    tel1 = PhoneNumberField()
    email1 = models.EmailField()
    has_passport = models.BooleanField(default=False)

    # School Information
    adv_school_name = models.CharField(max_length=500)
    adv_school_phone = PhoneNumberField()
    adv_school_email = models.EmailField()
    adv_curriculum = models.CharField(max_length=500, choices=[ ('NECTA', 'NECTA'), ('IB', 'IB'), ('CAMBRIDGE', 'Cambridge'), ('OTHER', 'Other'), ], default='NECTA')
    adv_location = models.CharField(max_length=500)
    
    on_gap_year = models.BooleanField(
        default=True,
        verbose_name="On Gap Year",
        help_text="Please indicate if any of these options will have affected your progression through or since secondary/high school. Check all that apply.*"
    )
    

    olv_school_name = models.CharField(max_length=500, help_text="If you have attended any secondary/high schools not listed in the previous section, please provide details of those schools.")
    olv_school_phone = PhoneNumberField()
    olv_school_email = models.EmailField()
    olv_curriculum = models.CharField(max_length=500, choices=[ ('NECTA', 'NECTA'), ('IB', 'IB'), ('CAMBRIDGE', 'Cambridge'), ('OTHER', 'Other'), ], default='NECTA' )
    olv_location = models.CharField(max_length=500)

    graduating_class_size = models.PositiveIntegerField(verbose_name="Graduating class size (approx.)", null=True, blank=True)
    CLASS_RANK_REPORTING_CHOICES = [('exact', 'Exact'),('decile', 'Decile'),('quintile', 'Quintile'),('quartile', 'Quartile'),('none', 'None'),]
    class_rank_reporting = models.CharField(max_length=10,choices=CLASS_RANK_REPORTING_CHOICES,default='none')
    class_rank = models.PositiveIntegerField(null=True, blank=True,verbose_name="Class rank")
    RANK_WEIGHTING_CHOICES = [('weighted', 'Weighted'),('unweighted', 'Unweighted'),]
    rank_weighting = models.CharField(max_length=10,choices=RANK_WEIGHTING_CHOICES, default='unweighted')
    SCHEDULING_CHOICES = [
        ('semester', 'Semester'),
        ('trimester', 'Trimester'),
        ('quarter', 'Quarter'),
        ('yearly', 'Yearly'),
    ]
    school_scheduling_system = models.CharField(max_length=10,choices=SCHEDULING_CHOICES, default='yearly')
    EDU_PATH_CHOICES = [
        ('Science', 'Science'),
        ('Arts', 'Arts'),
        ('Business', 'Business'),
        ('Other', 'Other'),
    ]
    high_school_edu_path = models.CharField(max_length=500, choices = EDU_PATH_CHOICES, default='Science')
    CAREER_CHOICES = [
        ('Computer Science', 'Computer Science'),
        ('Business Administration / Management', 'Business Administration / Management'),
        ('Data Science / Analytics', 'Data Science / Analytics'),
        ('Electrical Engineering', 'Electrical Engineering'),
        ('Finance', 'Finance'),
        ('Economics', 'Economics'),
        ('Mechanical Engineering', 'Mechanical Engineering'),
        ('Computer Engineering', 'Computer Engineering'),
        ('Information Technology (IT)', 'Information Technology (IT)'),
        ('Biomedical Engineering', 'Biomedical Engineering'),
        ('Mathematics / Applied Math', 'Mathematics / Applied Math'),
        ('Chemical Engineering', 'Chemical Engineering'),
        ('Civil Engineering', 'Civil Engineering'),
        ('Aerospace Engineering', 'Aerospace Engineering'),
        ('Robotics & Automation Engineering', 'Robotics & Automation Engineering'),
        ('Biology / Biological Sciences', 'Biology / Biological Sciences'),
        ('Environmental Science', 'Environmental Science'),
        ('Physics', 'Physics'),
        ('Political Science / International Relations', 'Political Science / International Relations'),
        ('Film & Media Studies', 'Film & Media Studies'),
    ]
    
    preferred_course_1 = models.CharField(max_length=500, choices=CAREER_CHOICES)
    preferred_course_2 = models.CharField(max_length=500, choices=CAREER_CHOICES, null=True, blank=True)
    preferred_course_3 = models.CharField(max_length=500, choices=CAREER_CHOICES, null=True, blank=True)
    
    def get_university_name(self):
        from staff.models import Universities  # ← lazy import, safe
        return self.university.name if self.university else "N/A"

    preferred_university_1 = models.ForeignKey('staff.Universities', on_delete=models.SET_NULL, null=True, related_name='preferred_by_applications_1', verbose_name="University/Institution")
    preferred_university_2 = models.ForeignKey('staff.Universities', on_delete=models.SET_NULL, blank=True, null=True, related_name='preferred_by_applications_2', verbose_name="University2/Institution")
    preferred_university_3 = models.ForeignKey('staff.Universities', on_delete=models.SET_NULL, blank=True, null=True, related_name='preferred_by_applications_3', verbose_name="University3/Institution")
    
    sat_for_sat = models.BooleanField(default=False)
    sat_type = models.CharField(max_length=500, blank=True, null=True, choices=[('SAT','SAT'), ('SAT Subject Test','SAT Subject Test'), ('ACT','ACT'), ('AP','AP'), ('Other','Other')])
    sat_rw_score = models.PositiveIntegerField(blank=True, null=True)
    sat_math_score = models.PositiveIntegerField(blank=True, null=True)
    sat_date = models.DateField(blank=True, null=True)

    sat_for_eng = models.BooleanField(default=False)
    eng_type = models.CharField(max_length=500, blank=True, null=True, choices=[('TOEFL','TOEFL'), ('IELTS','IELTS'), ('Duolingo','Duolingo'), ('Other','Other')])
    eng_reading_score = models.PositiveIntegerField(blank=True, null=True)
    eng_writing_score = models.PositiveIntegerField(blank=True, null=True)
    eng_listening_score = models.PositiveIntegerField(blank=True, null=True)
    eng_speaking_score = models.PositiveIntegerField(blank=True, null=True)
    eng_date = models.DateField(blank=True, null=True)
    
    ESSAY_PROMPTS = [
        ('Background', 'Some students have a background, identity, interest, or talent that is so meaningful they believe their application would be incomplete without it. If this sounds like you, then please share your story.'),
        ('Obstacle', 'The lessons we take from obstacles we encounter can be fundamental to later success. Recount a time when you faced a challenge, setback, or failure. How did it affect you, and what did you learn from the experience?'),
        ('Belief', 'Reflect on a time when you questioned or challenged a belief or idea. What prompted your thinking? What was the outcome?'),
        ('Gratitude', 'Reflect on something that someone has done for you that has made you happy or thankful in a surprising way. How has this gratitude affected or motivated you?'),
        ('Growth', 'Discuss an accomplishment, event, or realization that sparked a period of personal growth and a new understanding of yourself or others.'),
        ('Passion', 'Describe a topic, idea, or concept you find so engaging that it makes you lose all track of time. Why does it captivate you? What or who do you turn to when you want to learn more?'),
        ('Other', 'Share an essay on any topic of your choice. It can be one you\'ve already written, one that responds to a different prompt, or one of your own design.'),
    ]

    personal_statement_type = models.CharField(max_length=50, choices=ESSAY_PROMPTS, default='Background')
    personal_statement = models.TextField()
    gap_year_essay = models.TextField(help_text="Please use the space below to provide details about the change in progression through secondary/high school that you indicated above.")
    school_transition_essay = models.TextField(help_text="Please provide details about why you left each of the above secondary/high schools.", default="N/A")
    def get_university_supplements(self):
        supplements = []
        for uni in [self.supplement_1, self.supplement_2, self.supplement_3, self.supplement_4, self.supplement_5, self.supplement_6]:
            if uni:
                for i in range(1, 7):
                    prompt = getattr(uni, f'supplement_{i}', '').strip()
                    if prompt:
                        supplements.append(prompt)
        return supplements

    def get_university_supplements_text(self):
        supplements = self.get_university_supplements()
        return "\n\n".join(f"Prompt {i+1}: {s}" for i, s in enumerate(supplements)) if supplements else "No supplements available."

    supplement_1 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_1')
    supplement_2 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_2')
    supplement_3 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_3')
    supplement_4 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_4')
    supplement_5 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_5')
    supplement_6 = models.ForeignKey('staff.Universities', null=True, blank=True, on_delete=models.SET_NULL, related_name='supp_6')
    
    covid_impact = models.BooleanField(default=False)
    covid_impact_details = models.TextField(blank=True, null=True)
    has_disciplinary_violation = models.BooleanField(default=False)
    disciplinary_details = models.TextField(blank=True, null=True)
    additional_circumstances = models.BooleanField(default=False)
    additional_circumstances_details = models.TextField(blank=True, null=True)

    #Files and Signature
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
    peer_rec = models.FileField(upload_to=user_upload_path, blank=True, null=True)

    #files_completed
    csee_certificate = models.FileField(upload_to=user_upload_path)
    acsee_certificate = models.FileField(upload_to=user_upload_path)
    olvl_transcripts = models.FileField(upload_to=user_upload_path)
    adv_transcripts = models.FileField(upload_to=user_upload_path)

    resume = models.FileField(upload_to=user_upload_path, blank=True, null=True)
    signature  = models.CharField(max_length=500)
    signdate = models.DateField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


    # Form Completion Tracking
    general_info_completed = models.BooleanField(default=False)
    school_info_completed = models.BooleanField(default=False)
    academic_info_completed = models.BooleanField(default=False)
    career_info_completed = models.BooleanField(default=False)
    test_scores_completed = models.BooleanField(default=False)
    writing_completed = models.BooleanField(default=False)
    additional_info_completed = models.BooleanField(default=False)
    files_signature = models.BooleanField(default=False)    
    distinctions_info_completed = models.BooleanField(default=False)
    activities_info_completed = models.BooleanField(default=False)
    academic_reports_info_completed = models.BooleanField(default=False)
    recommendations_completed = models.BooleanField(default=False)
        
    def get_completion_status(self):
        """Returns a dictionary with the completion status of each form section"""
        return {
            'general_info': {
                'completed': self.general_info_completed,
                'url': 'general_info_view'
            },
            'school_info': {
                'completed': self.school_info_completed,
                'url': 'school_info_view'
            },
            'academic_info': {
                'completed': self.academic_info_completed,
                'url': 'academic_info_view'
            },
            'career_info': {
                'completed': self.career_info_completed,
                'url': 'career_info_view'
            },
            'test_scores': {
                'completed': self.test_scores_completed,
                'url': 'test_scores_view'
            },
            'writing': {
                'completed': self.writing_completed,
                'url': 'writing_section_view'
            },
            'additional_info': {
                'completed': self.additional_info_completed,
                'url': 'additional_info_view'
            },
            'files_signature': {
                'completed': self.files_signature,
                'url': 'files_signature'
            },
            'distinctions_info': {
                'completed': self.distinctions_info_completed,
                'url': 'distinctions_info_view'
            },
            'activities_info': {
                'completed': self.activities_info_completed,
                'url': 'activities_info_view'
            },
            'academic_reports_info': {
                'completed': self.academic_reports_info_completed,
                'url': 'academic_reports_info_view'
            },
            'recommendations': {
                'completed': self.recommendations_completed,
                'url': 'recommendations_view'
            }
        }

    def update_completion_status(self):
        """Updates completion status for all sections based on field completion."""        
        # General information
        self.general_info_completed = all([
            self.first_name, 
            self.last_name, 
            self.dob != date(2025, 1, 1),
            self.gender,
            self.tel1,
            self.email1
        ])
        
        # School information
        self.school_info_completed = all([
            self.adv_school_name,
            self.adv_school_phone,
            self.adv_school_email,
            self.adv_curriculum,
            self.adv_location,
            self.olv_school_name,
            self.olv_school_phone,
            self.olv_school_email,
            self.olv_curriculum,
            self.olv_location,
            self.graduating_class_size,
            self.school_scheduling_system,
            self.high_school_edu_path
        ])
        
        # Academic information
        self.academic_info_completed = all([
            self.class_rank_reporting,
            self.rank_weighting,
            (not self.class_rank_reporting == 'exact' or self.class_rank is not None),
        ])
            
        
        # Career information
        self.career_info_completed = all([
            self.preferred_course_1,
            self.preferred_university_1
        ])
        
        # Test scores
        self.test_scores_completed = all([
            # Only require SAT scores if they've taken SAT
            (not self.sat_for_sat or all([
                self.sat_type,
                self.sat_rw_score,
                self.sat_math_score,
                self.sat_date
            ])),
            # Only require English scores if they've taken English test
            (not self.sat_for_eng or all([
                self.eng_type,
                self.eng_reading_score,
                self.eng_writing_score,
                self.eng_listening_score,
                self.eng_speaking_score,
                self.eng_date
            ]))
        ])
        
        # Writing section
        self.writing_completed = all([
            self.personal_statement,
            self.personal_statement_type,
            self.gap_year_essay if self.on_gap_year else True,
            self.school_transition_essay
        ])
        
        # Additional information
        self.additional_info_completed = all([
            (not self.covid_impact or self.covid_impact_details),
            (not self.has_disciplinary_violation or self.disciplinary_details),
            (not self.additional_circumstances or self.additional_circumstances_details)
        ])
        
        # Files and signature
        self.files_signature = all([
            self.rec_letter1 and self.rec_letter1.name != '',
            self.rec_letter2 and self.rec_letter2.name != '',
            self.csee_certificate and self.csee_certificate.name != '',
            self.acsee_certificate and self.acsee_certificate.name != '',
            self.olvl_transcripts and self.olvl_transcripts.name != '',
            self.adv_transcripts and self.adv_transcripts.name != '',
            self.signature and self.signature.strip() != ''
        ])

        self.save()

    def __str__(self):
        return f"{self.user.get_full_name()}"

class AcademicCourseReport(models.Model):
    SUBJECT_CHOICES = [
    ('Pre-Algebra', 'Pre-Algebra'),
    ('Algebra', 'Algebra'),
    ('Geometry', 'Geometry'),
    ('Trigonometry', 'Trigonometry'),
    ('Pre-Calculus', 'Pre-Calculus'),
    ('Calculus', 'Calculus'),
    ('Math (Other)', 'Math (Other)'),
    ('Biology', 'Biology'),
    ('Chemistry', 'Chemistry'),
    ('Physics', 'Physics'),
    ('Earth/Environmental Science', 'Earth/Environmental Science'),
    ('Science (Other)', 'Science (Other)'),
    ('English', 'English'),
    ('History/Social Science', 'History/Social Science'),
    ('Foreign/World Language', 'Foreign/World Language'),
    ('Physical Education/Health', 'Physical Education/Health'),
    ('Art (Visual or Performing)', 'Art (Visual or Performing)'),
    ('Computer Science', 'Computer Science'),
    ('Religion', 'Religion'),
    ('Other/Elective', 'Other/Elective'),
    ]

    COURSE_LEVEL_CHOICES = [
    ('Regular/Standard', 'Regular/Standard'),
    ('Accelerated', 'Accelerated'),
    ('Advanced', 'Advanced'),
    ('Advanced Placement (AP)', 'Advanced Placement (AP)'),
    ('AS/A-level/International A-level, Cambridge AICE', 'AS/A-level/International A-level, Cambridge AICE'),
    ('College Prep', 'College Prep'),
    ('Dual Enrollment', 'Dual Enrollment'),
    ('Enriched', 'Enriched'),
    ('GCSE, IGCSE', 'GCSE, IGCSE'),
    ('Gifted', 'Gifted'),
    ('High Honors', 'High Honors'),
    ('Honors', 'Honors'),
    ('Intensive', 'Intensive'),
    ('International Baccalaureate (IB)', 'International Baccalaureate (IB)'),
    ('Pre-IB', 'Pre-IB'),
    ('Regents', 'Regents'),
    ('N/A', 'N/A'),
    ]
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="course_report")
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES, help_text="Select the subject area")
    name = models.CharField(max_length=255)
    level = models.CharField(max_length=255, choices=COURSE_LEVEL_CHOICES)
    leaving_exam_date = models.DateField()
    leaving_exam_score = models.CharField(max_length=255, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('F', 'F')], default='F')
    score_type = models.CharField(max_length=255, choices=[('Actual', 'Actual'), ('Predicted', 'Predicted')], default='Actual')
    leaving_exam_exam_board = models.CharField(max_length=255)
    def __str__(self):
        return f"{self.subject} - {self.level}"

class Activity(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="application_activities")
    activity_type = models.CharField(max_length=500, choices=[ ('Academic', 'Academic'),
                                ('Art', 'Art'),
                                ('Athletics', 'Athletics'),
                                ('Community Service', 'Community Service'),
                                ('Computer/Technology', 'Computer/Technology'),
                                ('Cultural', 'Cultural'),
                                ('Dance', 'Dance'),
                                ('Debate/Speech', 'Debate/Speech'),
                                ('Environmental', 'Environmental'),
                                ('Family Responsibilities', 'Family Responsibilities'),
                                ('Foreign Exchange', 'Foreign Exchange'),
                                ('Foreign Language', 'Foreign Language'),
                                ('Journalism', 'Journalism'),
                                ('Music: Instrumental', 'Music: Instrumental'),
                                ('Music: Vocal', 'Music: Vocal'),
                                ('Religious', 'Religious'),
                                ('Research', 'Research'),
                                ('Robotics', 'Robotics'),
                                ('School spirit', 'School spirit'),
                                ('Robotics', 'Robotics'),
                                ('Science/Math', 'Science/Math'),
                                ('Social Justice', 'Social Justice'),
                                ('Student Govt./Politics', 'Student Govt./Politics'),
                                ('Theatre/Drama', 'Theatre/Drama'),
                                ('Work(Paid)', 'Work(Paid)'),
                                ('Other Club/Activity', 'Other Club/Activity'),
    ])
    leadership_position = models.CharField(max_length=500, null=True, blank=True)
    organization_name = models.CharField(max_length=5005, null=True, blank=True)
    weeksperyear = models.PositiveIntegerField(null=True, blank=True)
    hoursperweek = models.PositiveIntegerField(null=True, blank=True)
    activity_description = models.TextField(blank=True,null=True, validators=[MaxLengthValidator(150)], help_text="Please describe this activity, including what you accomplished and any recognition you received, etc. (Max characters: 150)")
    outside_school = models.BooleanField(default=False)
    start_year = models.CharField(max_length=500, choices=[('Grade 9','Grade 9/ Form 3'),('Grade 10','Grade 10/ Form 4'),('Grade 11','Grade 11/ Form 5'),('Grade 12','Grade 12/ Form 6'),('Post Graduate','Post Graduate')], null=True, blank=True)
    end_year = models.CharField(max_length=500, null=True, blank=True, choices=[('Grade 9','Grade 9/ Form 3'),('Grade 10','Grade 10/ Form 4'),('Grade 11','Grade 11/ Form 5'),('Grade 12','Grade 12/ Form 6'),('Post Graduate','Post Graduate'),('N/A (Ongoing)','N/A (Ongoing)')])
    
    def __str__(self):
        return f"{self.activity_type} at {self.organization_name}"

class Distinction(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="application_distinctions")
    distinction_name = models.CharField(max_length=500, null=True, blank=True)
    level_of_rec = models.CharField(max_length=500, choices=[
                                ('School', 'School'),
                                ('District', 'District'),
                                ('Regional', 'Regional'),
                                ('National', 'National'),
                                ('International', 'International'),], null=True, blank=True)
    year = models.CharField(max_length=500, choices=[('Grade 9','Grade 9/ Form 3'),('Grade 10','Grade 10/ Form 4'),('Grade 11','Grade 11/ Form 5'),('Grade 12','Grade 12/ Form 6')], null=True, blank=True)
    
    def __str__(self):        
        return f"{self.distinction_name} - {self.level_of_rec}"

