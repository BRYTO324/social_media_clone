from django.urls import path
from . import views

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('thread/<str:username>/', views.thread_view, name='thread'),
    path('send/<str:username>/', views.send_message, name='send-message'),
    path('unread-count/', views.get_unread_count, name='unread-count'),
]