// Валидация дат
document.addEventListener('DOMContentLoaded', function() {
    const startDateInput = document.getElementById('start_date');
    const endDateInput = document.getElementById('end_date');
    
    if (startDateInput && endDateInput) {
        // Устанавливаем минимальную дату как сегодня
        const today = new Date().toISOString().split('T')[0];
        startDateInput.min = today;
        endDateInput.min = today;
        
        // При изменении даты начала обновляем минимальную дату окончания
        startDateInput.addEventListener('change', function() {
            endDateInput.min = this.value;
            
            // Если дата окончания раньше даты начала, корректируем
            if (endDateInput.value && endDateInput.value < this.value) {
                endDateInput.value = this.value;
            }
        });
    }
    
    // Предварительный просмотр изображения
    const imageInput = document.getElementById('image');
    if (imageInput) {
        imageInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Проверка размера файла (16MB)
                if (file.size > 16 * 1024 * 1024) {
                    alert('Размер файла не должен превышать 16MB');
                    this.value = '';
                    return;
                }
                
                // Проверка типа файла
                const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'];
                if (!allowedTypes.includes(file.type)) {
                    alert('Разрешены только изображения JPG, PNG, GIF');
                    this.value = '';
                    return;
                }
            }
        });
    }
    
    // Автоматическое скрытие flash-сообщений
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s';
            setTimeout(function() {
                alert.remove();
            }, 500);
        }, 5000);
    });
});

// Подтверждение удаления
function confirmDelete(message) {
    return confirm(message || 'Вы уверены, что хотите удалить эту запись?');
}