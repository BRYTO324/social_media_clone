from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import Post, Comment, Like, Notification
from .forms import PostForm, CommentForm
from accounts.models import Follow

def home(request):
    if request.user.is_authenticated:
        # Get the users that the current user is following
        following = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
        posts = Post.objects.filter(author__in=following).order_by('-date_posted')
    else:
        posts = Post.objects.all().order_by('-date_posted')
    
    # Add like information for authenticated users
    if request.user.is_authenticated:
      for post in posts:
        post.user_has_liked = post.like_set.filter(user=request.user).exists()

    form = PostForm()
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            new_post = form.save(commit=False)
            new_post.author = request.user
            new_post.save()
            return redirect('home')
    
    context = {
        'posts': posts,
        'form': form,
    }
    return render(request, 'core/home.html', context)

@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all()
    comment_form = CommentForm()

    post.user_has_liked = post.like_set.filter(user=request.user).exists()
    
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.author = request.user
            new_comment.save()
            return redirect('post-detail', pk=post.pk)
    
    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'core/post_detail.html', context)


@login_required
def like_post(request):
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        post_id = request.POST.get('post_id')
        post = get_object_or_404(Post, id=post_id)
        
        # Check if user already liked the post
        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        if not created:
            # Unlike the post if already liked
            like.delete()
            liked = False
        else:
            liked = True
        
        return JsonResponse({
            'liked': liked, 
            'total_likes': post.total_likes()
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    if request.user != post.author:
        return redirect('home')
    
    if request.method == 'POST':
        post.delete()
        return redirect('home')
    
    return render(request, 'core/confirm_delete.html', {'post': post})

@login_required
def notifications(request):
    notifications = request.user.notifications.all()
    
    # Mark all as read when viewing notifications page
    if request.method == 'GET':
        notifications.filter(is_read=False).update(is_read=True)
    
    context = {
        'notifications': notifications
    }
    return render(request, 'core/notifications.html', context)

@login_required
def get_unread_notifications(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        unread_count = request.user.notifications.filter(is_read=False).count()
        recent_notifications = request.user.notifications.filter(is_read=False)[:5]
        
        notifications_data = []
        for notification in recent_notifications:
            notifications_data.append({
                'message': notification.get_message(),
                'url': notification.get_url(),
                'timestamp': notification.created.timestamp(),
                'is_read': notification.is_read
            })
        
        return JsonResponse({
            'unread_count': unread_count,
            'notifications': notifications_data
        })
    
    return JsonResponse({'unread_count': 0, 'notifications': []})

@login_required
def mark_notification_read(request, notification_id):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            notification = request.user.notifications.get(id=notification_id)
            notification.is_read = True
            notification.save()
            return JsonResponse({'success': True})
        except Notification.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Notification not found'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})

