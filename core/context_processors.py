from django.contrib.auth.models import User
from accounts.models import Follow

def sidebar_data(request):
    trending_users = User.objects.all().order_by('-date_joined')[:10]
    suggested_users = User.objects.exclude(id=request.user.id)[:10] if request.user.is_authenticated else []
    
    return {
        'trending_users': trending_users,
        'suggested_users': suggested_users,
    }