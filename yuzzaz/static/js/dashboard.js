document.addEventListener('DOMContentLoaded', function() {
    // Theme Toggle
    const themeToggle = document.getElementById('theme-toggle');
    const moonIcon = document.getElementById('moon-icon');
    const sunIcon = document.getElementById('sun-icon');
    
    // Check for saved theme preference
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-mode');
        moonIcon.classList.add('d-none');
        sunIcon.classList.remove('d-none');
    }
    
    // Theme toggle functionality
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            moonIcon.classList.toggle('d-none');
            sunIcon.classList.toggle('d-none');
            
            // Save theme preference
            const isDark = document.body.classList.contains('dark-mode');
            localStorage.setItem('theme', isDark ? 'dark' : 'light');
        });
    }
    
    // Initialize Calendar
    const calendarEl = document.getElementById('calendar');
    if (calendarEl) {
        const calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: 'dayGridMonth',
            headerToolbar: {
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek,timeGridDay'
            },
            events: function(info, successCallback, failureCallback) {
                fetch('/calendar/events/')
                    .then(response => response.json())
                    .then(data => {
                        successCallback(data.events.map(event => ({
                            id: event.id,
                            title: event.title,
                            start: event.date,
                            description: event.description
                        })));
                    })
                    .catch(error => {
                        console.error('Error fetching events:', error);
                        failureCallback(error);
                    });
            },
            eventClick: function(info) {
                const modal = new bootstrap.Modal(document.getElementById('eventModal'));
                document.getElementById('eventTitle').textContent = info.event.title;
                document.getElementById('eventDescription').textContent = info.event.extendedProps.description;
                modal.show();
            },
            dayMaxEvents: true
        });
        calendar.render();
    }
    
    // Notification functionality
    window.markNotificationRead = function(notificationId) {
        fetch(`/notification/mark-read/${notificationId}/`)
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    const notification = document.getElementById(`notification-${notificationId}`);
                    if (notification) {
                        notification.remove();
                        
                        // Update notification count
                        const badge = document.querySelector('.notification-badge');
                        if (badge) {
                            const currentCount = parseInt(badge.textContent);
                            if (currentCount > 1) {
                                badge.textContent = currentCount - 1;
                            } else {
                                badge.remove();
                            }
                        }
                    }
                }
            })
            .catch(error => console.error('Error marking notification as read:', error));
    };
    
    // Initialize all dropdowns
    const dropdownElementList = document.querySelectorAll('.dropdown-toggle');
    const dropdownList = [...dropdownElementList].map(dropdownToggleEl => new bootstrap.Dropdown(dropdownToggleEl));
});
