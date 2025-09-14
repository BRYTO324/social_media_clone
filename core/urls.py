from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('post/<int:pk>/', views.post_detail, name='post-detail'),
    path('like-post/', views.like_post, name='like-post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete-post'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/unread/', views.get_unread_notifications, name='unread-notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark-notification-read'),
]