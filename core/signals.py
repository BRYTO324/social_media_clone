from django.dispatch import receiver
from .models import Notification, Like, Comment
from accounts.models import Follow
from messaging.models import Message
from django.db.models.signals import post_save, post_delete

@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    if created and instance.post.author != instance.author:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.author,
            notification_type='comment',
            post=instance.post,
            comment=instance
        )

@receiver(post_save, sender=Follow)
def create_follow_notification(sender, instance, created, **kwargs):
    if created and instance.following != instance.follower:
        Notification.objects.create(
            recipient=instance.following,
            sender=instance.follower,
            notification_type='follow'
        )

@receiver(post_save, sender=Message)
def create_message_notification(sender, instance, created, **kwargs):
    if created:
        # Get the other participant in the thread
        other_user = instance.thread.get_other_participant(instance.sender)
        Notification.objects.create(
            recipient=other_user,
            sender=instance.sender,
            notification_type='message',
            thread=instance.thread
        )


@receiver(post_save, sender=Like)
def create_like_notification(sender, instance, created, **kwargs):
    if created and instance.post.author != instance.user:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type='like',
            post=instance.post
        )

@receiver(post_delete, sender=Like)
def delete_like_notification(sender, instance, **kwargs):
    # Delete notification when unlike happens
    Notification.objects.filter(
        recipient=instance.post.author,
        sender=instance.user,
        notification_type='like',
        post=instance.post
    ).delete()

