from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .forms import AssignmentForm, AssignmentQuestionFormSet, AssignmentAnswerFormSet
from .models import AssignmentQuestion, Assignment, AssignmentAnswer, AssignmentStatus
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from .models import Question, QuestionChoice
from resources.models import Resource
from .forms import QuestionForm, QuestionChoiceForm, ResourceForm
from datetime import datetime
from yuzzaz.models import Event
from django.core.serializers import serialize

User = get_user_model()

def is_staff(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_staff)
def staff_dashboard(request):
    announcements = Notification.objects.filter(is_announcement=True)
    
    # Get user-specific unread notifications
    user_notifications = request.user.notifications.filter(is_read=False)
    
    # Combine user notifications and announcements (make sure to concatenate in the right order)
    notifications = user_notifications | announcements
    
    # Separate unread and read notifications
    unread_notifications = notifications.filter(is_read=False)
    read_notifications = notifications.filter(is_read=True)
    all_users = User.objects.all()
    
    
    now = datetime.now()
    current_year = now.year
    current_month = now.month

    # Retrieve events for the current month
    events = Event.objects.filter(date__year=current_year, date__month=current_month)

    # Serialize the events into a JSON-serializable format (list of dictionaries)
    events_data = list(events.values('title', 'description', 'date'))
    
    # Format the 'date' field to be a string in 'YYYY-MM-DD' format
    for event in events_data:
        event['date'] = event['date'].strftime('%Y-%m-%d')

    context = {
        'unread_notifications': unread_notifications,
        'read_notifications': read_notifications,
        'all_users': all_users,
        'current_year': current_year,
        'current_month': current_month,
        'events': events_data,  # Pass serialized events data
    }
    return render(request, 'staff/staff_dashboard.html', context)

@user_passes_test(is_staff)
def question_management(request):
    questions = Question.objects.all().order_by('-created_at')
    form = QuestionForm()
    return render(request, 'staff/question_management.html', {
        'questions': questions,
        'form': form
    })

@user_passes_test(is_staff)
@require_http_methods(["POST"])
def add_question_choice(request):
    form = QuestionChoiceForm()
    return HttpResponse(
        f'<div class="choice-form" hx-target="this" hx-swap="outerHTML">'
        f'{form.as_p()}'
        f'<button type="button" class="remove-choice">Remove</button>'
        f'</div>'
    )

@user_passes_test(is_staff)
def resource_management(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.uploaded_by = request.user
            resource.save()
            return redirect('staff:resource_management')
    else:
        form = ResourceForm()
    resources = Resource.objects.all().order_by('-uploaded_at')
    return render(request, 'staff/resource_management.html', {
        'form': form,
        'resources': resources
    })





# @user_passes_test(is_staff)
# def create_assignment(request):
#     if request.method == 'POST':
#         form = AssignmentForm(request.POST)
#         formset = AssignmentQuestionFormSet(request.POST, queryset=AssignmentQuestion.objects.none())

#         if form.is_valid() and formset.is_valid():
#             assignment = form.save(commit=False)
#             assignment.user = request.user
#             assignment.save()

#             for question_form in formset:
#                 question = question_form.save(commit=False)
#                 question.assignment = assignment
#                 question.save()
#             messages.success(request, "Assignment created successfully.")
#             return redirect('seniors_dashboard')  # adjust to your route
#     else:
#         form = AssignmentForm()
#         formset = AssignmentQuestionFormSet(queryset=AssignmentQuestion.objects.none())

#     return render(request, 'assignments/create_assignment.html', {
#         'form': form,
#         'formset': formset
#     })

@user_passes_test(is_staff)
def create_or_edit_assignment(request, assignment_id=None):
    is_edit = assignment_id is not None
    assignment = get_object_or_404(Assignment, id=assignment_id) if is_edit else None

    if request.method == 'POST':
        form = AssignmentForm(request.POST, instance=assignment)
        formset = AssignmentQuestionFormSet(request.POST, instance=assignment)

        if form.is_valid() and formset.is_valid():
            assignment = form.save(commit=False)
            assignment.user = request.user
            assignment.save()

            formset.instance = assignment
            formset.save()

            messages.success(request, f"Assignment {'updated' if is_edit else 'created'} successfully.")
            return redirect('assignments_view')  # Adjust redirect as needed
    else:
        form = AssignmentForm(instance=assignment)
        formset = AssignmentQuestionFormSet(instance=assignment)

    return render(request, 'assignments/create_assignment.html', {
        'form': form,
        'formset': formset,
        'mode': 'edit' if is_edit else 'create',
        'assignment': assignment
    })

def assignments_view(request):
    assignments = Assignment.objects.all().order_by('-created_at')

    q = request.GET.get("q")
    type_filter = request.GET.get("type")

    if q:
        assignments = assignments.filter(assignment_name__icontains=q)
    if type_filter:
        assignments = assignments.filter(assignment_type=type_filter)

    return render(request, 'assignments/assignments.html', {
        'assignments': assignments
    })

def assignment_detail(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    return render(request, 'assignments/assignment_detail.html', {
        'assignment': assignment
    })



@login_required
def answer_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    questions = assignment.questions.all()

    # Prepare a dictionary of existing answers for the current user
    existing_answers = {
        answer.question_id: answer
        for answer in AssignmentAnswer.objects.filter(
            question__in=questions, user=request.user
        )
    }
    status_obj, _ = AssignmentStatus.objects.get_or_create(
        assignment=assignment,
        user=request.user
    )
    if status_obj.status == 'submitted':
        messages.success(request, "Assignment already submitted.")
        return redirect('assignments_view')

    if request.method == 'POST':
        for question in questions:
            answer = existing_answers.get(question.id) or AssignmentAnswer(
                user=request.user,
                question=question
            )

            # Handle question types
            if question.qntype == 'file_upload':
                uploaded_file = request.FILES.get(f"file_{question.id}")
                if uploaded_file:
                    answer.file = uploaded_file
                    answer.answer_text = ''  # Clear text if any

            elif question.qntype == 'multiple_choice':
                selected_option = request.POST.get(f"answer_text_{question.id}", '').strip()
                if selected_option:
                    answer.answer_text = selected_option
                    answer.file = None  # Clear file if any

            elif question.qntype in ['short_answer', 'long_text']:
                text_response = request.POST.get(f"answer_text_{question.id}", '').strip()
                if text_response:
                    answer.answer_text = text_response
                    answer.file = None  # Clear file if any

            answer.save()

        # Set or update status
        status_obj.status = 'submitted'
        status_obj.save()

        messages.success(request, "Assignment submitted successfully.")
        return redirect('assignments_view')  # Adjust as needed

    return render(request, 'assignments/answer_assignment.html', {
        'assignment': assignment,
        'questions': questions,
        'existing_answers': existing_answers
    })
