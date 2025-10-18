from django.db import models

# Create your models here.
class Genre(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Название жанра',
        help_text='Введите название жанра фильма'
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='Слаг',
        help_text='Уникальный идентификатор для URL'
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name='Описание',
        help_text='Краткое описание жанра'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']


class Director(models.Model):
    name = models.CharField(
        max_length=255,
        verbose_name='Имя режиссера',
        help_text='Введите полное имя режиссера'
    )
    photo = models.ImageField(
        upload_to='directors/',
        blank=True,
        null=True,
        verbose_name='Фотография',
        help_text='Загрузите фотографию режиссера'
    )
    bio = models.TextField(
        blank=True,
        null=True,
        verbose_name='Биография',
        help_text='Краткая биография режиссера'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Режиссер'
        verbose_name_plural = 'Режиссеры'
        ordering = ['name']


class Actor(models.Model):
    name = models.CharField(
        max_length=255,
        verbose_name='Имя актера',
        help_text='Введите полное имя актера'
    )
    photo = models.ImageField(
        upload_to='actors/',
        blank=True,
        null=True,
        verbose_name='Фотография',
        help_text='Загрузите фотографию актера'
    )
    bio = models.TextField(
        blank=True,
        null=True,
        verbose_name='Биография',
        help_text='Краткая биография актера'
    )
    

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Актер'
        verbose_name_plural = 'Актеры'
        ordering = ['name']


class Movie(models.Model):
    RATING_CHOICES = [
        (1, '1 - Ужасно'),
        (2, '2 - Плохо'),
        (3, '3 - Нормально'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    ]
    
    title = models.CharField(
        max_length=255,
        verbose_name='Название фильма',
        help_text='Введите название фильма'
    )
    original_title = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Оригинальное название',
        help_text='Введите оригинальное название фильма (если отличается)'
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        verbose_name='Слаг',
        help_text='Уникальный идентификатор для URL'
    )
    description = models.TextField(
        verbose_name='Описание',
        help_text='Подробное описание фильма'
    )
    poster = models.ImageField(
        upload_to='movies/posters/',
        verbose_name='Постер',
        help_text='Загрузите постер фильма'
    )
    release_date = models.DateField(
        verbose_name='Дата выхода',
        help_text='Дата выхода фильма'
    )
    duration = models.PositiveIntegerField(
        verbose_name='Продолжительность (мин)',
        help_text='Продолжительность фильма в минутах'
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0,
        verbose_name='Рейтинг',
        help_text='Средний рейтинг фильма'
    )
    genres = models.ManyToManyField(
        Genre,
        related_name='movies',
        verbose_name='Жанры',
        help_text='Выберите жанры фильма'
    )
    director = models.ForeignKey(
        Director,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movies',
        verbose_name='Режиссер',
        help_text='Выберите режиссера фильма'
    )
    actors = models.ManyToManyField(
        Actor,
        related_name='movies',
        verbose_name='Актеры',
        help_text='Выберите актеров, снявшихся в фильме'
    )
    trailer_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='Ссылка на трейлер',
        help_text='Введите ссылку на трейлер фильма (YouTube и т.д.)'
    )
    trailer_video = models.FileField(
        upload_to='movies/trailers/',
        blank=True,
        null=True,
        verbose_name='Видео трейлера',
        help_text='Загрузите видеофайл трейлера фильма (MP4, WebM)'
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name='Рекомендуемый',
        help_text='Отметьте, если фильм должен отображаться в рекомендуемых'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата добавления'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Фильм'
        verbose_name_plural = 'Фильмы'
        ordering = ['-release_date']


class Review(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Фильм',
        help_text='Фильм, к которому относится отзыв'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Пользователь',
        help_text='Пользователь, оставивший отзыв'
    )
    rating = models.PositiveSmallIntegerField(
        choices=Movie.RATING_CHOICES,
        verbose_name='Оценка',
        help_text='Оценка фильма от 1 до 5'
    )
    comment = models.TextField(
        verbose_name='Комментарий',
        help_text='Текст отзыва о фильме'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    def __str__(self):
        return f'Отзыв от {self.user.username} на фильм {self.movie.title}'

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']
        unique_together = ['movie', 'user']


class Watchlist(models.Model):
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='watchlist',
        verbose_name='Пользователь',
        help_text='Пользователь, добавивший фильм в список просмотра'
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='in_watchlists',
        verbose_name='Фильм',
        help_text='Фильм, добавленный в список просмотра'
    )
    added_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата добавления'
    )
    watched = models.BooleanField(
        default=False,
        verbose_name='Просмотрено',
        help_text='Отметьте, если фильм уже просмотрен'
    )

    def __str__(self):
        return f'{self.movie.title} в списке {self.user.username}'

    class Meta:
        verbose_name = 'Список просмотра'
        verbose_name_plural = 'Списки просмотра'
        ordering = ['-added_at']
        unique_together = ['user', 'movie']
