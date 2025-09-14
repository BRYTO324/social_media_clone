from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .forms import UserUpdateForm, ProfileUpdateForm
from .models import Follow
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm



@login_required
def user_profile(request, username):
    user = get_object_or_404(User, username=username)
    is_following = False

    user_posts = user.post_set.all()
    for post in user_posts:
        post.user_has_liked = post.like_set.filter(user=request.user).exists()
    
    if request.user != user:
        is_following = Follow.objects.filter(
            follower=request.user,
            following=user
        ).exists()
    
    context = {
        'profile_user': user,
        'is_following': is_following,
    }
    return render(request, 'accounts/user_profile.html', context)


@login_required
def unfollow_user(request, username):
    if request.method == 'POST':
        user_to_unfollow = get_object_or_404(User, username=username)
        
        follow_relationship = Follow.objects.filter(
            follower=request.user, 
            following=user_to_unfollow
        )
        
        if follow_relationship.exists():
            follow_relationship.delete()
            messages.success(request, f'You have unfollowed {username}.')
        else:
            messages.info(request, f'You were not following {username}.')
        
        return redirect('user-profile', username=username)
    
    return redirect('home')

@login_required
def follow_list(request, username, list_type):
    user = get_object_or_404(User, username=username)
    
    if list_type == 'followers':
        relationships = user.followers.all()
        title = f"{user.username}'s Followers"
    elif list_type == 'following':
        relationships = user.following.all()
        title = f"{user.username}'s Following"
    else:
        return redirect('user-profile', username=username)
    
    context = {
        'user': user,
        'relationships': relationships,
        'list_type': list_type,
        'title': title,
    }
    
    return render(request, 'accounts/follow_list.html', context)
# ... existing code ...


@login_required
def follow_user(request, username):
    if request.method == 'POST':
        user_to_follow = get_object_or_404(User, username=username)
        
        if request.user == user_to_follow:
            messages.error(request, 'You cannot follow yourself.')
            return redirect('user-profile', username=username)
        
        # Check if already following
        if Follow.objects.filter(follower=request.user, following=user_to_follow).exists():
            messages.info(request, f'You are already following {username}.')
            return redirect('user-profile', username=username)
        
        # Create follow relationship
        Follow.objects.create(follower=request.user, following=user_to_follow)
        messages.success(request, f'You are now following {username}.')
        
        return redirect('user-profile', username=username)
    
    return redirect('home')



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(
            request.POST, 
            request.FILES, 
            instance=request.user.profile
        )
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    
    return render(request, 'accounts/profile.html', context)
