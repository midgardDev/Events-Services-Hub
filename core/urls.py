from django.urls import path 
from . import views
from django.contrib.auth import views as auth_views
from .views import CustomLoginView
from django.contrib.auth.views import LogoutView
from django.conf import settings
from django.conf.urls.static import static
from .views import create_event
from .views import add_service
from .views import edit_service
#from .admin_dashboard import dashboard_view

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_services, name='search_services'),
    path('service/<int:id>/', views.service_detail, name='service_detail'),
    path('services/', views.all_services, name='all_services'),
    #path('admin-dashboard/', dashboard_view, name='admin-dashboard'),
    path('custom-dashboard/', views.custom_dashboard, name='custom_dashboard'),
    path('events/', views.all_events, name='all_events'),
    path('event/<int:id>/', views.event_detail, name='event_detail'),
    path('search/', views.search, name='search'),
    path('login/', CustomLoginView.as_view(), name='login'),
    #path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', LogoutView.as_view(template_name='registration/logged_out.html', next_page='home'), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
    path('profile/', views.profile_view, name='profile'),
    path('provider/', views.provider_redirect, name='provider_redirect'),
    path('organizer/', views.organizer_redirect, name='organizer_redirect'),
    path('services/add', add_service, name='add_service'),
    path('events/create/', create_event, name='create_event'),
    path('services/edit/<int:id>/', edit_service, name='edit_service'),
    path('services/delete/<int:id>/', views.delete_service, name='delete_service'),
    path('services/toggle-status/<int:id>/', views.toggle_service_status, name='toggle_service_status'),
    path('events/edit/<int:id>/', views.edit_event, name='edit_event'),
    path('events/delete/<int:id>/', views.delete_event, name='delete_event'),
    path('events/report/', views.generate_event_report, name='event_report'),
    path('services/report', views.service_report, name='service_report'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)