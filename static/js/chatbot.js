/**
 * AI Chatbot JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    const chatForm = document.getElementById('chatForm');
    const userMessageInput = document.getElementById('userMessage');
    const chatMessages = document.getElementById('chatMessages');
    const sendBtn = document.getElementById('sendBtn');
    const charCount = document.getElementById('charCount');
    const suggestionBtns = document.querySelectorAll('.suggestion-btn');

    // Character counter
    userMessageInput.addEventListener('input', function() {
        charCount.textContent = this.value.length;
    });

    // Quick suggestions
    suggestionBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const message = this.getAttribute('data-message');
            userMessageInput.value = message;
            chatForm.dispatchEvent(new Event('submit'));
        });
    });

    // Form submission
    chatForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const message = userMessageInput.value.trim();
        if (!message) return;

        // Disable input
        userMessageInput.disabled = true;
        sendBtn.disabled = true;

        // Add user message
        addMessage(message, 'user');
        userMessageInput.value = '';
        charCount.textContent = '0';

        // Show typing indicator
        const typingId = showTypingIndicator();

        try {
            // Send to API
            const response = await fetch('/chatbot/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            // Remove typing indicator
            removeTypingIndicator(typingId);

            if (data.success) {
                // Add bot response
                addMessage(data.response, 'bot');
            } else {
                // Show error
                if (data.rate_limited) {
                    addMessage('⚠️ Rate limit exceeded. Please wait a minute before asking again.', 'bot', true);
                } else {
                    addMessage(`❌ ${data.error || 'An error occurred'}`, 'bot', true);
                }
            }
        } catch (error) {
            removeTypingIndicator(typingId);
            addMessage('❌ Network error. Please check your connection.', 'bot', true);
            console.error('Chatbot error:', error);
        } finally {
            // Re-enable input
            userMessageInput.disabled = false;
            sendBtn.disabled = false;
            userMessageInput.focus();
        }
    });

    function addMessage(text, sender, isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        if (isError) messageDiv.classList.add('error-message');

        if (sender === 'bot') {
            messageDiv.innerHTML = `
                <div class="message-avatar">
                    <i class="bi bi-robot"></i>
                </div>
                <div class="message-content">
                    <p>${escapeHtml(text)}</p>
                    <small class="message-time">${getCurrentTime()}</small>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <p>${escapeHtml(text)}</p>
                    <small class="message-time">${getCurrentTime()}</small>
                </div>
                <div class="message-avatar">
                    <i class="bi bi-person-circle"></i>
                </div>
            `;
        }

        chatMessages.appendChild(messageDiv);
        scrollToBottom();
    }

    function showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message typing-indicator';
        typingDiv.id = 'typing-' + Date.now();
        typingDiv.innerHTML = `
            <div class="message-avatar">
                <i class="bi bi-robot"></i>
            </div>
            <div class="message-content">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        scrollToBottom();
        return typingDiv.id;
    }

    function removeTypingIndicator(id) {
        const typingDiv = document.getElementById(id);
        if (typingDiv) {
            typingDiv.remove();
        }
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML.replace(/\n/g, '<br>');
    }

    // Auto-focus input
    userMessageInput.focus();
});
