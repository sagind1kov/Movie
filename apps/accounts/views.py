from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Count
import json

from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from .models import User
from apps.main.models import Watchlist

from .forms import UserRegistrationForm, UserLoginForm, UserEditForm
from apps.main.models import Movie, Review

def register(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('main:home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Создаем пользователя, но пока не сохраняем
            user = form.save(commit=False)
            # Устанавливаем пароль
            user.set_password(form.cleaned_data['password1'])
            # Теперь можно сохранить
            user.save()
            
            # Авторизуем пользователя и перенаправляем на главную страницу
            login(request, user)
            messages.success(request, f'Аккаунт успешно создан!')
            
            # Получаем URL для перенаправления, если он был в запросе
            next_url = request.GET.get('next', 'main:home')
            return redirect(next_url)
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def user_login(request):
    """Вход пользователя в систему"""
    if request.user.is_authenticated:
        return redirect('main:home')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Пытаемся аутентифицировать пользователя
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # Проверяем, активен ли пользователь
                if user.is_active:
                    # Авторизуем пользователя и перенаправляем на нужную страницу
                    login(request, user)
                    
                    # Запоминаем пользователя, если нужно
                    if form.cleaned_data.get('remember'):
                        request.session.set_expiry(1209600)  # 2 недели
                    else:
                        request.session.set_expiry(0)
                    
                    # Получаем URL для перенаправления, если он был в запросе
                    next_url = request.POST.get('next', 'main:home')
                    return redirect(next_url)
                else:
                    messages.error(request, 'Ваш аккаунт заблокирован.')
            else:
                messages.error(request, 'Неверное имя пользователя или пароль.')
    else:
        form = UserLoginForm()
    
    # Получаем URL для перенаправления
    next_url = request.GET.get('next', '')
    
    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})

@login_required
def user_logout(request):
    """Выход пользователя из системы"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из аккаунта.')
    return redirect('main:home')

@login_required
def profile(request):
    """Страница профиля пользователя"""
    # Получаем список фильмов, добавленных пользователем
    user_watchlist = Watchlist.objects.filter(user=request.user)
    
    # Получаем просмотренные фильмы
    watched_movies = user_watchlist.filter(watched=True)
    
    # Получаем отзывы пользователя
    user_reviews = Review.objects.filter(user=request.user)
    
    # Получаем последние добавленные фильмы
    recent_watchlist = user_watchlist.order_by('-added_at')[:8]
    
    context = {
        'user': request.user,
        'user_watchlist': user_watchlist,
        'watched_movies': watched_movies,
        'user_reviews': user_reviews,
        'recent_watchlist': recent_watchlist,
    }
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    """Редактирование профиля пользователя"""
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ваш профиль успешно обновлен!')
            return redirect('accounts:profile')
    else:
        form = UserEditForm(instance=request.user)
    
    return render(request, 'accounts/edit_profile.html', {'form': form})

@login_required
def change_password(request):
    """Изменение пароля пользователя"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Обновляем сессию, чтобы пользователь не выходил из системы
            update_session_auth_hash(request, user)
            messages.success(request, 'Ваш пароль успешно изменен!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
def watchlist(request):
    """Страница со списком фильмов для просмотра"""
    # Получаем список фильмов, добавленных пользователем
    user_watchlist = Watchlist.objects.filter(user=request.user).order_by('-added_at')
    
    # Получаем просмотренные и непросмотренные фильмы
    watched_items = user_watchlist.filter(watched=True)
    unwatched_items = user_watchlist.filter(watched=False)
    
    context = {
        'watchlist': user_watchlist,
        'watched_items': watched_items,
        'unwatched_items': unwatched_items,
    }
    
    return render(request, 'accounts/watchlist.html', context)

# API функции для работы с AJAX-запросами
@login_required
@require_POST
def toggle_watchlist(request):
    """API для добавления/удаления фильма из списка просмотра"""
    try:
        data = json.loads(request.body)
        movie_id = data.get('movie_id')
        
        if not movie_id:
            return JsonResponse({'status': 'error', 'message': 'Не указан ID фильма'})
        
        movie = get_object_or_404(Movie, id=movie_id)
        
        # Проверяем, есть ли уже фильм в списке пользователя
        watchlist_item = Watchlist.objects.filter(user=request.user, movie=movie).first()
        
        if watchlist_item:
            # Удаляем фильм из списка
            watchlist_item.delete()
            return JsonResponse({'status': 'removed'})
        else:
            # Добавляем фильм в список
            Watchlist.objects.create(user=request.user, movie=movie)
            return JsonResponse({'status': 'added'})
            
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

@login_required
@require_POST
def toggle_watched(request, watchlist_id):
    """API для отметки фильма как просмотренного/непросмотренного"""
    try:
        watchlist_item = get_object_or_404(Watchlist, id=watchlist_id, user=request.user)
        
        # Меняем статус просмотра
        watchlist_item.watched = not watchlist_item.watched
        watchlist_item.save()
        
        return JsonResponse({
            'status': 'success',
            'watched': watchlist_item.watched
        })
            
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

def password_reset(request):
    """Страница запроса сброса пароля"""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            
            # Создаем токен для сброса пароля
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Формируем ссылку для сброса пароля
            reset_link = f"{request.scheme}://{request.get_host()}/accounts/password-reset-confirm/{uid}/{token}/"
            
            # Отправляем письмо с инструкциями
            mail_subject = 'Сброс пароля на сайте КиноМания'
            message = render_to_string('accounts/password_reset_email.html', {
                'user': user,
                'reset_link': reset_link,
            })
            
            send_mail(
                mail_subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
            return render(request, 'accounts/password_reset_done.html')
            
        except User.DoesNotExist:
            messages.error(request, 'Пользователь с таким email не найден.')
    
    return render(request, 'accounts/password_reset.html')

def password_reset_confirm(request, uidb64, token):
    """Страница подтверждения сброса пароля"""
    try:
        # Декодируем UID и получаем пользователя
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    # Проверяем, валиден ли токен
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            # Проверяем введенные пароли
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')
            
            if not password1 or not password2:
                messages.error(request, 'Пожалуйста, заполните все поля.')
            elif password1 != password2:
                messages.error(request, 'Пароли не совпадают.')
            elif len(password1) < 8:
                messages.error(request, 'Пароль должен содержать не менее 8 символов.')
            else:
                # Устанавливаем новый пароль
                user.set_password(password1)
                user.save()
                messages.success(request, 'Пароль успешно изменен. Теперь вы можете войти в систему.')
                return redirect('accounts:login')
        
        return render(request, 'accounts/password_reset_confirm.html', {'validlink': True})
    else:
        return render(request, 'accounts/password_reset_confirm.html', {'validlink': False})
