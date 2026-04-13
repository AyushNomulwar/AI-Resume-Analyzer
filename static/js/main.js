document.addEventListener('DOMContentLoaded', () => {
    // Dropzone logic
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('resume-upload');
    const fileText = document.getElementById('file-name-display');
    const uploadForm = document.getElementById('upload-form');
    const loader = document.getElementById('loader');

    if (dropzone && fileInput) {
        dropzone.addEventListener('click', () => {
            fileInput.click();
        });

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
            
            if (e.dataTransfer.files.length) {
                fileInput.files = e.dataTransfer.files;
                updateFileName();
            }
        });

        fileInput.addEventListener('change', updateFileName);

        function updateFileName() {
            if (fileInput.files.length > 0) {
                fileText.textContent = `Selected: ${fileInput.files[0].name}`;
                dropzone.style.borderColor = 'var(--primary-color)';
                dropzone.style.backgroundColor = '#f0f7ff';
            }
        }
    }

    if (uploadForm) {
        uploadForm.addEventListener('submit', (e) => {
            if (fileInput.files.length > 0) {
                uploadForm.style.display = 'none';
                loader.style.display = 'block';
            }
        });
    }
});
