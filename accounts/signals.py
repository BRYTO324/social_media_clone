from django.db.models.signals import post_save, post_delete
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profile, Follow

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    instance.profile.save()

# Auto-follow yourself to see your own posts
@receiver(post_save, sender=User)
def auto_follow_self(sender, instance, created, **kwargs):
    if created:
        Follow.objects.create(follower=instance, following=instance)