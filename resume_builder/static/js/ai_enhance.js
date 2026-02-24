class AIEnhancer {
    constructor() {
        this.init();
    }
    
    init() {
        // Add enhance buttons to all textareas
        this.addEnhanceButtons();
        
        // Listen for new forms added dynamically
        document.addEventListener('DOMNodeInserted', (e) => {
            if (e.target.classList && e.target.classList.contains('form-group')) {
                this.addButtonToTextarea(e.target.querySelector('textarea'));
            }
        });
    }
    
    addEnhanceButtons() {
        // Find all textareas in forms
        document.querySelectorAll('textarea').forEach(textarea => {
            this.addButtonToTextarea(textarea);
        });
    }
    
    addButtonToTextarea(textarea) {
        if (!textarea || textarea.dataset.enhanceAdded) return;
        
        // Mark as processed
        textarea.dataset.enhanceAdded = 'true';
        
        // Create button container
        const container = document.createElement('div');
        container.className = 'text-end mb-2';
        
        // Create enhance button
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'btn btn-sm btn-outline-primary enhance-btn';
        button.innerHTML = '<i class="fas fa-magic me-1"></i> Enhance with AI';
        button.onclick = () => this.enhanceText(textarea);
        
        container.appendChild(button);
        
        // Insert button after textarea
        textarea.parentNode.insertBefore(container, textarea.nextSibling);
    }
    
    async enhanceText(textarea) {
        const originalText = textarea.value.trim();
        if (!originalText) {
            alert('Please enter some text to enhance');
            return;
        }
        
        // Get context from parent form
        const context = this.getContextFromForm(textarea);
        
        // Show loading state
        const button = textarea.parentNode.querySelector('.enhance-btn');
        const originalHtml = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Enhancing...';
        button.disabled = true;
        
        try {
            // Call API
            const response = await fetch('/api/enhance/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCookie('csrftoken')
                },
                body: JSON.stringify({
                    text: originalText,
                    context: context
                })
            });
            
            const data = await response.json();
            
            if (data.enhanced) {
                // Replace textarea content
                textarea.value = data.enhanced;
                
                // Show success message
                this.showNotification('✨ Text enhanced successfully!', 'success');
                
                // If AI not available, show notice
                if (data.ai_available === false) {
                    this.showNotification('Using mock enhancement (AI not configured)', 'warning');
                }
            } else {
                throw new Error(data.error || 'Enhancement failed');
            }
            
        } catch (error) {
            console.error('Enhancement error:', error);
            this.showNotification('❌ Enhancement failed: ' + error.message, 'danger');
        } finally {
            // Restore button
            button.innerHTML = originalHtml;
            button.disabled = false;
        }
    }
    
    getContextFromForm(textarea) {
        // Determine context based on form or field name
        const form = textarea.closest('form');
        if (!form) return 'experience';
        
        const name = textarea.name || '';
        const id = textarea.id || '';
        
        if (name.includes('summary') || id.includes('summary')) {
            return 'summary';
        } else if (name.includes('education') || id.includes('education')) {
            return 'education';
        } else if (name.includes('project') || id.includes('project')) {
            return 'project';
        } else {
            return 'experience';
        }
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 end-0 m-3`;
        notification.style.zIndex = '9999';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(notification);
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    getCookie(name) {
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
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.aiEnhancer = new AIEnhancer();
});
