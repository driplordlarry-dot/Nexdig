// Dashboard functionality

const Dashboard = {
    uploadModalInitialized: false,
    init() {
        if (this.initialized) return;
        this.initialized = true;
        this.notifications = [];
        this.loadUserData();
        this.loadStats();
        this.loadRecentDocuments();
        this.loadActiveWorkflows();
        this.loadNotifications();
        this.setupEventListeners();
    },

    getNotificationStorageKey() {
        const storedUser = Auth.getStoredUser() || {};
        const userId = this.currentUserId || storedUser.id || 'anonymous';
        return `dochub_notifications_last_seen_${userId}`;
    },

    getLastSeenNotificationTime() {
        return localStorage.getItem(this.getNotificationStorageKey()) || '';
    },

    setLastSeenNotificationTime(timestamp) {
        if (!timestamp) return;
        localStorage.setItem(this.getNotificationStorageKey(), timestamp);
    },

    getUnreadNotificationsCount() {
        const lastSeen = this.getLastSeenNotificationTime();
        if (!lastSeen) {
            return this.notifications.length;
        }
        return this.notifications.filter((item) => {
            if (!item.created_at) return false;
            return new Date(item.created_at).getTime() > new Date(lastSeen).getTime();
        }).length;
    },

    updateNotificationBadge() {
        const notificationCount = document.getElementById('notificationCount');
        if (!notificationCount) return;
        const unreadCount = this.getUnreadNotificationsCount();
        notificationCount.textContent = String(unreadCount);
        notificationCount.style.display = unreadCount ? 'flex' : 'none';
    },

    markNotificationsAsRead() {
        if (!this.notifications.length) {
            this.updateNotificationBadge();
            return;
        }
        const newest = this.notifications[0];
        if (newest && newest.created_at) {
            this.setLastSeenNotificationTime(newest.created_at);
        }
        this.updateNotificationBadge();
    },
    
    async loadUserData() {
        const user = await Auth.getCurrentUser();
        if (user) {
            this.currentUserId = user.id;
            // Update user info in sidebar
            const userNameElement = document.getElementById('userName');
            const userEmailElement = document.getElementById('userEmail');
            const userInitialsElement = document.getElementById('userInitials');
            const welcomeMessageElement = document.getElementById('welcomeMessage');
            const adminNavLink = document.getElementById('adminNavLink');
            const billingNavLink = document.getElementById('billingNavLink');
            const adminQuickAction = document.getElementById('adminQuickAction');
            const billingQuickAction = document.getElementById('billingQuickAction');
            
            if (userNameElement) userNameElement.textContent = user.name;
            if (userEmailElement) userEmailElement.textContent = user.email;
            if (userInitialsElement) {
                const initials = user.name.split(' ').map(n => n[0]).join('').toUpperCase();
                userInitialsElement.textContent = initials;
            }
            
            if (welcomeMessageElement) {
                const hour = new Date().getHours();
                let greeting = 'Good ';
                if (hour < 12) greeting += 'morning';
                else if (hour < 18) greeting += 'afternoon';
                else greeting += 'evening';
                welcomeMessageElement.textContent = `${greeting}, ${user.name.split(' ')[0]}!`;
            }

            if (['super_admin','admin','org_admin'].includes(user.role)) {
                if (adminNavLink) adminNavLink.classList.remove('hidden');
                if (adminQuickAction) adminQuickAction.classList.remove('hidden');
                if (['admin', 'org_admin'].includes(user.role)) {
                    if (billingNavLink) billingNavLink.classList.remove('hidden');
                    if (billingQuickAction) billingQuickAction.classList.remove('hidden');
                } else {
                    if (billingNavLink) billingNavLink.classList.add('hidden');
                    if (billingQuickAction) billingQuickAction.classList.add('hidden');
                }
            } else {
                if (adminNavLink) adminNavLink.classList.add('hidden');
                if (billingNavLink) billingNavLink.classList.add('hidden');
                if (adminQuickAction) adminQuickAction.classList.add('hidden');
                if (billingQuickAction) billingQuickAction.classList.add('hidden');
            }
        }
    },
    
    async loadStats() {
        try {
            const response = await Auth.protectedFetch('/api/documents/stats');
            if (response.ok) {
                const stats = await response.json();
                
                // Update stats cards
                const totalDocumentsElement = document.getElementById('totalDocuments');
                const storageUsedElement = document.getElementById('storageUsed');
                const sharedDocumentsElement = document.getElementById('sharedDocuments');
                const activeWorkflowsElement = document.getElementById('activeWorkflows');
                
                if (totalDocumentsElement) {
                    totalDocumentsElement.textContent = stats.total_documents;
                }
                if (storageUsedElement) {
                    storageUsedElement.textContent = stats.storage_used_mb + ' MB';
                }
                if (sharedDocumentsElement) {
                    sharedDocumentsElement.textContent = stats.shared_documents ?? 0;
                }
                if (activeWorkflowsElement) {
                    activeWorkflowsElement.textContent = stats.active_workflows ?? 0;
                }
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    },
    
    async loadRecentDocuments() {
        try {
            const response = await Auth.protectedFetch('/api/documents?per_page=6&sort_by=created_at&sort_order=desc');
            if (response.ok) {
                const data = await response.json();
                this.displayRecentDocuments(data.documents);
            }
        } catch (error) {
            console.error('Error loading recent documents:', error);
        }
    },
    
    displayRecentDocuments(documents) {
        const container = document.getElementById('recentDocuments');
        if (!container) return;
        
        if (documents.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <p>No documents yet. Upload your first document!</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = documents.map(doc => `
            <div class="document-card">
                <div class="doc-icon">
                    <i class="fas fa-file-${this.getFileIcon(doc.file_type)}"></i>
                </div>
                <div class="doc-info">
                    <h4>${doc.title}</h4>
                    <p>${this.formatFileSize(doc.file_size)} - ${this.formatDate(doc.created_at)}</p>
                </div>
                <div class="doc-actions">
                    <button class="btn-icon" onclick="Dashboard.previewDocument(${doc.id})">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn-icon" onclick="Dashboard.shareDocument(${doc.id})">
                        <i class="fas fa-share-alt"></i>
                    </button>
                </div>
            </div>
        `).join('');
    },
    
    async loadActiveWorkflows() {
        try {
            const response = await Auth.protectedFetch('/api/workflows/instances');
            if (response.ok) {
                const data = await response.json();
                this.displayActiveWorkflows(data.instances);
            }
        } catch (error) {
            console.error('Error loading active workflows:', error);
        }
    },
    
    displayActiveWorkflows(workflows) {
        const container = document.getElementById('activeWorkflowsList');
        if (!container) return;
        
        if (workflows.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <p>No active workflows.</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = workflows.map(wf => `
            <div class="workflow-item">
                <div class="workflow-info">
                    <h4>${wf.workflow_name}</h4>
                    <p>${wf.document_title} - Step ${wf.current_step + 1}</p>
                </div>
                <div class="workflow-status">
                    <span class="status-badge status-${wf.status}">${wf.status}</span>
                </div>
                <div class="workflow-actions">
                    <button class="btn-icon" onclick="window.location.href='/workflows/${wf.id}'">
                        <i class="fas fa-arrow-right"></i>
                    </button>
                </div>
            </div>
        `).join('');
    },
    
    setupEventListeners() {
        // Logout button
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => Auth.logout());
        }
        
        // Upload button
        const uploadBtn = document.querySelector('.btn-upload');
        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => this.showUploadModal());
        }
        
        // Search functionality
        const searchInput = document.querySelector('.search-bar input');
        if (searchInput) {
            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.performSearch(searchInput.value);
                }
            });
        }

        const notificationsBtn = document.getElementById('notificationsBtn');
        const notificationsPanel = document.getElementById('notificationsPanel');
        const refreshNotificationsBtn = document.getElementById('refreshNotificationsBtn');
        const helpBtn = document.getElementById('helpBtn');
        const helpModal = document.getElementById('helpModal');
        const helpModalClose = document.getElementById('helpModalClose');

        if (notificationsBtn && notificationsPanel) {
            notificationsBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                notificationsPanel.classList.toggle('hidden');
                const isOpen = !notificationsPanel.classList.contains('hidden');
                if (isOpen) {
                    this.markNotificationsAsRead();
                }
            });
        }

        if (refreshNotificationsBtn) {
            refreshNotificationsBtn.addEventListener('click', () => this.loadNotifications());
        }

        if (helpBtn && helpModal) {
            helpBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                helpModal.classList.remove('hidden');
                helpModal.style.display = 'flex';
            });
        }

        if (helpModalClose && helpModal) {
            helpModalClose.addEventListener('click', () => {
                helpModal.classList.add('hidden');
                helpModal.style.display = 'none';
            });
        }

        window.addEventListener('click', (e) => {
            if (notificationsPanel && !notificationsPanel.classList.contains('hidden')) {
                if (!notificationsPanel.contains(e.target) && !(notificationsBtn && notificationsBtn.contains(e.target))) {
                    notificationsPanel.classList.add('hidden');
                }
            }
            if (helpModal && e.target === helpModal) {
                helpModal.classList.add('hidden');
                helpModal.style.display = 'none';
            }
        });
    },
    
    showUploadModal() {
        const modal = document.getElementById('uploadModal');
        if (modal) {
            this.setupUploadModal();
            modal.style.display = 'flex';
        }
    },
    
    setupUploadModal() {
        if (this.uploadModalInitialized) return;
        this.uploadModalInitialized = true;

        const modal = document.getElementById('uploadModal');
        const closeBtn = modal.querySelector('.modal-close');
        const uploadArea = modal.querySelector('.upload-area');
        const fileInput = document.getElementById('fileInput');
        const browseBtn = document.getElementById('browseBtn');
        if (!modal || !closeBtn || !uploadArea || !fileInput) return;
        
        uploadArea.addEventListener('click', () => fileInput.click());
        if (browseBtn) {
            browseBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                fileInput.click();
            });
        }
        
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            this.handleFiles(e.dataTransfer.files);
        });
        
        fileInput.addEventListener('change', (e) => {
            this.handleFiles(e.target.files);
            fileInput.value = '';
        });
        
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
        
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
    },
    
    async handleFiles(files) {
        const uploadProgress = document.getElementById('uploadProgress');
        uploadProgress.style.display = 'block';
        uploadProgress.innerHTML = '';
        
        for (let i = 0; i < files.length; i++) {
            await this.uploadFile(files[i], i);
        }
        
        // Refresh dashboard data
        this.loadStats();
        this.loadRecentDocuments();
    },
    
    async uploadFile(file, index) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('title', file.name);
        
        const progressBar = this.createProgressBar(file.name);
        
        try {
            const xhr = new XMLHttpRequest();
            
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    const percentComplete = (e.loaded / e.total) * 100;
                    this.updateProgressBar(progressBar, percentComplete);
                }
            });
            
            xhr.onload = () => {
                if (xhr.status === 201) {
                    progressBar.classList.add('success');
                } else {
                    progressBar.classList.add('error');
                    const error = JSON.parse(xhr.responseText).error;
                    this.updateProgressBarText(progressBar, `Error: ${error}`);
                }
            };
            
            xhr.onerror = () => {
                progressBar.classList.add('error');
                this.updateProgressBarText(progressBar, 'Upload failed');
            };
            
            xhr.open('POST', '/api/documents/upload');
            xhr.setRequestHeader('Authorization', `Bearer ${Auth.getAccessToken()}`);
            xhr.send(formData);
            
        } catch (error) {
            console.error('Upload error:', error);
            progressBar.classList.add('error');
            this.updateProgressBarText(progressBar, 'Upload failed');
        }
    },
    
    createProgressBar(filename) {
        const uploadProgress = document.getElementById('uploadProgress');
        const progressBar = document.createElement('div');
        progressBar.className = 'progress-item';
        progressBar.innerHTML = `
            <div class="progress-info">
                <span>${filename}</span>
                <span class="progress-percent">0%</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill"></div>
            </div>
        `;
        uploadProgress.appendChild(progressBar);
        return progressBar;
    },
    
    updateProgressBar(progressBar, percent) {
        const percentElement = progressBar.querySelector('.progress-percent');
        const fillElement = progressBar.querySelector('.progress-fill');
        
        percentElement.textContent = Math.round(percent) + '%';
        fillElement.style.width = percent + '%';
    },
    
    updateProgressBarText(progressBar, text) {
        const textElement = progressBar.querySelector('.progress-info span:first-child');
        textElement.textContent = text;
    },
    
    async previewDocument(docId) {
        try {
            const response = await Auth.protectedFetch(`/api/documents/${docId}`);
            if (response.ok) {
                const doc = await response.json();
                // In a real app, you would open a preview modal
                // For now, we'll navigate to document detail
                window.location.href = `/documents/${docId}`;
            }
        } catch (error) {
            console.error('Error previewing document:', error);
        }
    },
    
    async shareDocument(docId) {
        try {
            const response = await Auth.protectedFetch(`/api/documents/${docId}`);
            if (response.ok) {
                const doc = await response.json();
                // Show share modal or implement sharing logic
                console.log('Share document:', doc);
                // You would typically open a share modal here
            }
        } catch (error) {
            console.error('Error getting document for sharing:', error);
        }
    },

    async loadNotifications() {
        const notificationCount = document.getElementById('notificationCount');
        const notificationsList = document.getElementById('notificationsList');
        if (notificationsList) {
            notificationsList.innerHTML = '<div class="notification-item"><p>Loading...</p></div>';
        }

        try {
            const response = await Auth.protectedFetch('/api/documents/activity?per_page=10');
            if (!response.ok) {
                throw new Error('Unable to load activity');
            }
            const data = await response.json();
            this.notifications = data.activity || [];
            this.renderNotifications();
            this.updateNotificationBadge();
        } catch (error) {
            console.error('Error loading notifications:', error);
            this.notifications = [];
            if (notificationsList) {
                notificationsList.innerHTML = '<div class="notification-item"><p>No notifications right now.</p></div>';
            }
            if (notificationCount) {
                notificationCount.textContent = '0';
                notificationCount.style.display = 'none';
            }
        }
    },

    renderNotifications() {
        const notificationsList = document.getElementById('notificationsList');
        if (!notificationsList) return;
        if (!this.notifications.length) {
            notificationsList.innerHTML = '<div class="notification-item"><p>No recent activity.</p></div>';
            return;
        }

        notificationsList.innerHTML = this.notifications.map((item) => `
            <div class="notification-item">
                <p>${item.details || item.action}</p>
                <small>${this.formatDate(item.created_at)}</small>
            </div>
        `).join('');
    },
    
    performSearch(query) {
        if (query.trim()) {
            window.location.href = `/documents?search=${encodeURIComponent(query)}`;
        }
    },
    
    // Helper functions
    getFileIcon(fileType) {
        const iconMap = {
            'pdf': 'pdf',
            'doc': 'word',
            'docx': 'word',
            'xls': 'excel',
            'xlsx': 'excel',
            'ppt': 'powerpoint',
            'pptx': 'powerpoint',
            'txt': 'alt',
            'jpg': 'image',
            'jpeg': 'image',
            'png': 'image'
        };
        return iconMap[fileType] || 'alt';
    },
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },
    
    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }
};

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname === '/dashboard') {
        Dashboard.init();
    }
});

window.Dashboard = Dashboard;
