from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import Q, Avg, Count
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
import json

from .models import Movie, Genre, Actor, Director, Review
from apps.main.models import Watchlist

def home(request):
    """Главная страница сайта с популярными фильмами"""
    # Получаем рекомендуемые, недавно добавленные и популярные фильмы
    featured_movie = Movie.objects.filter(is_featured=True).first()
    recent_movies = Movie.objects.order_by('-created_at')[:12]
    popular_movies = Movie.objects.annotate(
        avg_rating=Avg('reviews__rating'),
        reviews_count=Count('reviews')
    ).order_by('-avg_rating', '-reviews_count')[:12]
    
    # Получаем популярные жанры
    genres = Genre.objects.annotate(
        movies_count=Count('movies')
    ).order_by('-movies_count')[:8]
    
    # Если пользователь авторизован, получаем его список просмотра
    user_watchlist = []
    if request.user.is_authenticated:
        user_watchlist = [item.movie for item in Watchlist.objects.filter(user=request.user)]
    
    context = {
        'featured_movie': featured_movie,
        'recent_movies': recent_movies,
        'popular_movies': popular_movies,
        'genres': genres,
        'user_watchlist': user_watchlist,
    }
    
    return render(request, 'main/home.html', context)

def movies(request):
    """Страница со списком всех фильмов"""
    # Получаем все фильмы и сортируем по рейтингу и дате добавления
    all_movies = Movie.objects.all().order_by('-rating', '-release_date')
    
    # Если пользователь авторизован, получаем его список просмотра
    user_watchlist = []
    if request.user.is_authenticated:
        user_watchlist = [item.movie for item in Watchlist.objects.filter(user=request.user)]
    
    context = {
        'movies': all_movies,
        'user_watchlist': user_watchlist,
    }
    
    return render(request, 'main/movies.html', context)

def movie_detail(request, slug):
    """Страница с детальной информацией о фильме"""
    # Получаем фильм по слагу
    movie = get_object_or_404(Movie, slug=slug)
    
    # Находим похожие фильмы (фильмы с общими жанрами)
    similar_movies = Movie.objects.filter(
        genres__in=movie.genres.all()
    ).exclude(id=movie.id).distinct().order_by('-rating')[:6]
    
    # Получаем список выбора рейтинга для формы отзыва
    rating_choices = Movie.RATING_CHOICES
    
    # Если пользователь авторизован, проверяем, добавлен ли фильм в его список просмотра
    user_watchlist = []
    if request.user.is_authenticated:
        user_watchlist = [item.movie for item in Watchlist.objects.filter(user=request.user)]
    
    context = {
        'movie': movie,
        'similar_movies': similar_movies,
        'rating_choices': rating_choices,
        'user_watchlist': user_watchlist,
    }
    
    return render(request, 'main/movie_detail.html', context)

def genres(request):
    """Страница со списком всех жанров"""
    # Получаем все жанры с количеством фильмов в каждом
    all_genres = Genre.objects.annotate(
        movies_count=Count('movies')
    ).order_by('-movies_count')
    
    context = {
        'genres': all_genres,
    }
    
    return render(request, 'main/genres.html', context)

def genre_detail(request, slug):
    """Страница с фильмами определенного жанра"""
    # Получаем жанр по слагу
    genre = get_object_or_404(Genre, slug=slug)
    
    # Получаем фильмы этого жанра
    movies_in_genre = genre.movies.all().order_by('-rating', '-release_date')
    
    # Если пользователь авторизован, получаем его список просмотра
    user_watchlist = []
    if request.user.is_authenticated:
        user_watchlist = [item.movie for item in Watchlist.objects.filter(user=request.user)]
    
    context = {
        'genre': genre,
        'movies': movies_in_genre,
        'user_watchlist': user_watchlist,
    }
    
    return render(request, 'main/genre_detail.html', context)

def actors(request):
    """Страница со списком всех актеров"""
    # Получаем всех актеров, сортируем по количеству фильмов
    all_actors = Actor.objects.annotate(
        movies_count=Count('movies')
    ).order_by('-movies_count')
    
    context = {
        'actors': all_actors,
    }
    
    return render(request, 'main/actors.html', context)

def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    return render(request, 'main/actor_detail.html', {'actor': actor})

def directors(request):
    directors_list = Director.objects.annotate(
        movies_count=Count('movies')
    ).order_by('-movies_count')
    
    paginator = Paginator(directors_list, 12)  # 12 режиссеров на страницу
    page = request.GET.get('page')
    directors = paginator.get_page(page)
    
    return render(request, 'main/directors.html', {'directors': directors})

def director_detail(request, director_id):
    """Страница с информацией о режиссере и его фильмах"""
    # Получаем режиссера по ID
    director = get_object_or_404(Director, id=director_id)
    
    # Получаем фильмы этого режиссера
    director_movies = director.movies.all().order_by('-rating', '-release_date')
    
    context = {
        'director': director,
        'movies': director_movies,
    }
    
    return render(request, 'main/director_detail.html', context)

def search(request):
    query = request.GET.get('q', '')
    if query:
        movies = Movie.objects.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query)
        )
        actors = Actor.objects.filter(name__icontains=query)
        directors = Director.objects.filter(name__icontains=query)
    else:
        movies = []
        actors = []
        directors = []
    
    return render(request, 'main/search_results.html', {
        'query': query,
        'movies': movies,
        'actors': actors,
        'directors': directors,
    })

# API для работы с отзывами
@login_required
@require_POST
def add_review(request, movie_id):
    """API для добавления отзыва к фильму"""
    movie = get_object_or_404(Movie, id=movie_id)
    
    try:
        # Получаем данные из запроса
        data = json.loads(request.body)
        rating = int(data.get('rating'))
        comment = data.get('comment')
        
        # Проверяем данные
        if not rating or not comment:
            return JsonResponse({'status': 'error', 'message': 'Заполните все поля'})
        
        # Проверяем, оставлял ли пользователь уже отзыв
        existing_review = Review.objects.filter(movie=movie, user=request.user).first()
        
        if existing_review:
            # Обновляем существующий отзыв
            existing_review.rating = rating
            existing_review.comment = comment
            existing_review.save()
            review = existing_review
        else:
            # Создаем новый отзыв
            review = Review.objects.create(
                movie=movie,
                user=request.user,
                rating=rating,
                comment=comment
            )
        
        # Обновляем средний рейтинг фильма
        avg_rating = Review.objects.filter(movie=movie).aggregate(Avg('rating'))['rating__avg']
        movie.rating = avg_rating
        movie.save()
        
        # Формируем данные для ответа
        review_data = {
            'id': review.id,
            'username': review.user.username,
            'user_image': review.user.image.url if review.user.image else None,
            'rating': review.rating,
            'comment': review.comment,
            'created_at': review.created_at.strftime('%d.%m.%Y %H:%M')
        }
        
        return JsonResponse({'status': 'success', 'review': review_data})
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})
