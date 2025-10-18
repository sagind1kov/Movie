document.addEventListener('DOMContentLoaded', function() {
    // Обработка звездного рейтинга
    const ratingInputs = document.querySelectorAll('.star-rating input');
    const ratingText = document.getElementById('ratingText');
    
    if (ratingInputs.length > 0 && ratingText) {
        const ratingTexts = ['Ужасно', 'Плохо', 'Нормально', 'Хорошо', 'Отлично'];
        
        ratingInputs.forEach((input, index) => {
            input.addEventListener('change', function() {
                ratingText.textContent = ratingTexts[index];
            });
        });
    }
    
    // Фильтрация отзывов
    const filterButtons = document.querySelectorAll('.reviews-filters button');
    const reviewCards = document.querySelectorAll('.review-card');
    
    if (filterButtons.length > 0 && reviewCards.length > 0) {
        filterButtons.forEach(button => {
            button.addEventListener('click', function() {
                // Убираем активный класс со всех кнопок
                filterButtons.forEach(btn => btn.classList.remove('active'));
                // Добавляем активный класс нажатой кнопке
                this.classList.add('active');
                
                const filter = this.dataset.filter;
                
                reviewCards.forEach(card => {
                    const rating = parseInt(card.dataset.rating);
                    
                    if (filter === 'all') {
                        card.style.display = 'block';
                    } else if (filter === 'positive' && rating >= 4) {
                        card.style.display = 'block';
                    } else if (filter === 'negative' && rating <= 2) {
                        card.style.display = 'block';
                    } else {
                        card.style.display = 'none';
                    }
                });
            });
        });
    }
    
    // Кнопка "Написать первый отзыв"
    const writeFirstReviewBtn = document.getElementById('writeFirstReview');
    const reviewForm = document.querySelector('.review-form-container');
    
    if (writeFirstReviewBtn && reviewForm) {
        writeFirstReviewBtn.addEventListener('click', function() {
            reviewForm.scrollIntoView({ behavior: 'smooth', block: 'center' });
            // Добавляем подсветку формы
            reviewForm.classList.add('highlight-form');
            setTimeout(() => {
                reviewForm.classList.remove('highlight-form');
            }, 2000);
        });
    }
    
    // Кнопки реакции на отзыв
    const reactionButtons = document.querySelectorAll('.reaction-btn');
    
    if (reactionButtons.length > 0) {
        reactionButtons.forEach(button => {
            button.addEventListener('click', function() {
                this.classList.toggle('active');
                if (this.classList.contains('active')) {
                    this.innerHTML = '<i class="fas fa-thumbs-up me-1"></i> Полезный (1)';
                } else {
                    this.innerHTML = '<i class="far fa-thumbs-up me-1"></i> Полезный';
                }
            });
        });
    }
}); 