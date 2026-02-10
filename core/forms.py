from django.contrib.auth.models import User
from django import forms
from django.utils import timezone
from .models import UserProfile
from django.contrib.auth.forms import UserCreationForm
from .models import Service, Event, EventCategory
from django.contrib.auth import get_user_model

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    user_type = forms.ChoiceField(
        label="Account Type",
        choices=UserProfile.USER_TYPES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        help_text="Select your primary use for this account"
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'user_type']
        widgets = {
            'username': forms.TextInput(attrs={'autofocus': True})
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'profile_picture', 'bio', 'location']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about yourself...'}),
            'phone_number': forms.TextInput(attrs={'placeholder': '+254...'}),
        }
        
class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'business_name', 'description', 'category', 'location', 'contact_email', 'phone']
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'description': 'Describe your service in detail...'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+254...'}),
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-input',
                'accept': 'image/*'
            })
        } 
        labels = {
            'profile_picture': 'Service Image'
        }

get_user_model()

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'location', 'date', 'start_time', 'end_time', 'category', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Enter event details...'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control',
                                           'min': timezone.now().date()}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'step': '60', 'value': '19:00', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'step': '60', 'value': '20:00', 'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.FileInput(attrs={'class': 'form-control'})
        } 
        def clean(self):
            cleaned_data = super().clean()
            start = cleaned_data.get('start_time')
            end = cleaned_data.get('end_time')
            
            if start and end and start >= end:
                raise forms.ValidationError("Ent time must be after start time")
            return cleaned_data
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            
            if not self.instance.pk:
                self.initial['date'] = timezone.now().date()
            self.fields['organizer'] = forms.ModelChoiceField(
                queryset=User.objects.none(),
                widget=forms.HiddenInput()
            ) 
         
