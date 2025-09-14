from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    image = models.ImageField(upload_to='post_pics', blank=True, null=True)
    date_posted = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f'{self.author.username} Post - {self.date_posted.strftime("%Y-%m-%d %H:%M")}'
    
    def total_likes(self):
        return self.like_set.count()
    
    class Meta:
        ordering = ['-date_posted']

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='like_set')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.username} likes Post {self.post.id}"

class Comment(models.Model):
    post = models.ForeignKey(Post, related_name='comments', on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    date_posted = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f'Comment by {self.author.username} on {self.post}'
    
    class Meta:
        ordering = ['date_posted']

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('follow', 'Follow'),
        ('message', 'Message'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    notification_type = models.CharField(max_length=10, choices=NOTIFICATION_TYPES)
    post = models.ForeignKey('Post', on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey('Comment', on_delete=models.CASCADE, null=True, blank=True)
    thread = models.ForeignKey('messaging.Thread', on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created']
    
    def __str__(self):
        return f'{self.sender.username} -> {self.recipient.username}: {self.notification_type}'
    
    def get_message(self):
        if self.notification_type == 'like':
            return f'{self.sender.username} liked your post'
        elif self.notification_type == 'comment':
            return f'{self.sender.username} commented on your post'
        elif self.notification_type == 'follow':
            return f'{self.sender.username} started following you'
        elif self.notification_type == 'message':
            return f'{self.sender.username} sent you a message'
        return 'New notification'
    
    def get_url(self):
        if self.notification_type in ['like', 'comment'] and self.post:
            return f'/post/{self.post.id}/'
        elif self.notification_type == 'follow':
            return f'/accounts/user/{self.sender.username}/'
        elif self.notification_type == 'message' and self.thread:
            return f'/messages/thread/{self.sender.username}/'
        return '#'