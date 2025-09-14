// Long Love Frontend Application
class LongLoveApp {
    constructor() {
        this.apiBaseUrl = window.location.origin;
        this.wsUrl = `ws://${window.location.host}/ws`;
        this.ws = null;
        this.currentUser = null;
        this.authToken = null;
        this.isConnected = false;
        this.typingTimeout = null;
        
        this.init();
    }
    
    init() {
        this.loadAuthToken();
        this.setupEventListeners();
        this.checkAuthStatus();
    }
    
    // Authentication methods
    loadAuthToken() {
        this.authToken = localStorage.getItem('authToken');
    }
    
    saveAuthToken(token) {
        this.authToken = token;
        localStorage.setItem('authToken', token);
    }
    
    clearAuthToken() {
        this.authToken = null;
        localStorage.removeItem('authToken');
    }
    
    async checkAuthStatus() {
        if (!this.authToken) {
            this.showAuthSection();
            return;
        }
        
        try {
            const response = await this.apiCall('/auth/verify-token', 'GET');
            if (response.valid) {
                this.currentUser = {
                    id: response.user_id,
                    email: response.email
                };
                this.showDashboard();
                await this.loadUserProfile();
            } else {
                this.clearAuthToken();
                this.showAuthSection();
            }
        } catch (error) {
            this.clearAuthToken();
            this.showAuthSection();
        }
    }
    
    async loadUserProfile() {
        try {
            const user = await this.apiCall('/auth/me', 'GET');
            this.currentUser = user;
            this.updateUserInfo();
            await this.loadRelationshipStatus();
        } catch (error) {
            console.error('Failed to load user profile:', error);
        }
    }
    
    // API communication
    async apiCall(endpoint, method = 'GET', data = null) {
        const url = `${this.apiBaseUrl}${endpoint}`;
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        if (this.authToken) {
            options.headers['Authorization'] = `Bearer ${this.authToken}`;
        }
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(url, options);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || `HTTP ${response.status}`);
        }
        
        return await response.json();
    }
    
    // Authentication UI
    showAuthSection() {
        document.getElementById('authSection').style.display = 'block';
        document.getElementById('dashboardSection').style.display = 'none';
        document.getElementById('userInfo').style.display = 'none';
    }
    
    showDashboard() {
        document.getElementById('authSection').style.display = 'none';
        document.getElementById('dashboardSection').style.display = 'block';
        document.getElementById('userInfo').style.display = 'flex';
    }
    
    updateUserInfo() {
        if (this.currentUser) {
            document.getElementById('userName').textContent = this.currentUser.name;
        }
    }
    
    // Event listeners
    setupEventListeners() {
        // Auth tab switching
        document.getElementById('loginTab').addEventListener('click', () => this.switchAuthTab('login'));
        document.getElementById('registerTab').addEventListener('click', () => this.switchAuthTab('register'));
        
        // Auth forms
        document.getElementById('loginForm').addEventListener('submit', (e) => this.handleLogin(e));
        document.getElementById('registerForm').addEventListener('submit', (e) => this.handleRegister(e));
        
        // Logout
        document.getElementById('logoutBtn').addEventListener('click', () => this.handleLogout());
        
        // Invite form
        document.getElementById('inviteForm').addEventListener('submit', (e) => this.handleInvite(e));
        
        // Chat form
        document.getElementById('chatForm').addEventListener('submit', (e) => this.handleSendMessage(e));
        
        // AI buttons
        document.getElementById('statusUpdateBtn').addEventListener('click', () => this.generateStatusUpdate());
        document.getElementById('aiMessageBtn').addEventListener('click', () => this.generateAIMessage());
        
        // Message input typing
        document.getElementById('messageInput').addEventListener('input', () => this.handleTyping());
        
        // Notification close
        document.getElementById('closeNotification').addEventListener('click', () => this.hideNotification());
    }
    
    switchAuthTab(tab) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById(`${tab}Tab`).classList.add('active');
        
        // Update forms
        document.querySelectorAll('.auth-form').forEach(form => form.classList.remove('active'));
        document.getElementById(`${tab}Form`).classList.add('active');
        
        // Clear errors
        document.getElementById(`${tab}Error`).textContent = '';
    }
    
    async handleLogin(e) {
        e.preventDefault();
        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;
        
        try {
            this.showLoading(true);
            const response = await this.apiCall('/auth/login', 'POST', { email, password });
            
            this.saveAuthToken(response.access_token);
            this.currentUser = response.user;
            this.showDashboard();
            this.updateUserInfo();
            
            // Load relationship status, but don't let errors prevent dashboard from showing
            try {
                await this.loadRelationshipStatus();
            } catch (relError) {
                console.error('Relationship status error:', relError);
                // Show invite section as fallback
                this.showInviteSection();
            }
            
            this.showNotification('Login successful!', 'success');
        } catch (error) {
            document.getElementById('loginError').textContent = error.message;
        } finally {
            this.showLoading(false);
        }
    }
    
    async handleRegister(e) {
        e.preventDefault();
        const name = document.getElementById('registerName').value;
        const email = document.getElementById('registerEmail').value;
        const password = document.getElementById('registerPassword').value;
        const timezone = document.getElementById('registerTimezone').value;
        
        try {
            this.showLoading(true);
            const response = await this.apiCall('/auth/register', 'POST', {
                name, email, password, timezone
            });
            
            this.saveAuthToken(response.access_token);
            this.currentUser = response.user;
            this.showDashboard();
            this.updateUserInfo();
            
            // Load relationship status, but don't let errors prevent dashboard from showing
            try {
                await this.loadRelationshipStatus();
            } catch (relError) {
                console.error('Relationship status error:', relError);
                // Show invite section as fallback
                this.showInviteSection();
            }
            
            this.showNotification('Registration successful!', 'success');
        } catch (error) {
            document.getElementById('registerError').textContent = error.message;
        } finally {
            this.showLoading(false);
        }
    }
    
    handleLogout() {
        this.clearAuthToken();
        this.currentUser = null;
        this.disconnectWebSocket();
        this.showAuthSection();
        this.showNotification('Logged out successfully', 'success');
    }
    
    // Relationship management
    async loadRelationshipStatus() {
        try {
            const status = await this.apiCall('/relationships/status', 'GET');
            this.updateRelationshipUI(status);
            
            if (status.has_relationship && status.status === 'active') {
                await this.loadPendingInvites();
                this.showChatSection();
                this.connectWebSocket();
            } else {
                this.showInviteSection();
                await this.loadPendingInvites();
            }
        } catch (error) {
            console.error('Failed to load relationship status:', error);
            // Show invite section as fallback for new users
            this.showInviteSection();
            this.updateRelationshipUI({
                has_relationship: false,
                status: 'single',
                partner: null
            });
        }
    }
    
    updateRelationshipUI(status) {
        const statusContent = document.getElementById('statusContent');
        
        if (!status.has_relationship) {
            statusContent.innerHTML = '<p class="single">You are single. Connect with your partner!</p>';
            statusContent.className = 'status-content single';
        } else {
            const partnerName = status.partner ? status.partner.name : 'Unknown';
            statusContent.innerHTML = `
                <p class="active">In a relationship with ${partnerName}</p>
                <p>Status: ${status.status}</p>
                <p>Started: ${new Date(status.started_at).toLocaleDateString()}</p>
            `;
            statusContent.className = 'status-content active';
        }
    }
    
    async handleInvite(e) {
        e.preventDefault();
        const partnerEmail = document.getElementById('partnerEmail').value;
        
        try {
            this.showLoading(true);
            await this.apiCall('/relationships/invite', 'POST', { partner_email: partnerEmail });
            
            this.showNotification('Invitation sent successfully!', 'success');
            document.getElementById('inviteForm').reset();
        } catch (error) {
            document.getElementById('inviteError').textContent = error.message;
        } finally {
            this.showLoading(false);
        }
    }
    
    async loadPendingInvites() {
        try {
            const invites = await this.apiCall('/relationships/invites', 'GET');
            this.updateInvitesUI(invites);
        } catch (error) {
            console.error('Failed to load invites:', error);
        }
    }
    
    updateInvitesUI(invites) {
        const invitesSection = document.getElementById('invitesSection');
        const invitesList = document.getElementById('invitesList');
        
        if (invites.length === 0) {
            invitesSection.style.display = 'none';
            return;
        }
        
        invitesSection.style.display = 'block';
        invitesList.innerHTML = invites.map(invite => `
            <div class="invite-item">
                <div class="invite-info">
                    <div class="invite-from">From: ${invite.from_user_id}</div>
                    <div class="invite-email">${invite.to_user_email}</div>
                    <div class="invite-date">Sent: ${new Date(invite.created_at).toLocaleDateString()}</div>
                </div>
                <button class="accept-btn" onclick="app.acceptInvite('${invite.invite_id}')">
                    Accept
                </button>
            </div>
        `).join('');
    }
    
    async acceptInvite(inviteId) {
        try {
            this.showLoading(true);
            await this.apiCall(`/relationships/accept/${inviteId}`, 'POST');
            
            this.showNotification('Relationship invitation accepted!', 'success');
            await this.loadRelationshipStatus();
        } catch (error) {
            this.showNotification(error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }
    
    // UI section management
    showInviteSection() {
        document.getElementById('inviteSection').style.display = 'block';
        document.getElementById('chatSection').style.display = 'none';
    }
    
    showChatSection() {
        document.getElementById('inviteSection').style.display = 'none';
        document.getElementById('chatSection').style.display = 'block';
        this.loadChatMessages();
    }
    
    // WebSocket connection
    connectWebSocket() {
        if (!this.currentUser || this.ws) return;
        
        const wsUrl = `${this.wsUrl}/${this.currentUser.id}?token=${this.authToken}`;
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            this.isConnected = true;
            this.updateConnectionStatus('Connected', true);
            this.showNotification('Connected to chat', 'success');
        };
        
        this.ws.onmessage = (event) => {
            const message = JSON.parse(event.data);
            this.handleWebSocketMessage(message);
        };
        
        this.ws.onclose = () => {
            this.isConnected = false;
            this.updateConnectionStatus('Disconnected', false);
            this.ws = null;
            
            // Attempt to reconnect after 3 seconds
            setTimeout(() => {
                if (this.currentUser) {
                    this.connectWebSocket();
                }
            }, 3000);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            this.updateConnectionStatus('Connection Error', false);
        };
    }
    
    disconnectWebSocket() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
        this.isConnected = false;
    }
    
    updateConnectionStatus(text, isOnline) {
        const statusText = document.querySelector('.status-text');
        const statusIndicator = document.querySelector('.status-indicator');
        
        statusText.textContent = text;
        statusIndicator.className = `status-indicator ${isOnline ? 'online' : 'offline'}`;
    }
    
    handleWebSocketMessage(message) {
        switch (message.type) {
            case 'new_message':
                this.addMessageToChat(message.data, false);
                break;
            case 'ai_message':
                this.addMessageToChat(message.data, true);
                break;
            case 'message_sent':
                this.addMessageToChat(message.data, false);
                break;
            case 'typing':
                this.showTypingIndicator(message.data);
                break;
            case 'partner_online':
                this.showNotification(`${message.data.user_name} is online`, 'success');
                break;
            case 'partner_offline':
                this.showNotification(`${message.data.user_name} is offline`, 'warning');
                break;
            case 'relationship_invite':
                this.showNotification(`New relationship invitation from ${message.data.from_user_name}`, 'success');
                this.loadPendingInvites();
                break;
            case 'relationship_accepted':
                this.showNotification('Relationship invitation accepted!', 'success');
                this.loadRelationshipStatus();
                break;
            default:
                console.log('Unknown message type:', message.type);
        }
    }
    
    // Chat functionality
    async loadChatMessages() {
        try {
            const messages = await this.apiCall('/messages/conversation', 'GET');
            this.displayMessages(messages);
        } catch (error) {
            console.error('Failed to load messages:', error);
        }
    }
    
    displayMessages(messages) {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';
        
        messages.forEach(message => {
            this.addMessageToChat(message, message.ai_generated);
        });
    }
    
    addMessageToChat(messageData, isAI = false) {
        const chatMessages = document.getElementById('chatMessages');
        const isSent = messageData.sender_id === this.currentUser.id;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${isSent ? 'sent' : 'received'} ${isAI ? 'ai' : ''}`;
        
        const time = new Date(messageData.created_at).toLocaleTimeString();
        
        messageDiv.innerHTML = `
            <div class="message-bubble">
                ${messageData.content}
            </div>
            <div class="message-meta">
                ${time}
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    async handleSendMessage(e) {
        e.preventDefault();
        const messageInput = document.getElementById('messageInput');
        const content = messageInput.value.trim();
        
        if (!content) return;
        
        try {
            const partnerId = await this.getPartnerId();
            if (!partnerId) {
                this.showNotification('You need to connect with your partner first! Send them an invitation.', 'error');
                return;
            }
            
            await this.apiCall('/messages', 'POST', {
                content,
                receiver_id: partnerId,
                message_type: 'text'
            });
            
            messageInput.value = '';
        } catch (error) {
            console.error('Send message error:', error);
            const errorMessage = error?.message || error?.detail || error?.toString() || 'Unknown error occurred';
            this.showNotification(`Failed to send message: ${errorMessage}`, 'error');
        }
    }
    
    async getPartnerId() {
        try {
            const partner = await this.apiCall('/relationships/partner', 'GET');
            return partner.id;
        } catch (error) {
            console.error('Get partner ID error:', error);
            console.error('Error details:', error?.message || error?.detail || error?.toString());
            return null;
        }
    }
    
    handleTyping() {
        if (!this.isConnected) return;
        
        // Send typing indicator
        this.ws.send(JSON.stringify({
            type: 'typing',
            data: { is_typing: true }
        }));
        
        // Clear previous timeout
        if (this.typingTimeout) {
            clearTimeout(this.typingTimeout);
        }
        
        // Set timeout to stop typing indicator
        this.typingTimeout = setTimeout(() => {
            if (this.isConnected) {
                this.ws.send(JSON.stringify({
                    type: 'typing',
                    data: { is_typing: false }
                }));
            }
        }, 1000);
    }
    
    showTypingIndicator(data) {
        const typingIndicator = document.getElementById('typingIndicator');
        const typingText = document.getElementById('typingText');
        
        if (data.is_typing) {
            typingText.textContent = `${data.user_name} is typing...`;
            typingIndicator.style.display = 'block';
        } else {
            typingIndicator.style.display = 'none';
        }
    }
    
    // AI message generation
    async generateStatusUpdate() {
        try {
            this.showLoading(true);
            const partnerId = await this.getPartnerId();
            if (!partnerId) {
                this.showNotification('You need to connect with your partner first! Send them an invitation.', 'error');
                return;
            }
            
            const message = await this.apiCall('/messages/ai/status-update', 'POST');
            this.showNotification('Status update generated!', 'success');
        } catch (error) {
            console.error('Status update error:', error);
            const errorMessage = error?.message || error?.detail || error?.toString() || 'Unknown error occurred';
            this.showNotification(`Failed to generate status update: ${errorMessage}`, 'error');
        } finally {
            this.showLoading(false);
        }
    }
    
    async generateAIMessage() {
        const context = prompt('Enter context for the AI message:');
        const tone = prompt('Enter tone (romantic, casual, funny, etc.):');
        
        if (!context || !tone) return;
        
        try {
            this.showLoading(true);
            const partnerId = await this.getPartnerId();
            if (!partnerId) {
                this.showNotification('You need to connect with your partner first! Send them an invitation.', 'error');
                return;
            }
            
            await this.apiCall('/messages/ai/generate', 'POST', {
                context,
                tone,
                receiver_id: partnerId
            });
            
            this.showNotification('AI message generated!', 'success');
        } catch (error) {
            console.error('AI message error:', error);
            const errorMessage = error?.message || error?.detail || error?.toString() || 'Unknown error occurred';
            this.showNotification(`Failed to generate AI message: ${errorMessage}`, 'error');
        } finally {
            this.showLoading(false);
        }
    }
    
    // UI utilities
    showLoading(show) {
        document.getElementById('loadingOverlay').style.display = show ? 'flex' : 'none';
    }
    
    showNotification(message, type = 'success') {
        const notification = document.getElementById('notification');
        const notificationText = document.getElementById('notificationText');
        
        notificationText.textContent = message;
        notification.className = `notification ${type}`;
        notification.style.display = 'flex';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            this.hideNotification();
        }, 5000);
    }
    
    hideNotification() {
        document.getElementById('notification').style.display = 'none';
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new LongLoveApp();
});
