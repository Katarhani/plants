document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    
    if (uploadForm) {
        uploadForm.addEventListener('submit', function(e) {
            e.preventDefault();  // предотвращаем перезагрузку страницы
            
            const formData = new FormData(this);
            
            //запрос на сервер
            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                // обрабатываем ответ от сервера
                if (data.error) {
                    // показываем ошибку
                    resultContent.innerHTML = `<div class="alert alert-error">${data.error}</div>`;
                } else {
                    // или успешный результат
                    resultContent.innerHTML = `
                        <div class="alert alert-success">${data.message}</div>
                        <p><strong>Заболевание:</strong> ${data.disease}</p>
                        <p><strong>Точность:</strong> ${data.confidence}</p>
                    `;
                }
                resultDiv.style.display = 'block';  //блок с результатом
            })
        });
    }
});