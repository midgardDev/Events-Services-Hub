from django.shortcuts import render, get_object_or_404, redirect
from django.db import models
#from django.core.paginator import Paginator
#from .utils import is_service_provider, is_event_organizer 
from django.contrib.auth.models import User
from datetime import datetime
from django.utils import timezone
from datetime import date, time
from .models import Event, Service, Review, EventCategory
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from .forms import UserProfileForm
from django.contrib.auth.forms import UserCreationForm
from  .forms import UserRegistrationForm
from django.contrib.auth import login
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf  import pisa
from io import BytesIO
from icalendar import Calendar, Event as ICalEvent

def custom_dashboard(request):
    total_users = User.objects.count()
    total_events = Event.objects.count()
    total_services = Service.objects.count()
    total_reviews = Review.objects.count()
    
    context = {
        'total_users': total_users,
        'total_events': total_events,
        'total_services': total_services,
        'total_reviews': total_reviews,
        'current_year': datetime.now().year,
    }
    return render(request, 'admin/dashboard.html', context)

def home(request):
    categories = EventCategory.objects.all()
    services = Service.objects.filter(is_active=True)[:6]
    events = Event.objects.order_by('date')[:6]
    reviews = Review.objects.select_related('user', 'content_type').order_by('created_at')[:3]
    
    context = {
        'categories': categories,
        'services': services,
        'events': events,
        'reviews': reviews,
    }
    return render(request, 'admin/home.html', context)

def search_services(request):
    location = request.GET.get('location')
    category_id = request.GET.get('category')
    services = Service.objects.all()
    
    if location:
        services = services.filter(location__icontains=location)
    if category_id:
        services = services.filter(category_id=category_id)
    
    categories = EventCategory.objects.all()
    context = {
        'services': services,
        'categories': categories,
        'search_location': location,
        'search_category_id': category_id,
    }
    return render(request, 'admin/search_results.html', context)

def service_detail(request, id):
    service = get_object_or_404(Service, id=id)
    return render(request, 'admin/service_detail.html', {'service': service})

def all_services(request):
    services = Service.objects.all()
    return render(request, 'admin/all_services.html', {'services': services})
    
def all_events(request):
    events = Event.objects.all().order_by('-created_at')
    return render(request, 'admin/all_events.html', {'events': events})
def event_detail(request, id):
    event = get_object_or_404(Event, id=id)
    return render(request, 'admin/event_detail.html', {'event': event})
def current_year(request):
    return {'current_year': datetime.now().year}

from django.core.paginator import Paginator

def search(request):
    query = request.GET.get('q', '')
    search_type = request.GET.get('type', 'services')
    category_id = request.GET.get('category')
    
    if search_type in ['services', 'all']:
        services = Service.objects.all()
        if query:
            services = services.filter(
                models.Q(name__icontains=query) |
                models.Q(description__icontains=query)
            )
        if category_id:
            services = services.filter(category_id=category_id)
        services = services[:6]  # Limit to 6 results
    
    if search_type in ['events', 'all']:
        events = Event.objects.all()
        if query:
            events = events.filter(
                models.Q(title__icontains=query) |
                models.Q(description__icontains=query)
            )
        if category_id:
            events = events.filter(category_id=category_id)
        events = events[:6]  # Limit to 6 results
    
    context = {
        'query': query,
        'services': services if 'services' in locals() else None,
        'events': events if 'events' in locals() else None,
        'categories': EventCategory.objects.all(),
    }
    return render(request, 'admin/search_results.html', context)

def signup(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            profile = user.userprofile
            profile.user_type = form.cleaned_data['user_type']
            profile.save()
            
            login(request, user)
            
            if profile.user_type == 'provider':
                return redirect('provider_redirect')
            elif profile.user_type == 'organizer':
                return redirect('organizer_redirect')
            
            return redirect('home')
    else:
        form = UserRegistrationForm
    return render(request, 'registration/signup.html', {'form': form})
        
 
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.urls import reverse
from .models import UserProfile
from .forms import UserProfileForm 
from .forms import ServiceForm
from .forms import EventForm

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    
    def get_success_url(self):
        try:
            profile = self.request.user.userprofile
            if profile.user_type == 'provider':
                return reverse('provider_redirect')
            elif profile.user_type == 'organizer':
                return reverse('organizer_redirect')
        except UserProfile.DoesNotExist:
            pass
        return reverse('home')

@login_required
def provider_redirect(request):
    if not hasattr(request.user, 'userprofile') or request.user.userprofile.user_type != 'provider':
        return redirect('home')
    services = Service.objects.filter(user=request.user).order_by('-created_at')[:5]
    return render(request, 'admin/provider_placeholder.html', {
        'services': services,
        'service_count': services.count()
    })
    
@login_required
def organizer_redirect(request):
    if not hasattr(request.user, 'userprofile') or request.user.userprofile.user_type != 'organizer':
        return redirect('home')
    
    today = timezone.now().date()
    current_time = timezone.now().time()
    search_query = request.GET.get('q', '')
    upcoming_events = Event.objects.filter(
        organizer=request.user
    ). filter(
        models.Q(date__gt=today) |
        models.Q(date=today, start_time__gte=current_time)
    ).order_by('date', 'start_time')
    
    if search_query:
        upcoming_events = upcoming_events.filter(
            models.Q(title__icontains=search_query) |
            models.Q(location__icontains=search_query) |
            models.Q(description__icontains=search_query)
        )
        
    upcoming_events = upcoming_events[:6]
    context = {
        'upcoming_events': upcoming_events,
        'search_query': search_query
    }
    
    return render(request, 'admin/organizer_placeholder.html', context)

@login_required
def profile_view(request):
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'admin/profile.html', {
        'form': form,
        'profile': profile
    })


@login_required
def provider_redirect(request):
    if not hasattr(request.user, 'userprofile') or request.user.userprofile.user_type != 'provider':
        return redirect('home')
    
    services = Service.objects.filter(user=request.user)
    total_services = services.count()
    total_bookings = 0  
    avg_rating = "4.5"
    
    return render(request, 'admin/provider_placeholder.html', {
        'services': services,
        'total_services': total_services,
        'total_bookings': total_bookings,
        'avg_rating': avg_rating
    })

'''def organizer_redirect(request):
    return render (request, 'admin/organizer_placeholder.html')'''

@login_required
def add_service(request):
    if not hasattr(request.user, 'userprofile') or request.user.userprofile.user_type != 'provider':
        return redirect('home')
    
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save(commit=False)
            service.user = request.user
            service.save()
            messages.success(request, "Service {Service.name} added successfully!")
            return redirect('provider_redirect')
    else:
        form = ServiceForm()
    return render(request, 'admin/add_service.html', {'form': form})

@login_required
def edit_service(request, id):
    service = get_object_or_404(Service, id=id, user=request.user)
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service updated successfully!")
            return redirect('provider_redirect')
    else:
        form = ServiceForm(instance=service)
    
    return render(request, 'admin/edit_service.html',{
        'form':form,
        'service': service
    })
    
@login_required
def toggle_service_status(request, id):
    service = get_object_or_404(Service, id=id, user=request.user)
    service.is_active = not service.is_active
    service.save()
    messages.success(request, f"Service status updated to {'Active' if service.is_active else 'pending'}")
    return redirect('provider_redirect')

@login_required
def delete_service(request, id):
    service = get_object_or_404(Service, id=id, user=request.user)
    if request.method == 'POST':
        service.delete()
        messages.success(request, "Servce deleted Successfully!")
        return redirect('provider_redirect')
    return redirect('provider_redirect')

@login_required
def create_event(request):
    if not request.user.userprofile.user_type == 'organizer':
        return redirect('home')
    '''if not hasattr(request.user, 'userprofile') or request.user.userprofile.user_type != 'organizer':
        return redirect('home')'''
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, "Event added successfully!")
            return redirect('organizer_redirect')
    else:
        form = EventForm()
    return render(request, 'admin/create_event.html', {'form': form})

@login_required
def edit_event(request, id):
    event = get_object_or_404(Event, id=id, organizer=request.user)
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, "Event updated successfully!")
            return redirect('organizer_redirect')
        
    else:
        form = EventForm(instance=event)
        
    return render(request, 'admin/edit_event.html',{
        'form': form,
        'event': event
    })
    
@login_required 
def delete_event(request, id):
    event = get_object_or_404(Event, id=id, organizer=request.user)
    if request.method == 'POST':
        event_name = event.title
        event.delete()
        messages.success(request, f"Event '{event_name}' was dleted successfully!")
        return redirect('organizer_redirect')
    return redirect('organizer_redirect')

@login_required
def generate_event_report(request):
    today = timezone.now().date()
    current_time = timezone.now().time()
    events = Event.objects.filter(
        organizer=request.user,
        date__gte=today
    ).order_by('date')
    
    context = {
        'events': events,
        'organizer': request.user,
        'generated_on': timezone.now()
    }
    
    template = get_template('admin/event_report_pdf.html')
    html = template.render(context)
    result = BytesIO()
    
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'filename="events_report.pdf"'
        return response
    return HttpResponse("Error generating PDF", status=400)

@login_required
def service_report(request):
    services = Service.objects.filter(user=request.user)
    
    context = {
        'services': services,
        'provider': request.user,
        'generated_on': timezone.now()
    }
    
    template = get_template('admin/service_report_pdf.html')
    html = template.render(context)
    
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'filename="services_report.pdf"'
        return response
    return HttpResponse("Error generating PDF", status=400)
    
'''def custom_dashboard(request):
    return render(request, 'admin/dashboard.html', context)'''
