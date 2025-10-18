from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    GENDER_CHOICES = [
        ('male', 'Мужской'),
        ('female', 'Женский'),
    ]
    # username, first_name, last_name, email, password, 
    # is_active, is_staff, is_superuser, last_login, date_joined
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        verbose_name='Пол',
        help_text='Выберите ваш пол из списка'
    )
    phone = models.CharField(
        max_length=15,
        unique=True,
        verbose_name='Номер телефона',
        help_text='Введите номер телефона в формате +7XXXXXXXXXX'
    )
    image = models.ImageField(
        upload_to='users/',
        null=True,
        blank=True,
        verbose_name='Фотография профиля',
        help_text='Загрузите фотографию для вашего профиля (необязательно)'
    )
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата рождения',
        help_text='Введите вашу дату рождения в формате ГГГГ-ММ-ДД (необязательно)'
    )
    
    def __str__(self):
        return self.username
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-date_joined']
