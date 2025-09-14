from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Q, Max
from accounts.models import Follow
from .models import Thread, Message
from .forms import MessageForm
from django.contrib import messages

@login_required
def inbox(request):
    # Get all threads where the current user is a participant
    threads = Thread.objects.filter(
        Q(participant1=request.user) | Q(participant2=request.user)
    ).annotate(
        last_message=Max('messages__timestamp')
    ).order_by('-last_message')
    
    # Get follow relationships for new message modal
    following = Follow.objects.filter(follower=request.user).exclude(following=request.user)
    
    context = {
        'threads': threads,
        'following': following,
    }
    return render(request, 'messaging/inbox.html', context)

@login_required
@login_required
def thread_view(request, username):
    other_user = get_object_or_404(User, username=username)
    
    # Check if users follow each other
    follows_each_other = Follow.objects.filter(
        follower=request.user, 
        following=other_user
    ).exists() and Follow.objects.filter(
        follower=other_user, 
        following=request.user
    ).exists()
    
    if not follows_each_other:
        messages.error(request, 'You can only message users who follow you back.')
        return redirect('inbox')
    
    # Get or create thread - ensure consistent ordering of participants
    user1, user2 = sorted([request.user, other_user], key=lambda u: u.id)
    thread, created = Thread.objects.get_or_create(
        participant1=user1,
        participant2=user2
    )
    
    # Mark messages as read
    thread.messages.filter(sender=other_user, is_read=False).update(is_read=True)
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.thread = thread
            message.sender = request.user
            message.save()
            
            # Update thread timestamp
            thread.save()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': {
                        'content': message.content,
                        'timestamp': message.timestamp.strftime('%b. %d, %Y, %I:%M %p'),
                        'sender': request.user.username
                    }
                })
            
            return redirect('thread', username=username)
    else:
        form = MessageForm()
    
    messages_list = thread.messages.all().select_related('sender')
    
    context = {
        'thread': thread,
        'other_user': other_user,
        'messages': messages_list,
        'form': form,
    }
    
    return render(request, 'messaging/thread.html', context)

@login_required
def send_message(request, username):
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        other_user = get_object_or_404(User, username=username)
        
        # Check if users follow each other
        follows_each_other = Follow.objects.filter(
            follower=request.user, 
            following=other_user
        ).exists() and Follow.objects.filter(
            follower=other_user, 
            following=request.user
        ).exists()
        
        if not follows_each_other:
            return JsonResponse({'success': False, 'error': 'You can only message users you follow and who follow you back.'})
        
        # Get or create thread
        thread, created = Thread.objects.get_or_create(
            participant1=request.user if request.user.id < other_user.id else other_user,
            participant2=other_user if request.user.id < other_user.id else request.user
        )
        
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.thread = thread
            message.sender = request.user
            message.save()
            
            # Update thread timestamp
            thread.save()
            
            return JsonResponse({
                'success': True,
                'message': {
                    'content': message.content,
                    'timestamp': message.timestamp.strftime('%b. %d, %Y, %I:%M %p'),
                    'sender': request.user.username
                }
            })
        
        return JsonResponse({'success': False, 'error': 'Invalid message content.'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request.'})

@login_required
def get_unread_count(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        threads = Thread.objects.filter(
            Q(participant1=request.user) | Q(participant2=request.user)
        )
        
        unread_count = 0
        for thread in threads:
            unread_count += thread.get_unread_count(request.user)
        
        return JsonResponse({'unread_count': unread_count})
    
    return JsonResponse({'unread_count': 0})