from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from .forms import (
    GeneralInfoForm,
    SchoolInfoForm,
    AcademicInfoForm,
    CareerInfoForm,
    DocumentsForm,
    ActivityFormSet,
    DistinctionFormSet,
    AcademicCourseReportFormSet,
    ActivityForm,
    DistinctionForm,
    AcademicCourseReportForm,
    TestScoresForm,
    WritingForm,
    AdditionalInfoForm, 
    RecommendationsForm
)
from .models import SATTest, TestAttempt, Question, Answer, Choice, Application
from django.utils import timezone

# Create your views here.

@login_required
def sat_dashboard(request):
    # Get all tests
    tests = SATTest.objects.all().order_by('-release_date')
    now = timezone.now()
    
    test_data = []
    completed_count = 0
    available_count = 0
    
    for test in tests:
        attempt = TestAttempt.objects.filter(user=request.user, test=test).first()
        
        if attempt and attempt.completed:
            completed_count += 1
        elif test.release_date <= now <= test.deadline:
            available_count += 1
        
        # Calculate module scores
        module_scores = {}
        if attempt:
            for module, name in Question.MODULE_CHOICES:
                module_questions = test.question_set.filter(module=module)
                total = module_questions.count()
                if total > 0:  # Only process if there are questions for this module
                    module_answers = Answer.objects.filter(
                        attempt=attempt,
                        question__in=module_questions,
                        selected_choice__isnull=False
                    )
                    correct = module_answers.filter(selected_choice__is_correct=True).count()
                    
                    module_scores[module] = {
                        'name': dict(Question.MODULE_CHOICES)[module],
                        'correct': correct,
                        'total': total,
                        'percentage': (correct / total * 100) if total > 0 else 0
                    }
        
        test_data.append({
            'test': test,
            'attempt': attempt,
            'is_available': test.release_date <= now <= test.deadline,
            'module_scores': module_scores,
            'deadline_passed': test.deadline < now,
            'not_released': test.release_date > now,
        })
    
    context = {
        'test_data': test_data,
        'completed_count': completed_count,
        'available_count': available_count,
    }
    return render(request, 'cohort/sat_dashboard.html', context)

@login_required
def take_sat_test(request, test_id):
    test = get_object_or_404(SATTest, pk=test_id)
    
    # Get or create test attempt
    attempt, created = TestAttempt.objects.get_or_create(
        user=request.user,
        test=test,
        defaults={
            'current_module': 'english_1',
            'current_question': 1
        }
    )
    
    if created:
        return redirect('sat_question', test_id=test_id, question_number=1)
    else:
        return redirect('sat_question', test_id=test_id, question_number=attempt.current_question)

@login_required
def sat_question(request, test_id, question_number):
    test = get_object_or_404(SATTest, pk=test_id)
    attempt = get_object_or_404(TestAttempt, user=request.user, test=test)
    
    # Get current module questions
    module_questions = test.get_module_questions(attempt.current_module)
    total_questions = module_questions.count()
    
    # Get current question
    question = get_object_or_404(Question, 
        test=test, 
        module=attempt.current_module,
        number=question_number
    )
    
    # Get previous answer if it exists
    previous_answer = Answer.objects.filter(
        attempt=attempt,
        question=question
    ).first()
    
    # Get module progress
    modules = [
        ('english_1', 'English Module 1'),
        ('english_2', 'English Module 2'),
        ('math_1', 'Math Module 1'),
        ('math_2', 'Math Module 2')
    ]
    
    module_progress = {}
    current_module_found = False
    
    for module_key, module_name in modules:
        # Get questions for this module
        module_qs = test.get_module_questions(module_key)
        
        # Get answers for this module
        module_answers = Answer.objects.filter(
            attempt=attempt,
            question__module=module_key
        )
        
        # Module is done if we have answers for all questions
        is_done = module_answers.count() == module_qs.count()
        
        # Module is active if it's the current one
        is_active = module_key == attempt.current_module
        
        if is_active:
            current_module_found = True
        
        module_progress[module_key] = {
            'name': module_name,
            'done': is_done,
            'active': is_active
        }
    
    # Check if this is the last question of the module
    is_last_question = question_number == total_questions
    
    # Check if this is the last module
    current_module_index = [m[0] for m in modules].index(attempt.current_module)
    is_last_module = current_module_index == len(modules) - 1
    
    context = {
        'test': test,
        'question': question,
        'choices': question.choice_set.all(),
        'question_number': question_number,
        'total_questions': total_questions,
        'previous_answer': previous_answer,
        'module_progress': module_progress,
        'module_display': dict(modules)[attempt.current_module],
        'is_last_question': is_last_question,
        'is_last_module': is_last_module,
        'question_range': range(1, total_questions + 1)
    }
    return render(request, 'cohort/sat_test.html', context)

@login_required
@require_POST
def submit_answer(request, test_id):
    test = get_object_or_404(SATTest, pk=test_id)
    attempt = get_object_or_404(TestAttempt, user=request.user, test=test)
    
    # Get the question number from the form
    try:
        question_number = int(request.POST.get('question_number'))
    except (TypeError, ValueError):
        return redirect('sat_question', test_id=test_id, question_number=attempt.current_question)
    
    current_module = attempt.current_module
    
    # Get the current question
    question = get_object_or_404(Question, test=test, module=current_module, number=question_number)
    
    # Get the selected choice
    choice_id = request.POST.get('choice')
    if choice_id:
        choice = get_object_or_404(Choice, pk=choice_id, question=question)
        
        # Save or update the answer
        Answer.objects.update_or_create(
            attempt=attempt,
            question=question,
            defaults={'selected_choice': choice}
        )
    
    # Get all modules in order
    modules = ['english_1', 'english_2', 'math_1', 'math_2']
    current_module_index = modules.index(current_module)
    
    # Get questions in current module
    module_questions = test.get_module_questions(current_module)
    total_questions = module_questions.count()
    
    # Get the action from the form
    action = request.POST.get('action', 'save_continue')
    
    if action == 'complete_test':
        # Complete the test
        attempt.completed = True
        attempt.completed_at = timezone.now()
        attempt.save()
        return redirect('review_sat_test', test_id=test_id)
    
    elif action == 'next_module':
        # Move to first question of next module
        if current_module_index < len(modules) - 1:
            attempt.current_module = modules[current_module_index + 1]
            attempt.current_question = 1
            attempt.save()
            
    elif action == 'complete_module':
        # Stay on the last question but mark it as answered
        attempt.current_question = question_number
        attempt.save()
        
    else:  # save_continue
        if question_number < total_questions:
            # Move to next question in current module
            attempt.current_question = question_number + 1
            attempt.save()
        elif current_module_index < len(modules) - 1:
            # Move to first question of next module
            attempt.current_module = modules[current_module_index + 1]
            attempt.current_question = 1
            attempt.save()
    
    return redirect('sat_question', test_id=test_id, question_number=attempt.current_question)

@login_required
def review_sat_test(request, test_id):
    test = get_object_or_404(SATTest, pk=test_id)
    attempt = get_object_or_404(TestAttempt, user=request.user, test=test)
    
    # Get all answers for this attempt
    answers = Answer.objects.filter(attempt=attempt).select_related(
        'question', 
        'selected_choice'
    ).prefetch_related(
        'question__choice_set'
    ).order_by('question__module', 'question__number')
    
    # Group answers by module and calculate scores
    answers_by_module = {}
    for answer in answers:
        module = answer.question.get_module_display()
        if module not in answers_by_module:
            answers_by_module[module] = {'answers': [], 'correct': 0, 'total': 0}
        answers_by_module[module]['answers'].append(answer)
        answers_by_module[module]['total'] += 1
        if answer.is_correct:
            answers_by_module[module]['correct'] += 1
    
    # Calculate overall statistics
    total_questions = answers.count()
    correct_answers = sum(1 for answer in answers if answer.is_correct)
    correct_percentage = round((correct_answers / total_questions * 100) if total_questions > 0 else 0)
    
    # Calculate time taken
    if attempt.completed_at and attempt.started_at:
        time_diff = attempt.completed_at - attempt.started_at
        hours = time_diff.seconds // 3600
        minutes = (time_diff.seconds % 3600) // 60
        time_taken = f"{hours}h {minutes}m" if hours > 0 else f"{minutes}m"
    else:
        time_taken = "N/A"
    
    context = {
        'test': test,
        'attempt': attempt,
        'answers_by_module': answers_by_module,
        'total_questions': total_questions,
        'correct_count': correct_answers,
        'correct_percentage': correct_percentage,
        'time_taken': time_taken,
    }
    return render(request, 'cohort/sat_review.html', context)

@login_required
def resume_sat_test(request, test_id):
    test = get_object_or_404(SATTest, id=test_id)
    attempt = TestAttempt.objects.filter(test=test, user=request.user, completed=False).first()
    
    if not attempt:
        # If no incomplete attempt exists, redirect to start a new test
        return redirect('take_sat_test', test_id=test_id)
    
    # Get the last answered question or start from the first unanswered one
    last_answer = Answer.objects.filter(attempt=attempt).order_by('question__number').last()
    if last_answer:
        next_question = last_answer.question.number + 1
    else:
        next_question = 1
    
    return redirect('sat_question', test_id=test_id, question_number=next_question)

@login_required
def test_results(request, test_id):
    test = get_object_or_404(SATTest, id=test_id)
    attempt = TestAttempt.objects.filter(test=test, user=request.user).first()
    
    if not attempt:
        messages.error(request, "No test attempt found.")
        return redirect('sat_dashboard')
    
    # Calculate results per module
    module_results = {}
    for answer in attempt.answers.all():
        module = answer.question.module
        if module not in module_results:
            module_results[module] = {'correct': 0, 'total': 0}
        
        module_results[module]['total'] += 1
        if answer.is_correct:
            module_results[module]['correct'] += 1
    
    # Calculate percentages
    for module in module_results:
        correct = module_results[module]['correct']
        total = module_results[module]['total']
        module_results[module]['percentage'] = (correct / total) * 100 if total > 0 else 0
    
    context = {
        'test': test,
        'attempt': attempt,
        'module_results': module_results,
        'total_questions': attempt.answers.count(),
        'correct_answers': attempt.answers.filter(is_correct=True).count(),
    }
    
    return render(request, 'cohort/test_results.html', context)

def get_next_module(current_module):
    module_order = ['english_1', 'english_2', 'math_1', 'math_2']
    try:
        current_index = module_order.index(current_module)
        if current_index < len(module_order) - 1:
            return module_order[current_index + 1]
    except ValueError:
        pass
    return None

def get_module_progress(test, attempt):
    modules = {
        'english_1': {'name': 'English Module 1', 'done': False},
        'english_2': {'name': 'English Module 2', 'done': False},
        'math_1': {'name': 'Math Module 1', 'done': False},
        'math_2': {'name': 'Math Module 2', 'done': False}
    }
    
    # Mark current and previous modules
    module_order = ['english_1', 'english_2', 'math_1', 'math_2']
    current_index = module_order.index(attempt.current_module)
    
    for i, module in enumerate(module_order):
        # Get questions for this module
        module_qs = test.get_module_questions(module)
        
        # Get answers for this module
        module_answers = Answer.objects.filter(
            attempt=attempt,
            question__module=module
        )
        
        # Module is done if we have answers for all questions
        is_done = module_answers.count() == module_qs.count()
        
        # Module is active if it's the current one
        is_active = module == attempt.current_module
        
        if is_active:
            current_module_found = True
        
        modules[module]['done'] = is_done
        modules[module]['active'] = is_active
    
    return modules

@login_required
def preview_application_view(request):
    application = get_application_for_user(request.user)
    context = {
        'application': application,
    }
    return render(request, 'cohort/myapp.html', context)


def get_application_for_user(user):
    application, created = Application.objects.get_or_create(user=user)
    if created:
        print("A new Application instance was created.")
    else:
        print("Retrieved an existing Application instance.")
    return application

def save_application_data(application, form, request=None):
    if form.is_valid():
        for field, value in form.cleaned_data.items():
            setattr(application, field, value)
        application.save()
        return True
    else:
        if request:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in '{field}': {error}")
        return False

@login_required
def general_info_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = GeneralInfoForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your General Information!")
            return redirect('school_info_view')
    else:
        form = GeneralInfoForm(instance=application)
    context = {
        'form': form,
        'title': "General Information",
        'previous_url': None,
        'next_url': 'school_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)

@login_required
def school_info_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = SchoolInfoForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your School Information!")
            return redirect('academic_reports_info_view')
    else:
        form = SchoolInfoForm(instance=application)

    context = {
        'form': form,
        'title': "School Information",
        'previous_url': 'general_info_view',
        'next_url': 'academic_reports_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)



@login_required
def activities_info_view(request):
    from .forms import ActivityFormSet
    application = get_application_for_user(request.user)
    if request.method == "POST":
        formset = ActivityFormSet(request.POST, instance=application)
        if formset.is_valid():
            formset.save()
            application.update_completion_status()
            messages.success(request, "Successfully saved your Activities!")
            return redirect('distinctions_info_view')
    else:
        formset = ActivityFormSet(instance=application)
    context = {
        'formset': formset,
        'title': "Activities",
        'previous_url': 'school_info_view',
        'next_url': 'distinctions_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_formset.html', context)


@login_required
def distinctions_info_view(request):
    from .forms import DistinctionFormSet
    application = get_application_for_user(request.user)
    if request.method == "POST":
        formset = DistinctionFormSet(request.POST, instance=application)
        if formset.is_valid():
            formset.save()
            application.update_completion_status()
            messages.success(request, "Successfully saved your Distinctions!")
            return redirect('recs_info_view')
    else:
        formset = DistinctionFormSet(instance=application)
    context = {
        'formset': formset,
        'title': "Distinctions",
        'previous_url': 'activities_info_view',
        'next_url': 'academic_reports_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_formset.html', context)


@login_required
def academic_reports_info_view(request):
    from .forms import AcademicCourseReportFormSet
    application = get_application_for_user(request.user)
    if request.method == "POST":
        formset = AcademicCourseReportFormSet(request.POST, instance=application)
        if formset.is_valid():
            formset.save()
            application.update_completion_status()
            messages.success(request, "Successfully saved your Academic Reports!")
            return redirect('academic_info_view')
    else:
        formset = AcademicCourseReportFormSet(instance=application)
    context = {
        'formset': formset,
        'title': "Academic Reports",
        'previous_url': 'distinctions_info_view',
        'next_url': 'academic_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_formset.html', context)

@login_required
def academic_info_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = AcademicInfoForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Academic Information!")
            return redirect('career_info_view')
    else:
        form = AcademicInfoForm(instance=application)

    context = {
        'form': form,
        'title': "Academic Information",
        'previous_url': 'academic_reports_info_view',
        'next_url': 'career_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)


@login_required
def career_info_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = CareerInfoForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Career Information!")
            return redirect('test_scores_info_view')
    else:
        form = CareerInfoForm(instance=application)

    context = {
        'form': form,
        'title': "Career Information",
        'previous_url': 'academic_info_view',
        'next_url': 'test_scores_info_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)


@login_required
def test_scores_info_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = TestScoresForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Results!")
            return redirect('writing_form_view')
    else:
        form = TestScoresForm(instance=application)

    context = {
        'form': form,
        'title': "Results",
        'previous_url': 'career_info_view',
        'next_url': 'writing_form_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)

@login_required
def writing_form_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = WritingForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Writing Form!")
            return redirect('additional_info_form_view')
    else:
        form = WritingForm(instance=application)

    context = {
        'form': form,
        'title': "Writing Form",
        'previous_url': 'test_scores_info_view',
        'next_url': 'additional_info_form_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)


@login_required
def additional_info_form_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = AdditionalInfoForm(request.POST, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Additional Info!")
            return redirect('recommendations_form_view')
    else:
        form = AdditionalInfoForm(instance=application)

    context = {
        'form': form,
        'title': "Additional Information",
        'previous_url': 'writing_form_view',
        'next_url': 'recommendations_form_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)


@login_required
def recommendations_form_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = RecommendationsForm(request.POST, request.FILES, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Recommendations!")
            return redirect('documents_form_view')
    else:
        form = RecommendationsForm(instance=application)

    context = {
        'form': form,
        'title': "Recommendations",
        'previous_url': 'additional_info_form_view',
        'next_url': 'documents_form_view',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)


@login_required
def documents_form_view(request):
    application = get_application_for_user(request.user)
    if request.method == "POST":
        form = DocumentsForm(request.POST, request.FILES, instance=application)
        if save_application_data(application, form, request):
            application.update_completion_status()
            messages.success(request, "Successfully saved your Documents!")
            return redirect('app_dashboard')
    else:
        form = DocumentsForm(instance=application)

    context = {
        'form': form,
        'title': "Documents",
        'previous_url': 'recommendations_form_view',
        'next_url': 'app_dashboard',
        'application': application,
    }
    return render(request, 'cohort/application_form.html', context)

# @login_required
# def app_dashboard(request):
#     return render(request, 'cohort/myapp.html')


