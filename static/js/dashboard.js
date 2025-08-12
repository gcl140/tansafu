document.addEventListener('DOMContentLoaded', function() {
    // Initialize Lucide icons
    lucide.createIcons();

    // Theme toggling
    const themeToggle = document.getElementById('theme-toggle');
    const moonIcon = document.getElementById('moon-icon');
    const sunIcon = document.getElementById('sun-icon');

    function setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        if (theme === 'dark') {
            moonIcon.classList.add('d-none');
            sunIcon.classList.remove('d-none');
        } else {
            sunIcon.classList.add('d-none');
            moonIcon.classList.remove('d-none');
        }
    }

    themeToggle.addEventListener('click', () => {
        const currentTheme = localStorage.getItem('theme') || 'light';
        setTheme(currentTheme === 'light' ? 'dark' : 'light');
    });

    // Initialize theme
    setTheme(localStorage.getItem('theme') || 'light');

    // Calendar Implementation
    const calendarEl = document.getElementById('calendar');
    const calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        events: '/calendar/events/',
        eventClick: function(info) {
            const modal = new bootstrap.Modal(document.getElementById('eventModal'));
            document.getElementById('eventTitle').textContent = info.event.title;
            document.getElementById('eventDescription').textContent = info.event.extendedProps.description;
            modal.show();
        },
        dayCellDidMount: function(arg) {
            if (arg.date < new Date()) {
                arg.el.style.backgroundColor = '#f8f9fa';
                arg.el.style.cursor = 'not-allowed';
            }
        }
    });
    calendar.render();

    // Notification handling
    function markNotificationRead(notificationId) {
        fetch(`/notification/mark-read/${notificationId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                const notification = document.getElementById(`notification-${notificationId}`);
                notification.remove();
                
                // Update notification count
                const badge = document.querySelector('.notification-badge');
                const count = parseInt(badge.textContent) - 1;
                badge.textContent = count;
                if (count === 0) badge.style.display = 'none';
            }
        });
    }
});

 




















document.addEventListener('DOMContentLoaded', function() {
    var calendarEl = document.getElementById('calendar');
    var calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        events: function(info, successCallback, failureCallback) {
            fetch('/api/events/')
                .then(response => response.json())
                .then(data => {
                    successCallback(data.map(event => ({
                        title: event.title,
                        start: event.start_time,
                        end: event.end_time,
                        description: event.description,
                        backgroundColor: event.color || '#3788d8'
                    })));
                })
                .catch(error => {
                    failureCallback(error);
                });
        },
        eventClick: function(info) {
            document.getElementById('eventTitle').textContent = info.event.title;
            document.getElementById('eventTime').textContent = `${info.event.start.toLocaleString()} - ${info.event.end.toLocaleString()}`;
            document.getElementById('eventDescription').textContent = info.event.extendedProps.description || 'No description available';
            new bootstrap.Modal(document.getElementById('eventModal')).show();
        },
        height: '100%',
        dayMaxEvents: true
    });
    calendar.render();
});
