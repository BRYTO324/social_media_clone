// Main JavaScript for interactions and animations
document.addEventListener('DOMContentLoaded', function() {
    // Mobile menu toggle
    const navToggle = document.querySelector('.nav-toggle');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (navToggle && mobileMenu) {
        navToggle.addEventListener('click', function() {
            mobileMenu.style.display = mobileMenu.style.display === 'flex' ? 'none' : 'flex';
        });
    }
    
    // Close alerts
    const alertCloseButtons = document.querySelectorAll('.alert-close');
    alertCloseButtons.forEach(button => {
        button.addEventListener('click', function() {
            this.parentElement.style.animation = 'fadeOut 0.5s ease';
            setTimeout(() => {
                this.parentElement.remove();
            }, 500);
        });
    });
    
    // Post menu toggle
    const postMenuButtons = document.querySelectorAll('.post-menu-btn');
    postMenuButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.stopPropagation();
            const menu = this.nextElementSibling;
            const isShowing = menu.classList.contains('show');
            
            // Close all other menus
            document.querySelectorAll('.post-menu.show').forEach(otherMenu => {
                if (otherMenu !== menu) {
                    otherMenu.classList.remove('show');
                }
            });
            
            // Toggle this menu
            if (isShowing) {
                menu.classList.remove('show');
            } else {
                menu.classList.add('show');
            }
        });
    });
    
    // Close menus when clicking outside
    document.addEventListener('click', function() {
        document.querySelectorAll('.post-menu.show').forEach(menu => {
            menu.classList.remove('show');
        });
    });
    
    // Like functionality
    const likeForms = document.querySelectorAll('.like-form');
    likeForms.forEach(form => {
        const likeBtn = form.querySelector('.like-btn');
        const postId = form.getAttribute('data-post-id');
        
        likeBtn.addEventListener('click', function() {
            const isLiked = this.classList.contains('liked');
            
            fetch('/like-post/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: `post_id=${postId}`
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    console.error(data.error);
                    showNotification('Error liking post', 'error');
                } else {
                    const likeCount = likeBtn.querySelector('.like-count');
                    likeCount.textContent = data.total_likes;
                    
                    if (data.liked) {
                        likeBtn.classList.add('liked');
                    } else {
                        likeBtn.classList.remove('liked');
                    }
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showNotification('Error liking post', 'error');
            });
        });
    });
    
    // Image preview for post creation
    const imageInputs = document.querySelectorAll('input[type="file"]');
    imageInputs.forEach(input => {
        input.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    // Create preview image
                    const preview = document.createElement('img');
                    preview.src = e.target.result;
                    preview.style.maxWidth = '100%';
                    preview.style.marginTop = '1rem';
                    preview.style.borderRadius = '10px';
                    
                    // Insert after the file input
                    input.parentNode.parentNode.appendChild(preview);
                };
                reader.readAsDataURL(file);
            }
        });
    });
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Notification function
    function showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type}`;
        notification.innerHTML = `
            ${message}
            <button class="alert-close">&times;</button>
        `;
        notification.style.animation = 'slideInRight 0.5s ease';
        
        // Add to messages container
        const messagesContainer = document.querySelector('.messages-container') || document.body;
        messagesContainer.appendChild(notification);
        
        // Add close functionality
        const closeBtn = notification.querySelector('.alert-close');
        closeBtn.addEventListener('click', function() {
            notification.style.animation = 'fadeOut 0.5s ease';
            setTimeout(() => {
                notification.remove();
            }, 500);
        });
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.style.animation = 'fadeOut 0.5s ease';
                setTimeout(() => {
                    notification.remove();
                }, 500);
            }
        }, 5000);
    }
    
    // Add fadeOut animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes fadeOut {
            from { opacity: 1; transform: translateX(0); }
            to { opacity: 0; transform: translateX(100%); }
        }
    `;
    document.head.appendChild(style);
});