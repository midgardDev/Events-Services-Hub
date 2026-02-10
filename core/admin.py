
#from django.contrib import admin
from django.utils.html import format_html
from django.contrib import admin as django_admin

# Register your models here.
from .models import EventCategory, Event, Service, UserProfile, Review, ContactMessage

'''admin.site.register(EventCategory)(EventCategoryAdmin)
admin.site.register(Event)(EventAdmin)
admin.site.register(Service)
admin.site.register(UserProfile)
admin.site.register(Review)
admin.site.register(ContactMessage)'''


class ReviewInline(django_admin.TabularInline):
    model = Review
    extra = 0
    
class EventCategoryAdmin(django_admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    

class EventAdmin(django_admin.ModelAdmin):
    list_display = ('title', 'organizer', 'category', 'location', 'date', 'start_time', 'end_time', 'is_past_status', 'image_preview')
    list_filter = ('category', 'date')
    search_fields = ('title', 'location', 'organizer__username')
    inlines = [ReviewInline]
    readonly_fields = ('created_at', 'updated_at')
    
    def is_past_status(self, obj):
        return obj.is_past()
    is_past_status.boolean = True
    is_past_status.short_description = 'Completed'
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 50px; max-width: 50px;" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Preview'
        
    fieldsets = (
        ('Event Details', {
            'fields': ('title', 'description', 'category', 'location', 'date', 'start_time', 'end_time', 'image')
        }),
        ('Metadata', {
            'fields': ('organizer', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

class ServiceAdmin(django_admin.ModelAdmin):
    list_display = ('name', 'business_name', 'user', 'category', 'location', 'contact_email', 'phone', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'business_name', 'location', 'user__username', 'contact_email', 'phone')
    inlines = [ReviewInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'business_name', 'description', 'category')
        }),
        ('Contact Details', {
            'fields': ('contact_email', 'phone', 'location')
        }),
        ('User Information', {
            'fields': ('user',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  
        }),
    )

class UserProfileAdmin(django_admin.ModelAdmin):
    list_display = ('user', 'location', 'phone_number')
    search_fields = ('user__username', 'location')
    
class ReviewAdmin(django_admin.ModelAdmin):
    list_display = ('user', 'rating', 'content_type', 'object_id', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'content_type__model')

class ContactMessageAdmin(django_admin.ModelAdmin):
    list_display = ('name', 'email', 'sent_at')
    search_fields = ('name', 'email')
 
from .admin_dashboard import custom_admin_site as admin   
admin.register(EventCategory, EventCategoryAdmin)
admin.register(Event, EventAdmin)
admin.register(Service, ServiceAdmin)
admin.register(UserProfile, UserProfileAdmin)
admin.register(Review, ReviewAdmin)
admin.register(ContactMessage, ContactMessageAdmin)
