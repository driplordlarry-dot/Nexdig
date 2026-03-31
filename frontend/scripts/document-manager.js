// Document management functionality

const DocumentManager = {
    currentPage: 1,
    currentCategory: 'all',
    currentSort: 'created_at:desc',
    currentSearch: '',
    currentView: 'grid',
    uploadModalInitialized: false,
    shareModalInitialized: false,
    allowedExtensions: new Set(['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'png', 'jpg', 'jpeg']),
    maxFileSizeBytes: 50 * 1024 * 1024,
    
    init() {
        if (this.initialized) return;
        this.initialized = true;
        const params = new URLSearchParams(window.location.search);
        const initialSearch = params.get('search');
        if (initialSearch) {
            this.currentSearch = initialSearch;
            const searchInput = document.getElementById('searchInput');
            if (searchInput) searchInput.value = initialSearch;
        }
        this.setupFilters();
        this.setupViewControls();
        this.setupSearch();
        this.setupUpload();
        this.setupContextMenu();
        this.loadDocuments();
        this.loadCategories();
        if (params.get('upload') === 'true') {
            this.showUploadModal();
        }
    },
    
    setupFilters() {
        const categoryFilter = document.getElementById('categoryFilter');
        const sortFilter = document.getElementById('sortFilter');
        
        if (categoryFilter) {
            categoryFilter.addEventListener('change', (e) => {
                this.currentCategory = e.target.value;
                this.currentPage = 1;
                this.loadDocuments();
            });
        }
        
        if (sortFilter) {
            sortFilter.addEventListener('change', (e) => {
                this.currentSort = e.target.value;
                this.loadDocuments();
            });
        }
    },
    
    setupViewControls() {
        const viewBtns = document.querySelectorAll('.view-btn');
        const gridView = document.getElementById('documentsGrid');
        const listView = document.getElementById('documentsList');
        
        viewBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const view = btn.dataset.view;
                
                // Update active button
                viewBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                
                // Show/hide views
                if (view === 'grid') {
                    gridView.classList.remove('hidden');
                    listView.classList.add('hidden');
                } else {
                    gridView.classList.add('hidden');
                    listView.classList.remove('hidden');
                }
                
                this.currentView = view;
                this.currentPage = 1;
                this.loadDocuments();
            });
        });
    },
    
    setupSearch() {
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    this.currentSearch = e.target.value;
                    this.currentPage = 1;
                    this.loadDocuments();
                }, 500);
            });
        }
    },
    
    setupUpload() {
        const uploadBtn = document.getElementById('uploadBtn');
        const uploadEmptyBtn = document.getElementById('uploadEmptyBtn');
        
        if (uploadBtn) {
            uploadBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.showUploadModal();
            });
        }
        
        if (uploadEmptyBtn) {
            uploadEmptyBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.showUploadModal();
            });
        }
    },
    
    setupContextMenu() {
        const contextMenu = document.getElementById('contextMenu');
        if (!contextMenu) return;
        
        // Hide context menu when clicking elsewhere
        document.addEventListener('click', () => {
            contextMenu.style.display = 'none';
        });
        
        // Right-click on documents
        document.addEventListener('contextmenu', (e) => {
            const target = e.target.closest('[data-context]');
            if (target) {
                e.preventDefault();
                
                // Get document ID
                const docId = target.dataset.id;
                contextMenu.dataset.docId = docId;
                
                // Position menu
                contextMenu.style.top = e.pageY + 'px';
                contextMenu.style.left = e.pageX + 'px';
                contextMenu.style.display = 'block';
            }
        });
        
        // Context menu actions
        contextMenu.addEventListener('click', (e) => {
            const actionItem = e.target.closest('.context-menu-item');
            if (actionItem) {
                const action = actionItem.dataset.action;
                const docId = contextMenu.dataset.docId;
                
                switch(action) {
                    case 'preview':
                        this.previewDocument(docId);
                        break;
                    case 'download':
                        this.downloadDocument(docId);
                        break;
                    case 'share':
                        this.shareDocument(docId);
                        break;
                    case 'rename':
                        this.renameDocument(docId);
                        break;
                    case 'delete':
                        this.deleteDocument(docId);
                        break;
                }
                
                contextMenu.style.display = 'none';
            }
        });
    },
    
    async loadDocuments() {
        try {
            const params = new URLSearchParams({
                page: this.currentPage,
                per_page: this.currentView === 'grid' ? 12 : 20,
                category: this.currentCategory === 'all' ? '' : this.currentCategory,
                sort_by: this.currentSort.split(':')[0],
                sort_order: this.currentSort.split(':')[1],
                search: this.currentSearch
            });
            
            const response = await Auth.protectedFetch(`/api/documents?${params}`);
            if (response.ok) {
                const data = await response.json();
                this.displayDocuments(data);
                this.updatePagination(data);
            }
        } catch (error) {
            console.error('Error loading documents:', error);
        }
    },
    
    async loadCategories() {
        try {
            const response = await Auth.protectedFetch('/api/documents/categories');
            if (response.ok) {
                const data = await response.json();
                this.populateCategoryFilter(data.categories);
            }
        } catch (error) {
            console.error('Error loading categories:', error);
        }
    },
    
    populateCategoryFilter(categories) {
        const select = document.getElementById('categoryFilter');
        if (!select) return;
        
        // Clear existing options except "All Categories"
        while (select.options.length > 1) {
            select.remove(1);
        }
        
        // Add new categories
        categories.forEach(category => {
            if (category) {
                const option = document.createElement('option');
                option.value = category;
                option.textContent = category;
                select.appendChild(option);
            }
        });
    },
    
    displayDocuments(data) {
        const gridContainer = document.getElementById('documentsGrid');
        const listContainer = document.getElementById('documentsList');
        const emptyState = document.getElementById('emptyState');
        
        if (!gridContainer || !listContainer || !emptyState) return;
        
        if (data.documents.length === 0) {
            gridContainer.innerHTML = '';
            listContainer.innerHTML = '';
            emptyState.classList.remove('hidden');
            return;
        }
        
        emptyState.classList.add('hidden');
        
        // Grid view
        gridContainer.innerHTML = data.documents.map(doc => `
            <div class="document-card" data-id="${doc.id}" data-context>
                <div class="card-header">
                    <div class="doc-icon">
                        <i class="fas fa-file-${this.getFileIcon(doc.file_type)}"></i>
                    </div>
                    <div class="card-actions">
                        <button class="btn-icon" onclick="DocumentManager.previewDocument(${doc.id})">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn-icon" onclick="DocumentManager.shareDocument(${doc.id})">
                            <i class="fas fa-share-alt"></i>
                        </button>
                    </div>
                </div>
                <div class="card-body">
                    <h4>${doc.title}</h4>
                    <p class="doc-meta">${this.formatFileSize(doc.file_size)} | ${this.formatDate(doc.created_at)}</p>
                    <div class="doc-tags">
                        ${doc.tags.map(tag => `<span class="tag">${tag}</span>`).join('')}
                    </div>
                </div>
            </div>
        `).join('');
        
        // List view
        listContainer.innerHTML = data.documents.map(doc => `
            <div class="document-row" data-id="${doc.id}" data-context>
                <div class="row-icon">
                    <i class="fas fa-file-${this.getFileIcon(doc.file_type)}"></i>
                </div>
                <div class="row-info">
                    <h4>${doc.title}</h4>
                    <p>${doc.category} | ${this.formatFileSize(doc.file_size)} | ${this.formatDate(doc.created_at)}</p>
                    <div class="row-tags">
                        ${doc.tags.map(tag => `<span class="tag">${tag}</span>`).join('')}
                    </div>
                </div>
                <div class="row-actions">
                    <button class="btn-icon" onclick="DocumentManager.previewDocument(${doc.id})">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn-icon" onclick="DocumentManager.downloadDocument(${doc.id})">
                        <i class="fas fa-download"></i>
                    </button>
                    <button class="btn-icon" onclick="DocumentManager.shareDocument(${doc.id})">
                        <i class="fas fa-share-alt"></i>
                    </button>
                </div>
            </div>
        `).join('');
    },
    
    updatePagination(data) {
        const pagination = document.getElementById('pagination');
        if (!pagination) return;
        
        if (data.pages <= 1) {
            pagination.innerHTML = '';
            return;
        }
        
        let html = '';
        
        // Previous button
        if (this.currentPage > 1) {
            html += `<button class="pagination-btn" onclick="DocumentManager.changePage(${this.currentPage - 1})">
                <i class="fas fa-chevron-left"></i>
            </button>`;
        }
        
        // Page numbers
        for (let i = 1; i <= data.pages; i++) {
            if (i === this.currentPage) {
                html += `<button class="pagination-btn active">${i}</button>`;
            } else if (i === 1 || i === data.pages || 
                      (i >= this.currentPage - 1 && i <= this.currentPage + 1)) {
                html += `<button class="pagination-btn" onclick="DocumentManager.changePage(${i})">${i}</button>`;
            } else if (i === this.currentPage - 2 || i === this.currentPage + 2) {
                html += `<span class="pagination-ellipsis">...</span>`;
            }
        }
        
        // Next button
        if (this.currentPage < data.pages) {
            html += `<button class="pagination-btn" onclick="DocumentManager.changePage(${this.currentPage + 1})">
                <i class="fas fa-chevron-right"></i>
            </button>`;
        }
        
        pagination.innerHTML = html;
    },
    
    changePage(page) {
        this.currentPage = page;
        this.loadDocuments();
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
        const closeBtn = modal.querySelector('.modal-header .modal-close');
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
        if (!files || files.length === 0) return;

        const validFiles = [];
        for (const file of files) {
            const ext = (file.name.split('.').pop() || '').toLowerCase();
            if (!this.allowedExtensions.has(ext)) {
                alert(`Unsupported file type: ${file.name}`);
                continue;
            }
            if (file.size > this.maxFileSizeBytes) {
                alert(`File is too large (max 50MB): ${file.name}`);
                continue;
            }
            validFiles.push(file);
        }

        if (validFiles.length === 0) return;

        const uploadProgress = document.getElementById('uploadProgress');
        uploadProgress.style.display = 'block';
        uploadProgress.innerHTML = '';
        
        for (let i = 0; i < validFiles.length; i++) {
            await this.uploadFile(validFiles[i], i);
        }
        
        // Refresh documents list
        this.loadDocuments();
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
        window.location.href = `/documents/${docId}`;
    },
    
    async downloadDocument(docId) {
        try {
            const response = await Auth.protectedFetch(`/api/documents/${docId}/download`);
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                
                // Try to get filename from headers
                const contentDisposition = response.headers.get('Content-Disposition');
                let filename = 'document';
                if (contentDisposition) {
                    const match = contentDisposition.match(/filename="?(.+)"?/);
                    if (match) filename = match[1];
                }
                
                a.download = filename;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            }
        } catch (error) {
            console.error('Download error:', error);
        }
    },
    
    async shareDocument(docId) {
        const modal = document.getElementById('shareModal');
        if (!modal) return;
        
        try {
            const response = await Auth.protectedFetch(`/api/documents/${docId}`);
            if (response.ok) {
                const doc = await response.json();
                
                // Populate share modal
                const docNameInput = document.getElementById('shareDocName');
                if (docNameInput) docNameInput.value = doc.title;
                
                modal.dataset.docId = docId;
                modal.style.display = 'flex';
                this.setupShareModal();
            }
        } catch (error) {
            console.error('Error getting document for sharing:', error);
        }
    },
    
    setupShareModal() {
        if (this.shareModalInitialized) return;
        this.shareModalInitialized = true;

        const modal = document.getElementById('shareModal');
        const closeBtn = modal.querySelector('.modal-header .modal-close');
        const submitBtn = document.getElementById('shareSubmitBtn');
        const copyBtn = document.getElementById('copyShareLinkBtn');
        
        if (!modal || !closeBtn || !submitBtn || !copyBtn) return;
        
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
            const shareLinkContainer = document.getElementById('shareLinkContainer');
            if (shareLinkContainer) shareLinkContainer.style.display = 'none';
        });
        
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
                const shareLinkContainer = document.getElementById('shareLinkContainer');
                if (shareLinkContainer) shareLinkContainer.style.display = 'none';
            }
        });
        
        submitBtn.addEventListener('click', async () => {
            const docId = modal.dataset.docId;
            const email = document.getElementById('shareEmail').value;
            const permission = document.getElementById('sharePermission').value;
            const expiry = document.getElementById('shareExpiry').value;
            const originalText = submitBtn.textContent;
            
            if (!email) {
                alert('Please enter an email address');
                return;
            }
            
            try {
                const response = await Auth.protectedFetch('/api/documents/share', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        document_id: docId,
                        shared_with_email: email,
                        permission: permission,
                        expiry_days: expiry === 'never' ? null : parseInt(expiry)
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    
                    // Show share link
                    const shareLink = `${window.location.origin}/shared/${data.share_token}`;
                    const shareLinkInput = document.getElementById('shareLink');
                    if (shareLinkInput) shareLinkInput.value = shareLink;
                    
                    const shareLinkContainer = document.getElementById('shareLinkContainer');
                    if (shareLinkContainer) shareLinkContainer.style.display = 'block';
                    submitBtn.textContent = 'Link Ready';
                } else {
                    const error = await response.json();
                    alert(error.error || 'Failed to share document');
                }
            } catch (error) {
                console.error('Share error:', error);
                alert('Network error. Please try again.');
            } finally {
                setTimeout(() => {
                    submitBtn.textContent = originalText;
                }, 1200);
            }
        });
        
        copyBtn.addEventListener('click', async () => {
            const shareLink = document.getElementById('shareLink');
            if (!shareLink) return;

            // Show copied feedback
            const originalHTML = copyBtn.innerHTML;
            try {
                if (window.Utils && typeof Utils.copyToClipboard === 'function') {
                    await Utils.copyToClipboard(shareLink.value);
                } else {
                    shareLink.select();
                    document.execCommand('copy');
                }
                copyBtn.innerHTML = '<i class="fas fa-check"></i>';
            } catch (err) {
                copyBtn.innerHTML = '<i class="fas fa-times"></i>';
            } finally {
                setTimeout(() => {
                    copyBtn.innerHTML = originalHTML;
                }, 1200);
            }
        });
    },
    
    async renameDocument(docId) {
        const newName = prompt('Enter new name:');
        if (newName) {
            try {
                const response = await Auth.protectedFetch(`/api/documents/${docId}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        title: newName
                    })
                });
                
                if (response.ok) {
                    this.loadDocuments();
                }
            } catch (error) {
                console.error('Rename error:', error);
            }
        }
    },
    
    async deleteDocument(docId) {
        if (confirm('Are you sure you want to delete this document?')) {
            try {
                const response = await Auth.protectedFetch(`/api/documents/${docId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    this.loadDocuments();
                }
            } catch (error) {
                console.error('Delete error:', error);
            }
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
            year: 'numeric'
        });
    }
};

// Initialize document manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname === '/documents') {
        DocumentManager.init();
    }
});

window.DocumentManager = DocumentManager;
