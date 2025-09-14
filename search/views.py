from django.shortcuts import render
from django.contrib.auth.models import User
from django.db.models import Q
from core.models import Post

def search(request):
    query = request.GET.get('q', '')
    results = {
        'users': [],
        'posts': []
    }
    
    if query:
        # Search users
        results['users'] = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id if request.user.is_authenticated else None)

    for post in results['posts']:
        post.user_has_liked = post.like_set.filter(user=request.user).exists()
    
        # Search posts
        if request.user.is_authenticated:
            # For authenticated users, show posts from followed users and their own posts
            from accounts.models import Follow
            following = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
            results['posts'] = Post.objects.filter(
                Q(content__icontains=query) &
                (Q(author=request.user) | Q(author__in=following))
            ).select_related('author').order_by('-date_posted')
        else:
            # For anonymous users, show all public posts
            results['posts'] = Post.objects.filter(
                content__icontains=query
            ).select_related('author').order_by('-date_posted')
    
    context = {
        'query': query,
        'results': results,
        'users_count': len(results['users']),
        'posts_count': len(results['posts'])
    }
    
    return render(request, 'search/results.html', context)