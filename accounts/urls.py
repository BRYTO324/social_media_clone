from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='accounts/logout.html'), name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('user/<str:username>/', views.user_profile, name='user-profile'),
    path('user/<str:username>/follow/', views.follow_user, name='follow-user'),
    path('user/<str:username>/unfollow/', views.unfollow_user, name='unfollow-user'),
    path('user/<str:username>/<str:list_type>/', views.follow_list, name='follow-list'),
]