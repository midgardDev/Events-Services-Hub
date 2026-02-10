from django.contrib.admin import AdminSite

from django.urls import path
from django.contrib.admin.views.decorators import staff_member_required
#from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import Event, Service, Review


class CustomAdminSite(AdminSite):
    site_header = "Local Events & Services Hub Admin"
    side_title = "LocalHub Admin Portal"
    index_title = "Welcome to the Admin Dashboard"
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('custom-dashboard/', self.admin_view(self.dashboard_view), name='custom-dashboard'),
        ]
        return custom_urls + urls

    @staff_member_required
    def dashboard_view(request):
        total_users = User.objects.count()
        total_events = Event.objects.count()
        total_services = Service.objects.count()
        total_reviews = Review.objects.count()
        
        print("TOTAL USERS:", total_users)
        print("TOTAL EVENTS:", total_events)
        print("TOTAL SERVICES:", total_services)
        print("TOTAL REVIEWS:", total_reviews)
        
        context = {
            'total_users': total_users,
            'total_events': total_events,
            'total_services': total_services,
            'total_reviews': total_reviews,
        }
        return render(request, 'admin/dashboard.html', context)
custom_admin_site = CustomAdminSite(name='custom_admin')