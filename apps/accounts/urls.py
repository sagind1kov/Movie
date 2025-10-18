from django.urls import path
from . import views

urlpatterns = [
    # Аутентификация
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    
    # Профиль пользователя
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    
    # Список просмотра
    path('watchlist/', views.watchlist, name='watchlist'),
    
    # Сброс пароля
    path('password-reset/', views.password_reset, name='password_reset'),
    path('password-reset-confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    
    # API
    path('api/watchlist/toggle/', views.toggle_watchlist, name='toggle_watchlist'),
    path('api/watchlist/<int:watchlist_id>/toggle-watched/', views.toggle_watched, name='toggle_watched'),
]
