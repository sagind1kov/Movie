from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import User

class UserRegistrationForm(forms.ModelForm):
    """Форма для регистрации нового пользователя"""
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control bg-dark text-white'})
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={'class': 'form-control bg-dark text-white'})
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'gender', 'birth_date', 'image']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control bg-dark text-white'}),
            'email': forms.EmailInput(attrs={'class': 'form-control bg-dark text-white'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control bg-dark text-white'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control bg-dark text-white'}),
            'phone': forms.TextInput(attrs={'class': 'form-control bg-dark text-white', 'placeholder': '+7XXXXXXXXXX'}),
            'gender': forms.RadioSelect(),
            'birth_date': forms.DateInput(attrs={'class': 'form-control bg-dark text-white', 'type': 'date'}),
            'image': forms.FileInput(attrs={'class': 'form-control bg-dark text-white'}),
        }
    
    def clean_password2(self):
        # Проверяем, что два пароля совпадают
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise ValidationError('Пароли не совпадают')
        
        return password2
    
    def clean_email(self):
        # Проверяем, что email не используется
        email = self.cleaned_data.get('email')
        
        if User.objects.filter(email=email).exists():
            raise ValidationError('Пользователь с таким email уже существует')
        
        return email
    
    def clean_phone(self):
        # Проверяем, что телефон не используется и имеет правильный формат
        phone = self.cleaned_data.get('phone')
        
        if User.objects.filter(phone=phone).exists():
            raise ValidationError('Пользователь с таким номером телефона уже существует')
        
        # Проверяем формат телефона
        if not phone.startswith('+'):
            raise ValidationError('Номер телефона должен начинаться с "+"')
        
        # Удаляем все нецифровые символы, кроме "+"
        digits = ''.join(char for char in phone if char.isdigit() or char == '+')
        
        if len(digits) < 11 or len(digits) > 15:
            raise ValidationError('Номер телефона должен содержать от 11 до 15 символов')
        
        return phone


class UserLoginForm(forms.Form):
    """Форма для входа пользователя в систему"""
    username = forms.CharField(
        label='Имя пользователя или Email',
        widget=forms.TextInput(attrs={'class': 'form-control bg-dark text-white'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control bg-dark text-white'})
    )
    remember = forms.BooleanField(
        label='Запомнить меня',
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class UserEditForm(forms.ModelForm):
    """Форма для редактирования профиля пользователя"""
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'gender', 'birth_date', 'image']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control bg-dark text-white', 'readonly': 'readonly'}),
            'email': forms.EmailInput(attrs={'class': 'form-control bg-dark text-white'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control bg-dark text-white'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control bg-dark text-white'}),
            'phone': forms.TextInput(attrs={'class': 'form-control bg-dark text-white', 'placeholder': '+7XXXXXXXXXX'}),
            'gender': forms.RadioSelect(),
            'birth_date': forms.DateInput(attrs={'class': 'form-control bg-dark text-white', 'type': 'date'}),
            'image': forms.FileInput(attrs={'class': 'form-control bg-dark text-white'}),
        }
    
    def clean_email(self):
        # Проверяем, что email не используется другим пользователем
        email = self.cleaned_data.get('email')
        username = self.cleaned_data.get('username')
        
        if User.objects.filter(email=email).exclude(username=username).exists():
            raise ValidationError('Пользователь с таким email уже существует')
        
        return email
    
    def clean_phone(self):
        # Проверяем, что телефон не используется другим пользователем и имеет правильный формат
        phone = self.cleaned_data.get('phone')
        username = self.cleaned_data.get('username')
        
        if User.objects.filter(phone=phone).exclude(username=username).exists():
            raise ValidationError('Пользователь с таким номером телефона уже существует')
        
        # Проверяем формат телефона
        if not phone.startswith('+'):
            raise ValidationError('Номер телефона должен начинаться с "+"')
        
        # Удаляем все нецифровые символы, кроме "+"
        digits = ''.join(char for char in phone if char.isdigit() or char == '+')
        
        if len(digits) < 11 or len(digits) > 15:
            raise ValidationError('Номер телефона должен содержать от 11 до 15 символов')
        
        return phone 