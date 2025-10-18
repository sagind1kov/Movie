from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Genre, Director, Actor, Movie, Review, Watchlist


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_photo')
    search_fields = ('name',)
    
    def get_photo(self, obj):
        if obj.photo:
            return mark_safe(f'<img src="{obj.photo.url}" width="100" height="100" />')
        return 'Нет фото'
    
    get_photo.short_description = 'Фотография'
    get_photo.allow_tags = True


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_photo')
    search_fields = ('name',)
    
    def get_photo(self, obj):
        if obj.photo:
            return mark_safe(f'<img src="{obj.photo.url}" width="100" height="100" />')
        return 'Нет фото'
    
    get_photo.short_description = 'Фотография'
    get_photo.allow_tags = True


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('user', 'rating', 'comment', 'created_at')
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_poster', 'release_date', 'rating', 'director', 'is_featured')
    list_filter = ('genres', 'is_featured', 'release_date')
    search_fields = ('title', 'original_title', 'description')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('genres', 'actors')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ReviewInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'original_title', 'slug', 'description', 'poster')
        }),
        ('Детали', {
            'fields': ('release_date', 'duration', 'rating', 'trailer_url', 'trailer_video')
        }),
        ('Связи', {
            'fields': ('genres', 'director', 'actors')
        }),
        ('Настройки', {
            'fields': ('is_featured', 'created_at', 'updated_at')
        }),
    )
    
    def get_poster(self, obj):
        if obj.poster:
            return mark_safe(f'<img src="{obj.poster.url}" width="100" height="150" />')
        return 'Нет постера'
    
    get_poster.short_description = 'Постер'
    get_poster.allow_tags = True


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('movie', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('movie__title', 'user__username', 'comment')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'added_at', 'watched')
    list_filter = ('watched', 'added_at')
    search_fields = ('user__username', 'movie__title')
    readonly_fields = ('added_at',)
