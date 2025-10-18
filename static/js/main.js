// Современный JavaScript для КиноМания с эффектами в стиле premier.one

document.addEventListener('DOMContentLoaded', function() {
    // Исправление для выпадающих меню, чтобы они всегда были на переднем плане
    const fixDropdownMenus = () => {
        const dropdownMenus = document.querySelectorAll('.dropdown-menu');
        
        // Принудительно задаем высокий z-index всем выпадающим меню
        dropdownMenus.forEach(menu => {
            menu.style.zIndex = '9999';
        });
        
        // Обработчик для правильного отображения при открытии
        document.querySelectorAll('.dropdown').forEach(dropdown => {
            dropdown.addEventListener('show.bs.dropdown', function() {
                const menu = this.querySelector('.dropdown-menu');
                // Перемещаем меню в конец body для избежания проблем с z-index
                document.body.appendChild(menu);
                // Позиционируем относительно toggle-элемента
                const toggle = this.querySelector('[data-bs-toggle="dropdown"]');
                const rect = toggle.getBoundingClientRect();
                
                // Задаем позицию в зависимости от того, правое это меню или левое
                if (menu.classList.contains('dropdown-menu-end')) {
                    menu.style.position = 'fixed';
                    menu.style.top = (rect.bottom) + 'px';
                    menu.style.right = (window.innerWidth - rect.right) + 'px';
                    menu.style.left = 'auto';
                } else {
                    menu.style.position = 'fixed';
                    menu.style.top = (rect.bottom) + 'px';
                    menu.style.left = rect.left + 'px';
                }
            });
            
            // Возвращаем меню обратно при закрытии
            dropdown.addEventListener('hide.bs.dropdown', function() {
                const menu = document.querySelector('.dropdown-menu[data-bs-popper]');
                if (menu && menu.parentElement === document.body) {
                    this.appendChild(menu);
                }
            });
        });
    };
    
    // Вызываем функцию для исправления выпадающих меню
    fixDropdownMenus();
    
    // Обработка события прокрутки для изменения стиля навигационной панели
    const navbar = document.querySelector('.navbar');
    
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
        
        // Запускаем событие прокрутки сразу для корректного отображения
        window.dispatchEvent(new Event('scroll'));
    }
    
    // Инициализация тултипов Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Инициализация горизонтальных слайдеров с фильмами
    initMovieSliders();
    
    // Плавное появление элементов при прокрутке
    const fadeElements = document.querySelectorAll('.fade-in, .fade-in-up, .fade-in-down');
    
    if (fadeElements.length > 0) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, {
            root: null,
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        });
        
        fadeElements.forEach(element => {
            element.style.opacity = '0';
            element.style.transform = element.classList.contains('fade-in-up') ? 'translateY(30px)' : 
                                      element.classList.contains('fade-in-down') ? 'translateY(-30px)' : 'translateY(0)';
            element.style.transition = 'opacity 1s ease-out, transform 1s ease-out';
            observer.observe(element);
        });
    }
    
    // Обработка кнопок для просмотра трейлера
    const trailerButtons = document.querySelectorAll('.trailer-btn');
    const trailerModal = document.getElementById('trailerModal');
    
    if (trailerButtons.length > 0 && trailerModal) {
        const trailerFrame = document.getElementById('trailerFrame');
        const modal = new bootstrap.Modal(trailerModal);
        
        trailerButtons.forEach(button => {
            button.addEventListener('click', function() {
                const trailerUrl = this.dataset.trailer;
                const trailerVideo = this.dataset.video;
                
                if (trailerVideo) {
                    // Отображение локального видеофайла
                    trailerFrame.innerHTML = `<video controls width="100%" height="100%">
                        <source src="${trailerVideo}" type="video/mp4">
                        Ваш браузер не поддерживает воспроизведение видео.
                    </video>`;
                    modal.show();
                } else if (trailerUrl && trailerUrl.includes('youtube.com')) {
                    // Преобразование обычной ссылки на YouTube в ссылку для встраивания
                    const videoId = getYoutubeId(trailerUrl);
                    if (videoId) {
                        trailerFrame.innerHTML = `<iframe width="640" height="360" src="https://www.youtube.com/embed/${videoId}" frameborder="0" allow="autoplay; fullscreen" allowfullscreen></iframe>`;
                        modal.show();
                    }
                } else if (trailerUrl) {
                    trailerFrame.innerHTML = `<iframe width="640" height="360" src="${trailerUrl}" frameborder="0" allow="autoplay; fullscreen" allowfullscreen></iframe>`;
                    modal.show();
                }
            });
        });
        
        // Функция для получения идентификатора видео Rutube
        function getRutubeId(url) {
            const match = url.match(/rutube\.ru\/video\/([a-zA-Z0-9]+)/);
            return match ? match[1] : null;
        }
        
        // Очистка содержимого при закрытии модального окна
        trailerModal.addEventListener('hidden.bs.modal', function() {
            trailerFrame.innerHTML = '';
        });
    }
    
    // Функция для инициализации горизонтальных слайдеров
    function initMovieSliders() {
        const sliders = [
            {
                id: 'recent',
                track: document.getElementById('recent-movies-track'),
                prevBtn: document.querySelector('.slider-prev[data-slider="recent"]'),
                nextBtn: document.querySelector('.slider-next[data-slider="recent"]')
            },
            {
                id: 'popular',
                track: document.getElementById('popular-movies-track'),
                prevBtn: document.querySelector('.slider-prev[data-slider="popular"]'),
                nextBtn: document.querySelector('.slider-next[data-slider="popular"]')
            }
        ];
        
        sliders.forEach(slider => {
            if (slider.track && slider.prevBtn && slider.nextBtn) {
                const container = slider.track.parentElement;
                const cards = slider.track.querySelectorAll('.movie-card-wrapper');
                
                if (cards.length === 0) return;
                
                let currentPosition = 0;
                let cardWidth = 200;
                let gap = 10;
                let cardsToShow = 0;
                let maxPosition = 0;
                
                // Функция для пересчета размеров и позиций при изменении размера окна
                const calculateDimensions = () => {
                    const containerWidth = container.clientWidth;
                    
                    if (window.innerWidth > 1200) {
                        cardWidth = 200;
                    } else if (window.innerWidth > 992) {
                        cardWidth = 190;
                    } else if (window.innerWidth > 768) {
                        cardWidth = 170;
                    } else if (window.innerWidth > 576) {
                        cardWidth = 150;
                    } else if (window.innerWidth > 400) {
                        cardWidth = 140;
                    } else {
                        cardWidth = 130;
                    }
                    
                    // Учитываем padding карточки
                    const totalCardWidth = cardWidth + gap;
                    
                    // Сколько карточек помещается в контейнере
                    cardsToShow = Math.floor(containerWidth / totalCardWidth);
                    
                    // Максимальная позиция скролла (ограничиваем, чтобы не было пустого пространства справа)
                    maxPosition = Math.max(0, cards.length * totalCardWidth - containerWidth);
                    
                    // Корректируем текущую позицию, если она вышла за пределы
                    if (currentPosition > maxPosition) {
                        currentPosition = maxPosition;
                        updateSliderPosition();
                    }
                    
                    // Обновляем состояние кнопок
                    updateButtonStates();
                };
                
                // Обновление позиции слайдера
                const updateSliderPosition = () => {
                    slider.track.style.transform = `translateX(-${currentPosition}px)`;
                    updateButtonStates();
                    
                    // Анимация карточек при прокрутке
                    const cardWrappers = slider.track.querySelectorAll('.movie-card-wrapper');
                    cardWrappers.forEach((wrapper, index) => {
                        const offset = index * (cardWidth + gap);
                        const isVisible = offset >= currentPosition - cardWidth && offset < currentPosition + container.clientWidth;
                        
                        if (isVisible) {
                            wrapper.style.opacity = '1';
                            wrapper.style.transform = 'scale(1)';
                        } else {
                            wrapper.style.opacity = '0.5';
                            wrapper.style.transform = 'scale(0.95)';
                        }
                    });
                };
                
                // Обновление состояния кнопок (активны/неактивны)
                const updateButtonStates = () => {
                    slider.prevBtn.disabled = currentPosition <= 0;
                    slider.nextBtn.disabled = currentPosition >= maxPosition;
                    
                    if (slider.prevBtn.disabled) {
                        slider.prevBtn.classList.add('disabled');
                    } else {
                        slider.prevBtn.classList.remove('disabled');
                    }
                    
                    if (slider.nextBtn.disabled) {
                        slider.nextBtn.classList.add('disabled');
                    } else {
                        slider.nextBtn.classList.remove('disabled');
                    }
                };
                
                // Прокрутка влево
                slider.prevBtn.addEventListener('click', () => {
                    const totalCardWidth = cardWidth + gap;
                    // Прокручиваем на количество видимых карточек, но не меньше 1
                    const scrollAmount = Math.max(totalCardWidth, cardsToShow * totalCardWidth);
                    currentPosition = Math.max(0, currentPosition - scrollAmount);
                    updateSliderPosition();
                });
                
                // Прокрутка вправо
                slider.nextBtn.addEventListener('click', () => {
                    const totalCardWidth = cardWidth + gap;
                    // Прокручиваем на количество видимых карточек, но не меньше 1
                    const scrollAmount = Math.max(totalCardWidth, cardsToShow * totalCardWidth);
                    currentPosition = Math.min(maxPosition, currentPosition + scrollAmount);
                    updateSliderPosition();
                });
                
                // Добавляем обработчик для свайпа на мобильных устройствах
                let touchStartX = 0;
                let touchEndX = 0;
                
                container.addEventListener('touchstart', (e) => {
                    touchStartX = e.changedTouches[0].screenX;
                }, { passive: true });
                
                container.addEventListener('touchend', (e) => {
                    touchEndX = e.changedTouches[0].screenX;
                    handleSwipe();
                }, { passive: true });
                
                const handleSwipe = () => {
                    const swipeThreshold = 50; // Минимальное расстояние для определения свайпа
                    const swipeDistance = touchStartX - touchEndX;
                    
                    if (Math.abs(swipeDistance) > swipeThreshold) {
                        if (swipeDistance > 0) {
                            // Свайп влево - показать следующие карточки
                            if (!slider.nextBtn.disabled) {
                                slider.nextBtn.click();
                            }
                        } else {
                            // Свайп вправо - показать предыдущие карточки
                            if (!slider.prevBtn.disabled) {
                                slider.prevBtn.click();
                            }
                        }
                    }
                };
                
                // Начальный расчет размеров
                calculateDimensions();
                
                // Пересчет при изменении размера окна
                window.addEventListener('resize', calculateDimensions);
                
                // Инициализируем начальное состояние
                updateSliderPosition();
            }
        });
    }
    
    // Функция для извлечения ID видео на YouTube из URL
    function getYoutubeId(url) {
        const regExp = /^.*((youtu.be\/)|(v\/)|(\/u\/\w\/)|(embed\/)|(watch\?))\??v?=?([^#&?]*).*/;
        const match = url.match(regExp);
        return (match && match[7].length === 11) ? match[7] : false;
    }
    
    // Обработка добавления фильма в список просмотра
    const watchlistButtons = document.querySelectorAll('.add-to-watchlist');
    const alertsContainer = document.getElementById('alerts');
    
    if (watchlistButtons.length > 0) {
        watchlistButtons.forEach(button => {
            button.addEventListener('click', function() {
                const movieId = this.dataset.movieId;
                const isAuthenticated = this.dataset.userAuthenticated === 'true';
                
                if (!isAuthenticated) {
                    window.location.href = `/accounts/login/?next=${window.location.pathname}`;
                    return;
                }
                
                // Анимация нажатия
                button.classList.add('pulse');
                setTimeout(() => {
                    button.classList.remove('pulse');
                }, 800);
                
                // Отправка запроса на сервер
                fetch('/accounts/api/watchlist/toggle/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({
                        movie_id: movieId
                    })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'added') {
                        // Фильм добавлен в список
                        button.innerHTML = '<i class="fas fa-check me-2"></i> В моём списке';
                        showAlert('success', 'Фильм добавлен в ваш список');
                    } else if (data.status === 'removed') {
                        // Фильм удален из списка
                        button.innerHTML = '<i class="fas fa-plus me-2"></i> Добавить в мой список';
                        showAlert('info', 'Фильм удален из вашего списка');
                    } else {
                        // Ошибка
                        showAlert('danger', data.message || 'Произошла ошибка');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showAlert('danger', 'Произошла ошибка при обработке запроса');
                });
            });
        });
    }
    
    // Обработка отправки формы отзыва
    const reviewForm = document.getElementById('reviewForm');
    
    if (reviewForm) {
        reviewForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const movieId = this.dataset.movieId;
            const ratingInputs = document.querySelectorAll('input[name="rating"]');
            const commentInput = document.getElementById('reviewComment');
            
            // Находим выбранный рейтинг
            let rating = null;
            ratingInputs.forEach(input => {
                if (input.checked) {
                    rating = input.value;
                }
            });
            
            const comment = commentInput.value.trim();
            
            if (!rating || !comment) {
                showAlert('warning', 'Пожалуйста, укажите оценку и оставьте комментарий');
                return;
            }
            
            // Отправка запроса на сервер
            fetch(`/api/movies/${movieId}/reviews/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({
                    rating: rating,
                    comment: comment
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    // Успешно добавлен отзыв
                    showAlert('success', 'Ваш отзыв успешно добавлен');
                    
                    // Добавляем новый отзыв в список
                    const reviewsList = document.getElementById('reviewsList');
                    const noReviewsText = reviewsList.querySelector('p.text-muted');
                    
                    if (noReviewsText) {
                        noReviewsText.remove();
                    }
                    
                    const newReview = createReviewElement(data.review);
                    reviewsList.insertBefore(newReview, reviewsList.firstChild);
                    
                    // Сбрасываем форму
                    commentInput.value = '';
                    
                    // Плавная прокрутка к отзыву
                    newReview.scrollIntoView({ behavior: 'smooth', block: 'center' });
                } else {
                    // Ошибка
                    showAlert('danger', data.message || 'Произошла ошибка при добавлении отзыва');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'Произошла ошибка при обработке запроса');
            });
        });
    }
    
    // Создание элемента отзыва для добавления на страницу
    function createReviewElement(review) {
        const reviewCard = document.createElement('div');
        reviewCard.className = 'review-card fade-in';
        
        const reviewUser = document.createElement('div');
        reviewUser.className = 'review-user';
        
        if (review.user_image) {
            const img = document.createElement('img');
            img.src = review.user_image;
            img.alt = review.username;
            reviewUser.appendChild(img);
        } else {
            const userIcon = document.createElement('div');
            userIcon.className = 'bg-secondary rounded-circle d-flex justify-content-center align-items-center';
            userIcon.style.width = '40px';
            userIcon.style.height = '40px';
            userIcon.style.marginRight = '1rem';
            
            const icon = document.createElement('i');
            icon.className = 'fas fa-user';
            userIcon.appendChild(icon);
            reviewUser.appendChild(userIcon);
        }
        
        const userInfo = document.createElement('div');
        
        const username = document.createElement('h5');
        username.className = 'mb-0';
        username.textContent = review.username;
        userInfo.appendChild(username);
        
        const date = document.createElement('small');
        date.className = 'text-muted';
        date.textContent = review.created_at;
        userInfo.appendChild(date);
        
        reviewUser.appendChild(userInfo);
        reviewCard.appendChild(reviewUser);
        
        const reviewRating = document.createElement('div');
        reviewRating.className = 'review-rating';
        
        for (let i = 1; i <= 5; i++) {
            const star = document.createElement('i');
            star.className = i <= review.rating ? 'fas fa-star' : 'far fa-star';
            reviewRating.appendChild(star);
        }
        
        reviewCard.appendChild(reviewRating);
        
        const comment = document.createElement('p');
        comment.textContent = review.comment;
        reviewCard.appendChild(comment);
        
        // Анимация появления
        reviewCard.style.opacity = '0';
        reviewCard.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            reviewCard.style.opacity = '1';
            reviewCard.style.transform = 'translateY(0)';
            reviewCard.style.transition = 'opacity 0.5s ease-out, transform 0.5s ease-out';
        }, 10);
        
        return reviewCard;
    }
    
    // Показать уведомление
    function showAlert(type, message) {
        if (!alertsContainer) return;
        
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        // Добавляем стили для анимации
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-20px)';
        
        alertsContainer.appendChild(alert);
        
        // Анимация появления
        setTimeout(() => {
            alert.style.opacity = '1';
            alert.style.transform = 'translateY(0)';
            alert.style.transition = 'opacity 0.3s ease-out, transform 0.3s ease-out';
        }, 10);
        
        // Автоматическое скрытие через 5 секунд
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-20px)';
            
            setTimeout(() => {
                alert.remove();
            }, 300);
        }, 5000);
    }
    
    // Функция для получения CSRF-токена из cookies
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Анимация параллакса для фона
    const heroSection = document.querySelector('.hero');
    if (heroSection) {
        window.addEventListener('scroll', function() {
            const scrollTop = window.pageYOffset;
            heroSection.style.backgroundPositionY = `${scrollTop * 0.5}px`;
        });
    }
    
    // Анимация для карточек фильмов при наведении
    const movieCards = document.querySelectorAll('.movie-card');
    movieCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            const nearbyCards = getNearbyCards(card);
            nearbyCards.forEach(nearCard => {
                if (nearCard !== card) {
                    nearCard.style.transform = 'scale(0.95)';
                    nearCard.style.opacity = '0.7';
                    nearCard.style.filter = 'blur(1px)';
                }
            });
        });
        
        card.addEventListener('mouseleave', function() {
            const nearbyCards = getNearbyCards(card);
            nearbyCards.forEach(nearCard => {
                if (nearCard !== card) {
                    nearCard.style.transform = '';
                    nearCard.style.opacity = '';
                    nearCard.style.filter = '';
                }
            });
        });
    });
    
    // Получение соседних карточек фильмов
    function getNearbyCards(card) {
        const parent = card.parentElement.parentElement;
        return Array.from(parent.querySelectorAll('.movie-card'));
    }
    
    // Анимация загрузки контента при прокрутке
    const sections = document.querySelectorAll('section');
    if (sections.length > 0) {
        const sectionObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('section-visible');
                    
                    // Анимируем заголовок секции
                    const heading = entry.target.querySelector('h2');
                    if (heading) {
                        heading.classList.add('animate-heading');
                    }
                    
                    // Последовательно анимируем карточки
                    const cards = entry.target.querySelectorAll('.movie-card, .card, .review-card');
                    cards.forEach((card, index) => {
                        setTimeout(() => {
                            card.classList.add('card-visible');
                        }, 100 * index);
                    });
                }
            });
        }, {
            threshold: 0.1
        });
        
        sections.forEach(section => {
            section.classList.add('section-hidden');
            sectionObserver.observe(section);
        });
    }
    
    // Стили для анимаций секций (добавляем динамически)
    const style = document.createElement('style');
    style.textContent = `
        .section-hidden {
            opacity: 0;
            transform: translateY(30px);
            transition: opacity 0.8s ease-out, transform 0.8s ease-out;
        }
        .section-visible {
            opacity: 1;
            transform: translateY(0);
        }
        .card-visible {
            animation: cardAppear 0.6s forwards;
        }
        .animate-heading {
            animation: headingAppear 0.8s forwards;
        }
        @keyframes cardAppear {
            0% { opacity: 0; transform: translateY(20px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        @keyframes headingAppear {
            0% { opacity: 0; transform: translateX(-20px); }
            100% { opacity: 1; transform: translateX(0); }
        }
    `;
    document.head.appendChild(style);

    function onYouTubeIframeAPIReady() {
        const youtubePlayer = document.getElementById('youtubePlayer');
        if (youtubePlayer) {
            const trailerUrl = youtubePlayer.dataset.trailer;
            if (trailerUrl) {
                const videoId = getYoutubeIdFromUrl(trailerUrl);
                if (videoId) {
                    player = new YT.Player('youtubePlayer', {
                        videoId: videoId,
                        playerVars: {
                            'autoplay': 0,
                            'controls': 1,
                            'modestbranding': 1,
                            'rel': 0,
                            'showinfo': 0,
                            'fs': 1, // Разрешаем полноэкранный режим
                            'playsinline': 0 // Разрешаем на мобильных устройствах
                        },
                        events: {
                            'onReady': onPlayerReady
                        }
                    });
                }
            }
        }
    }

    // Функционал для страницы сброса пароля
    const resetForm = document.querySelector('.password-reset-form');
    
    if (resetForm) {
        resetForm.addEventListener('submit', function(event) {
            const emailInput = document.getElementById('id_email');
            
            if (emailInput && !validateEmail(emailInput.value)) {
                event.preventDefault();
                showError(emailInput, 'Пожалуйста, введите корректный email адрес');
            }
        });
    }
    
    // Проверка совпадения паролей при сбросе
    const resetConfirmForm = document.querySelector('.password-reset-confirm-form');
    
    if (resetConfirmForm) {
        const password1 = document.getElementById('id_password1');
        const password2 = document.getElementById('id_password2');
        
        if (password1 && password2) {
            resetConfirmForm.addEventListener('submit', function(event) {
                if (password1.value !== password2.value) {
                    event.preventDefault();
                    showError(password2, 'Пароли не совпадают');
                } else if (password1.value.length < 8) {
                    event.preventDefault();
                    showError(password1, 'Пароль должен содержать не менее 8 символов');
                }
            });
            
            // Валидация в реальном времени
            password2.addEventListener('input', function() {
                if (password1.value !== password2.value) {
                    password2.classList.add('is-invalid');
                } else {
                    password2.classList.remove('is-invalid');
                    password2.classList.add('is-valid');
                }
            });
        }
    }
    
    // Функция для отображения ошибки
    function showError(input, message) {
        input.classList.add('is-invalid');
        
        // Проверяем, существует ли уже сообщение об ошибке
        let errorDiv = input.parentElement.nextElementSibling;
        if (!errorDiv || !errorDiv.classList.contains('invalid-feedback')) {
            errorDiv = document.createElement('div');
            errorDiv.className = 'invalid-feedback d-block mt-2';
            input.parentElement.after(errorDiv);
        }
        
        errorDiv.textContent = message;
        
        // Делаем поле активным, чтобы пользователь мог сразу исправить ошибку
        input.focus();
    }
    
    // Функция для проверки валидности email
    function validateEmail(email) {
        const re = /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
        return re.test(String(email).toLowerCase());
    }
}); 