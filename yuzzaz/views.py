
import random
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import login as auth_login
from django.contrib import messages
from .models import CustomUser
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.sites.shortcuts import get_current_site
from .tokens import account_activation_token
from .forms import UserRegistrationForm, CustomUserForm, EventForm
from resources.forms import ResourceForm
from django.http import JsonResponse, HttpResponseForbidden
import datetime
from .models import Event, Assignment, Message, Application, CustomUser
from django.utils import timezone
from datetime import datetime
from cohort.models import SATTest, TestAttempt
from resources.models import Resource, UserResourceInteraction
from chat.models import ChatRoom
from staff.models import CalendarEvent, Notification, UserNotificationStatus
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from staff.models import CalendarEvent, AssignmentStatus, Assignment
from staff.forms import CalendarEventForm
from datetime import timedelta
from django.utils.timezone import now

User = get_user_model()

# Register view: Handles user registration and sending activation email
def register(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Deactivate account until email verification
            user.save()

            # Send activation email
            current_site = get_current_site(request)
            mail_subject = "Activate your user account"
            message = render_to_string("yuzzaz/activate_account.html", {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
                'protocol': 'https' if request.is_secure() else 'http',
                'current_year': datetime.datetime.now().year,
            })
            email = EmailMessage(mail_subject, message, to=[user.email])
            email.content_subtype = "html"  # Ensure the email content type is HTML
            email.send()

            messages.success(
                request, f"Dear {user.first_name}, we have sent an activation link to your email. Please check your email to complete registration.")
            return redirect('homepage')  # Redirect to login page
    else:
        form = UserRegistrationForm()

    return render(request, 'yuzzaz/register.html', {'form': form})


# Activate view: Handles the account activation via the token
def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, "Thank you for confirming your email. You can now log in.")
        return redirect('login')
    else:
        messages.error(request, "Activation link is invalid.")
        return redirect('homepage')


# def login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']

#         user = User.objects.filter(email=username).first()
#         if user is not None and user.check_password(password):
#             auth_login(request, user)
#             messages.success(request, "You have successfully logged in.")
#             return redirect('seniors_dashboard')
#             if user.is_staff:
#                 return redirect('staff:dashboard')
#             else:
#                 return redirect('your_normal_dashboard_url')
#         else:
#             messages.error(request, "Invalid credentials, please try again.")

#     return render(request, 'yuzzaz/login.html')


# from django.contrib.auth import authenticate, login as auth_login
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth.models import User

# def login(request):
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')

#         user = User.objects.filter(email=username).first()  # Get user by email
#         if user and user.check_password(password):  # Check password manually
#             auth_login(request, user)
#             messages.success(request, "You have successfully logged in.")

#             # Correct redirection logic
#             if user.is_staff:
#                 return redirect('staff_dashboard')
#             return redirect('seniors_dashboard')  # Default for non-staff users

#         messages.error(request, "Invalid credentials, please try again.")

#     return render(request, 'yuzzaz/login.html')


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = CustomUser.objects.filter(email=username).first()
        if user and user.check_password(password):
            auth_login(request, user)
            messages.success(request, "You have successfully logged in.")

            if user.is_staff:
                # return redirect('staff:staff_dashboard')  # Updated to use namespace
                return redirect('seniors_dashboard')

        messages.error(request, "Invalid credentials, please try again.")

    return render(request, 'yuzzaz/login.html')

    
def homepage(request):
        return render(request, 'yuzzaz/homepage.html')

# @login_required
# def seniors_dashboard(request):
#     # Get user's notifications
#     # notifications = request.user.notifications.filter(is_read=False)
#     announcements = Notification.objects.filter(is_announcement=True)
    
#     # Get user-specific unread notifications
#     user_notifications = request.user.notifications.filter(is_read=False)
    
#     # Combine user notifications and announcements (make sure to concatenate in the right order)
#     notifications = user_notifications | announcements
    
#     # Separate unread and read notifications
#     unread_notifications = notifications.filter(is_read=False)
#     read_notifications = notifications.filter(is_read=True)
    
#     # Get user's events
#     events = request.user.events.all()
    
#     # Get available SAT tests that haven't been attempted or completed
#     available_sat_tests = SATTest.objects.filter(
#         release_date__lte=timezone.now(),
#         deadline__gte=timezone.now()
#     ).exclude(
#         testattempt__user=request.user,
#         testattempt__completed=True
#     ).count()
    
#     # Get assignments count (including SAT tests)
#     assignments_count = Assignment.objects.filter(
#         user=request.user, 
#         is_completed=False,
#         due_date__gte=datetime.datetime.now()
#     ).count() + available_sat_tests
    
#     # Get unread messages count
#     unread_messages = Message.objects.filter(
#         recipient=request.user,
#         is_read=False
#     ).count()
    
#     # Get applications count
#     applications_count = Application.objects.filter(
#         user=request.user
#     ).count()
    
#     context = {
#         'notifications': notifications,
#         'events': events,
#         'unread_count': notifications.count(),
#         'assignments_count': assignments_count,
#         'unread_messages': unread_messages,
#         'applications_count': applications_count,
#         'sat_tests_count': available_sat_tests,
#         'unread_notifications': unread_notifications,
#         'read_notifications': read_notifications,
#     }

#     return render(request, 'yuzzaz/dashboard.html', context)

def get_dashboard_context(request):
    user = request.user

    # Notifications
    notifications = Notification.objects.filter(Q(is_public=True) | Q(user=user)).distinct()
    read_ids = set(UserNotificationStatus.objects.filter(
        user=user,
        is_read=True,
        notification__in=notifications
    ).values_list('notification_id', flat=True))
    for note in notifications:
        note.is_unread = note.id not in read_ids

    has_unread_notifications = any(note.is_unread for note in notifications)
    unread_notification = UserNotificationStatus.objects.filter(
        user=user, notification__in=notifications, is_read=False
    ).exists()

    # Messages
    unread_messages = Message.objects.filter(
        recipient=user,
        is_read=False
    ).count()

    # Assignments and SAT
    available_sat_tests = SATTest.objects.filter(
        release_date__lte=timezone.now(),
        deadline__gte=timezone.now()
    ).exclude(
        testattempt__user=user,
        testattempt__completed=True
    ).count()

    assignments_count = Assignment.objects.filter(
        user=user,
        # is_completed=False,
        due_date__gte=datetime.now()
    ).count() + available_sat_tests

    # Applications
    applications_count = Application.objects.filter(user=user).count()

    # Chat
    room_id = 10  # You can parameterize this later if needed
    room = ChatRoom.objects.get(pk=room_id)
    recent_messages = room.messages.select_related('sender').order_by('-created_at')[:5]
    chat_rooms = ChatRoom.objects.filter(participants=user)

    # Resources
    resources = Resource.objects.all()
    recommended_resources = random.sample(list(resources), min(4, resources.count()))

    # Events
    events = user.events.all()
    upcoming_events = CalendarEvent.objects.filter(
        Q(creator=user) | Q(participants=user) | Q(is_public=True),
        end_date__gte=timezone.now(),
        end_date__lte=timezone.now() + timedelta(days=7)
    ).distinct().order_by('end_date')[:5]

    upcoming_count = upcoming_events.count()
    user_list = User.objects.all()

    return {
        'events': events,
        'assignments_count': assignments_count,
        'applications_count': applications_count,
        'sat_tests_count': available_sat_tests,
        'recent_messages': recent_messages,
        'room_id': room_id,
        'chat_rooms': chat_rooms,
        'resources': recommended_resources,
        'resourcez': resources,
        'upcoming_events': upcoming_events,
        'upcoming_count': upcoming_count,
        'user_list': user_list,
        'notifications': notifications,
        'has_unread_notifications': has_unread_notifications,
        'unread_notification': unread_notification,
    }

@login_required
def seniors_dashboard(request):
    # announcements = Notification.objects.filter(is_public=True)
    # announcements = Notification.objects.filter(     Q(is_public=True) | Q(user=request.user) ).distinct() 
    # notifications_with_status = []
    # for note in announcements:
    #     is_unread = UserNotificationStatus.objects.filter(user=request.user, notification=note, is_read=False).exists()
    #     notifications_with_status.append({
    #         'note': note,
    #         'is_unread': is_unread
    # })

    notifications = Notification.objects.filter(Q(is_public=True) | Q(user=request.user)).distinct()
    read_ids = set(UserNotificationStatus.objects.filter(
    user=request.user,
    is_read=True,
    notification__in=notifications
    ).values_list('notification_id', flat=True))

    for note in notifications:
        note.is_unread = note.id not in read_ids

    user_notifications = request.user.notifications.filter(is_public=True)
    # notifications = user_notifications | announcements
    # unread_notifications = notifications.filter(is_read=False)
    # read_notifications = notifications.filter(is_read=True)
    events = request.user.events.all()
    
    available_sat_tests = SATTest.objects.filter(
        release_date__lte=timezone.now(),
        deadline__gte=timezone.now()
    ).exclude(
        testattempt__user=request.user,
        testattempt__completed=True
    ).count()
    assignments_count = Assignment.objects.filter(
        user=request.user, 
        due_date__gte=datetime.now()
    ).count() + available_sat_tests
    unread_messages = Message.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    applications_count = Application.objects.filter(
        user=request.user
    ).count()

    room_id = 10  # Or dynamically determine this
    room = ChatRoom.objects.get(pk=room_id)
    recent_messages = room.messages.select_related('sender').order_by('-created_at')[:5]
    chat_rooms = ChatRoom.objects.filter(participants=request.user)
    resources = Resource.objects.all()
    all_resources = list(Resource.objects.all())
    recommended_resources = random.sample(all_resources, min(len(all_resources), 4))  # 4 random ones
    upcoming_events = CalendarEvent.objects.filter(
        Q(creator=request.user) | 
        Q(participants=request.user) |
        Q(is_public=True),
        end_date__gte=timezone.now(),
        end_date__lte=timezone.now() + timedelta(days=7)
    ).distinct().order_by('end_date')[:5]
    
    upcoming_count = upcoming_events.count()
    user_list = User.objects.all()
    has_unread_notifications = any(
    not UserNotificationStatus.objects.filter(user=request.user, notification=note, is_read=True).exists()
    for note in notifications
    )
    unread_notification = UserNotificationStatus.objects.filter(user=request.user, notification__in=notifications, is_read=False).exists()


    assignments = Assignment.objects.order_by('-due_date')[:5]

    # Prefetch user statuses for these assignments
    statuses = AssignmentStatus.objects.filter(
        user=request.user, assignment__in=assignments
    )
    status_map = {s.assignment_id: s.status for s in statuses}
    context = {
        # 'notifications': notifications_with_status,
        'events': events,
        'assignments_count': assignments_count,
        'applications_count': applications_count,
        'sat_tests_count': available_sat_tests,
        'recent_messages': recent_messages,
        'room_id': room_id,
        'chat_rooms' :chat_rooms,
        'resources': recommended_resources,
        'resourcez': resources,
        'upcoming_events': upcoming_events,
        'upcoming_count': upcoming_count,
        'user_list': user_list,
        'notifications': notifications,
        'assignments': assignments,
        'status_map': status_map,
        'has_unread_notifications': has_unread_notifications,
        'unread_notification': unread_notification,
    }

    return render(request, 'yuzzaz/dashboard.html', context)


# @login_required
# def calendar_modal_view(request):
#     print("📅 calendar_modal_view was called by:", request.user)
#     # Get all events for the current user (personal + public + shared)
#     # events = CalendarEvent.objects.filter(
#     #     Q(creator=request.user) |
#     #     Q(participants=request.user) |
#     #     Q(is_public=True)   
#     # ).distinct().order_by('start_date')
#     events = CalendarEvent.objects.all()
#     # Format events for FullCalendar
#     events_json = []
#     for event in events:
#         events_json.append({
#             'id': event.id,
#             'title': event.title,
#             'start': event.start_date.isoformat(),
#             'end': event.end_date.isoformat() if event.end_date else None,
#             'type': event.event_type,
#             'status': event.status,
#             'description': event.description,
#             'is_public': event.is_public,
#             'creator': event.creator.username,
#             'editable': event.creator == request.user,
#         })
#     return JsonResponse(events_json, safe=False)

from django.http import JsonResponse
from django.views.decorators.http import require_GET
# from .models import CalendarEvent
from datetime import datetime

from django.utils.timezone import make_aware
from django.db.models import Q
from datetime import datetime, time

# @login_required
# def events_by_date(request):
#     date_str = request.GET.get('date')
#     if not date_str:
#         return JsonResponse({'error': 'Date required'}, status=400)

#     try:
#         date = datetime.strptime(date_str, '%Y-%m-%d').date()
#     except ValueError:
#         return JsonResponse({'error': 'Invalid date format'}, status=400)

#     # Make datetime range timezone-aware
#     start_of_day = make_aware(datetime.combine(date, time.min))
#     end_of_day = make_aware(datetime.combine(date, time.max))

#     events = CalendarEvent.objects.filter(
#         start_date__lte=end_of_day,
#     ).filter(
#         Q(end_date__gte=start_of_day) | Q(end_date__isnull=True)
#     )

#     data = [
#         {
#             'title': event.title,
#             'type': event.event_type,
#             'description': event.description,
#             'date': event.start_date.strftime('%Y-%m-%d')
#         }
#         for event in events
#     ]
#     return JsonResponse(data, safe=False)

@login_required
def events_by_date(request):
    date_str = request.GET.get('date')
    if not date_str:
        return JsonResponse({'error': 'Date required'}, status=400)

    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Invalid date format'}, status=400)

    # Match only events where end_date.date() == target_date
    events = CalendarEvent.objects.filter(end_date__date=target_date)

    data = [
        {
            'title': event.title,
            'type': event.event_type,
            'description': event.description,
            'status': event.status,
            'date': event.end_date.strftime('%Y-%m-%d'),
            'startingdate': event.start_date.strftime('%Y-%m-%d')
        }
        for event in events
    ]

    return JsonResponse(data, safe=False)



# @require_GET
# def api_events(request):
#     year = request.GET.get('year')
#     month = request.GET.get('month')
    
#     try:
#         year = int(year)
#         month = int(month)
        
#         # Get start and end dates for the month
#         start_date = datetime(year, month, 1)
#         end_date = datetime(year, month + 1, 1) if month < 12 else datetime(year + 1, 1, 1)
        
#         # Get events for the current user (personal + public + shared)
#         events = CalendarEvent.objects.filter(
#             Q(creator=request.user) | 
#             Q(participants=request.user) |
#             Q(is_public=True),
#             start_date__gte=start_date,
#             start_date__lt=end_date
#         ).distinct().order_by('start_date')
        
#         # Format events for JSON response
#         events_data = []
#         for event in events:
#             events_data.append({
#                 'id': event.id,
#                 'title': event.title,
#                 'date': event.start_date.strftime('%Y-%m-%d'),
#                 'event_type': event.event_type,
#                 'status': event.status,
#                 'description': event.description,
#                 'is_public': event.is_public,
#                 'creator': event.creator.username,
#             })
        
#         return JsonResponse(events_data, safe=False)
        
#     except (ValueError, TypeError):
#         return JsonResponse([], safe=False)
    

@require_GET
def api_events(request):
    year = request.GET.get('year')
    month = request.GET.get('month')
    
    try:
        year = int(year)
        month = int(month)

        # Get start and end of the month
        start_date = datetime(year, month, 1)
        end_date = datetime(year, month + 1, 1) if month < 12 else datetime(year + 1, 1, 1)

        # Fetch events where end_date is within the month
        events = CalendarEvent.objects.filter(
            Q(creator=request.user) | 
            Q(participants=request.user) |
            Q(is_public=True),
            end_date__gte=start_date,
            end_date__lt=end_date
        ).distinct().order_by('end_date')

        # Format for response
        events_data = []
        for event in events:
            events_data.append({
                'id': event.id,
                'title': event.title,
                'date': event.end_date.strftime('%Y-%m-%d') if event.end_date else None,
                'event_type': event.event_type,
                'status': event.status,
                'description': event.description,
                'is_public': event.is_public,
                'creator': event.creator.username,
            })

        return JsonResponse(events_data, safe=False)

    except (ValueError, TypeError):
        return JsonResponse([], safe=False)


# @login_required
# def calendar_modal_view(request):
#     print("✅ calendar_modal_view hit by", request.user)

#     events = CalendarEvent.objects.all().values(
#         'id', 'title', 'start_date', 'end_date', 'event_type',
#         'status', 'description', 'is_public', 'creator_id'
#     )
#     return JsonResponse(list(events), safe=False)

# def calendar_modal_view(request):
    # print("view hit")
    # return JsonResponse({'message': 'ok'})


@login_required
def add_event_view(request):
    if request.method == 'POST':
        form = CalendarEventForm(request.POST, user=request.user)
        if form.is_valid():
            event = form.save(commit=False)
            event.creator = request.user
            event.save()
            form.save_m2m()  # Save the many-to-many participants field
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'event_id': event.id})
            return redirect('dashboard')
    else:
        form = CalendarEventForm(user=request.user)
    
    return render(request, 'partials/add_event_form.html', {'form': form, 'user_list': User.objects.all()})

@login_required
@require_http_methods(["DELETE"])
def delete_event_view(request, event_id):
    event = get_object_or_404(CalendarEvent, id=event_id, creator=request.user)
    event.delete()
    return JsonResponse({'success': True})




@login_required
def assignments(request):
    # Fetch assignments for the logged-in user
    assignments = Assignment.objects.filter(user=request.user, is_completed=False)
    context = {
        'assignments': assignments,
    }
    return render(request, 'yuzzaz/assignments.html', context)



@require_POST
@csrf_exempt
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    notification.is_read = True
    notification.save()
    return JsonResponse({'status': 'success'})

@login_required
def get_calendar_events(request):
    events = request.user.events.all()
    event_data = [{
        'id': event.id,
        'title': event.title,
        'date': event.date.strftime('%Y-%m-%d'),
        'description': event.description
    } for event in events]
    return JsonResponse({'events': event_data})

@login_required
def profile(request):
    user = request.user  # Get the current logged-in user
    if request.method == 'POST':
        form = CustomUserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('seniors_dashboard')  # Redirect to the same page
    else:
        form = CustomUserForm(instance=user)
    
    context = {
        'user': user,
        'form': form
    }
    context.update(get_dashboard_context(request))
    return render(request, 'yuzzaz/profile.html', context)


@login_required
def settings(request):
    context = get_dashboard_context(request)
    return render(request, 'yuzzaz/settings.html', context)

def logout(request):
    auth_logout(request)
    messages.success(request, "You have successfully logged out.")
    return redirect('login')

def counsellor_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_counsellor:
            return HttpResponseForbidden("You are not authorized to access this page. Please login as a counsellor.")
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def add_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.user = request.user
            event.save()
            messages.success(request, 'Event added successfully!')
            return redirect('staff:staff_dashboard')  # Redirect to a view that lists events
    else:
        form = EventForm()
    # return render(request, 'yuzzaz/add_event.html', {'form': form}) 
    return redirect('staff:staff_dashboard', {'form': form})



# views.py
from datetime import datetime
from django.shortcuts import render
from .models import Event
from django.core.serializers import serialize


def calendar_view(request):
    # Get the current year and month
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

    # Pass the current year, month, and events data to the template
    return render(request, 'yuzzaz/kalenda.html', {
        'current_year': current_year,
        'current_month': current_month,
        'events': events_data,  # Pass serialized events data
    })


@login_required
def upload_resource(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.uploaded_by = request.user
            resource.save()
            messages.success(request, 'Resource uploaded successfully!')
            return redirect('resources')
    else:
        form = ResourceForm()
    
    return render(request, 'yuzzaz/upload_resource_modal.html', {'form': form})

@login_required
def delete_resource(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id)
    resource.delete()
    messages.success(request, 'Resource deleted successfully!')
    return redirect('resources')

@login_required
def resource_detail(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id)
    context = {
        'resource': resource,
    }
    context.update(get_dashboard_context(request))
    return render(request, 'yuzzaz/resource_detail.html', context)


@login_required
def resources(request):
    resources = Resource.objects.all()
    favorite_ids = set(
        UserResourceInteraction.objects.filter(
            user=request.user,
            interaction_type='favorite'
        ).values_list('resource_id', flat=True)
    )
    context = {
        'favorite_ids': favorite_ids,
        'resources': resources,
        'documents': resources.filter(resource_type__iexact='document'),
        'videos': resources.filter(resource_type__iexact='video'),
        'links': resources.filter(resource_type__iexact='link'),
        'images': resources.filter(resource_type__iexact='image'),
        'audios': resources.filter(resource_type__iexact='audio'),
        'others': resources.filter(resource_type__iexact='other'),
    }
    context.update(get_dashboard_context(request))
    return render(request, 'yuzzaz/resources.html', context)



def search_resource(request):
    query = request.GET.get('q')
    resources = Resource.objects.all()
    if query:
        resources = resources.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(tags__icontains=query)  # Searching directly on the CharField tags
        ).distinct()
    context = {
        'resources': resources,
        'documents': resources.filter(resource_type__iexact='document'),
        'videos': resources.filter(resource_type__iexact='video'),
        'links': resources.filter(resource_type__iexact='link'),
        'images': resources.filter(resource_type__iexact='image'),
        'audios': resources.filter(resource_type__iexact='audio'),
        'others': resources.filter(resource_type__iexact='other'),
        'query': query,
    }
    context.update(get_dashboard_context(request))
    return render(request, 'yuzzaz/resources.html', context)



@login_required
def toggle_favorite(request, resource_id):
    resource = Resource.objects.get(pk=resource_id)
    interaction, created = UserResourceInteraction.objects.get_or_create(
        user=request.user,
        resource=resource,
        interaction_type='favorite'
    )

    if not created:
        # Already exists → user unlikes it
        interaction.delete()
        is_favorite = False
    else:
        # Just created → user liked it
        is_favorite = True

    return JsonResponse({'is_favorite': is_favorite})




def mark_notification_as_read(request, notification_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required.'}, status=401)

    notification = get_object_or_404(Notification, id=notification_id)

    status, created = UserNotificationStatus.objects.get_or_create(
        user=request.user,
        notification=notification
    )

    if not status.is_read:
        status.is_read = True
        status.read_at = now()
        status.save()

    return JsonResponse({
        'notification_id': notification.id,
        'title': notification.title,
        'is_read': status.is_read,
        'read_at': status.read_at.isoformat(),
        'newly_created': created
    })
    
@login_required
def fetch_notifications(request):
    notifications = Notification.objects.filter(
        is_public=True
    ) | Notification.objects.filter(user=request.user)
    notifications = notifications.order_by('-created_at')[:5]

    context = {'notifications': notifications}
    return render(request, 'partials/notifications_dropdown.html', context)


@login_required
def mark_all_notifications_as_read(request):
    notifications = Notification.objects.filter(user=request.user) | Notification.objects.filter(is_public=True)
    for notification in notifications:
        status, _ = UserNotificationStatus.objects.get_or_create(user=request.user, notification=notification)
        if not status.is_read:
            status.is_read = True
            status.read_at = now()
            status.save()
    return JsonResponse({'status': 'success', 'message': 'All notifications marked as read.'})
