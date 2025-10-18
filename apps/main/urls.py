from django.urls import path
from . import views

urlpatterns = [
    # Главные страницы
    path('', views.home, name='home'),
    path('movies/', views.movies, name='movies'),
    
    # Страницы фильмов
    path('movies/<slug:slug>/', views.movie_detail, name='movie_detail'),
    
    # Страницы жанров
    path('genres/', views.genres, name='genres'),
    path('genres/<slug:slug>/', views.genre_detail, name='genre_detail'),
    
    # Страницы актеров
    path('actors/', views.actors, name='actors'),
    path('actors/<int:actor_id>/', views.actor_detail, name='actor_detail'),
    
    # Страницы режиссеров
    path('directors/', views.directors, name='directors'),
    path('directors/<int:director_id>/', views.director_detail, name='director_detail'),
    
    # Поиск
    path('search/', views.search, name='search'),
    
    # API для отзывов
    path('api/movies/<int:movie_id>/reviews/', views.add_review, name='add_review'),
]
