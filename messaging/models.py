from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Thread(models.Model):
    participant1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='thread_participant1')
    participant2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='thread_participant2')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['participant1', 'participant2']
        ordering = ['-updated']

    def __str__(self):
        return f'Thread between {self.participant1.username} and {self.participant2.username}'

    def get_other_participant(self, user):
        """Get the other participant in the thread"""
        if user == self.participant1:
            return self.participant2
        return self.participant1

    def get_unread_count(self, user):
        """Get count of unread messages for a user"""
        return self.messages.filter(is_read=False).exclude(sender=user).count()

class Message(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f'Message from {self.sender.username} in {self.thread}'

    def mark_as_read(self):
        """Mark message as read"""
        self.is_read = True
        self.save()