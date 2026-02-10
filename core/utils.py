from django.contrib.auth.decorators import user_passes_test

def is_regular_user(user):
    return hasattr(user, 'userprofile') and user.userprofile.user_type == 'regular'

def is_service_provider(user):
    return hasattr(user, 'userprofile') and user.userprofile.user_type =='provider'

def is_event_organizer(user):
    return hasattr(user, 'userprofile') and user.userprofile.user_type == 'organizer'

def user_type_context(request):
    return {
        'is_provider': is_service_provider(request.user),
        'is_organizer': is_event_organizer(request.user),
    }

provider_required = user_passes_test(is_service_provider, login_url='/')
organizer_required = user_passes_test(is_event_organizer, login_url='/')