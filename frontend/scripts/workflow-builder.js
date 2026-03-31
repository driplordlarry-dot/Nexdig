// Workflow builder functionality

const WorkflowBuilder = {
    currentWorkflow: null,
    isDirty: false,
    
    init() {
        if (this.initialized) return;
        this.initialized = true;
        this.setupTabs();
        this.setupTemplateSelection();
        this.setupStepBuilder();
        this.setupEventListeners();
        this.loadWorkflows();
        
        // Warn about unsaved changes
        window.addEventListener('beforeunload', (e) => {
            if (this.isDirty) {
                e.preventDefault();
                e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
            }
        });

        const params = new URLSearchParams(window.location.search);
        if (params.get('create') === 'true') {
            const createTab = document.querySelector('[data-tab=\"create\"]');
            if (createTab) createTab.click();
        }
        const initialTemplate = params.get('template');
        const initialSector = params.get('sector');
        if (initialTemplate) {
            this.loadTemplate(initialTemplate, initialSector).catch(console.error);
            const createTab = document.querySelector('[data-tab=\"create\"]');
            if (createTab) createTab.click();
        }
    },
    
    setupTabs() {
        const tabBtns = document.querySelectorAll('.tab-btn');
        tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const tabId = btn.dataset.tab;
                
                // Update active tab button
                tabBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                
                // Show selected tab content
                document.querySelectorAll('.tab-content').forEach(content => {
                    content.classList.remove('active');
                });
                document.getElementById(tabId)?.classList.add('active');
            });
        });
    },
    
    setupTemplateSelection() {
        const templateCards = document.querySelectorAll('.template-card');
        templateCards.forEach(card => {
            card.addEventListener('click', () => {
                const templateId = card.dataset.template;
                const sector = card.dataset.sector || null;
                templateCards.forEach(item => item.classList.remove('is-selected'));
                card.classList.add('is-selected');
                this.loadTemplate(templateId, sector);
            });
        });
    },
    
    async loadTemplate(templateId, sector = null) {
        try {
            const endpoint = sector
                ? `/api/workflows/templates?sector=${encodeURIComponent(sector)}`
                : '/api/workflows/templates';
            const response = await Auth.protectedFetch(endpoint);
            if (response.ok) {
                const data = await response.json();
                const template = data.templates.find(t => t.id === templateId);
                if (template) {
                    this.currentWorkflow = {
                        name: template.name,
                        description: template.description,
                        workflow_type: template.type,
                        steps: template.steps
                    };
                    this.updateForm();
                    this.buildStepsPreview();
                }
            }
        } catch (error) {
            console.error('Error loading template:', error);
        }
    },
    
    setupStepBuilder() {
        const addStepBtn = document.getElementById('addStepBtn');
        const stepsContainer = document.getElementById('stepsContainer');
        
        if (addStepBtn && stepsContainer) {
            addStepBtn.addEventListener('click', () => {
                this.addStep();
            });
            
            // Load existing steps if any
            if (this.currentWorkflow?.steps?.length > 0) {
                this.buildStepsPreview();
            } else {
                this.addStep(); // Add first step by default
            }
        }
    },
    
    addStep() {
        const stepsContainer = document.getElementById('stepsContainer');
        if (!stepsContainer) return;
        
        const stepCount = stepsContainer.children.length + 1;
        const stepId = `step-${stepCount}`;
        
        const stepElement = document.createElement('div');
        stepElement.className = 'workflow-step';
        stepElement.dataset.stepId = stepId;
        stepElement.innerHTML = `
            <div class="step-header">
                <div class="step-number">${stepCount}</div>
                <h4>Step ${stepCount}</h4>
                <button type="button" class="btn-icon btn-remove-step">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="step-body">
                <div class="form-group">
                    <label>Step Name</label>
                    <input type="text" class="step-name" placeholder="e.g., Manager Approval" required>
                </div>
                <div class="form-group">
                    <label>Role/Person</label>
                    <input type="text" class="step-role" placeholder="e.g., Manager, Finance Team" required>
                </div>
                <div class="form-group">
                    <label>Action</label>
                    <select class="step-action">
                        <option value="review">Review</option>
                        <option value="approve">Approve</option>
                        <option value="sign">Sign</option>
                        <option value="process">Process</option>
                        <option value="upload">Upload</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Instructions (Optional)</label>
                    <textarea class="step-instructions" rows="2" placeholder="Additional instructions..."></textarea>
                </div>
            </div>
        `;
        
        stepsContainer.appendChild(stepElement);
        
        // Add remove step functionality
        const removeBtn = stepElement.querySelector('.btn-remove-step');
        removeBtn.addEventListener('click', () => {
            stepElement.remove();
            this.renumberSteps();
            this.markDirty();
        });
        
        // Add input listeners for dirty flag
        const inputs = stepElement.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('change', () => this.markDirty());
        });
        
        this.markDirty();
    },
    
    renumberSteps() {
        const steps = document.querySelectorAll('.workflow-step');
        steps.forEach((step, index) => {
            const stepNumber = step.querySelector('.step-number');
            const stepTitle = step.querySelector('h4');
            if (stepNumber) stepNumber.textContent = index + 1;
            if (stepTitle) stepTitle.textContent = `Step ${index + 1}`;
        });
    },
    
    buildStepsPreview() {
        const stepsContainer = document.getElementById('stepsContainer');
        if (!stepsContainer || !this.currentWorkflow?.steps) return;
        
        stepsContainer.innerHTML = '';
        
        this.currentWorkflow.steps.forEach((step, index) => {
            const stepId = `step-${index + 1}`;
            const stepElement = document.createElement('div');
            stepElement.className = 'workflow-step';
            stepElement.dataset.stepId = stepId;
            stepElement.innerHTML = `
                <div class="step-header">
                    <div class="step-number">${index + 1}</div>
                    <h4>${step.name || `Step ${index + 1}`}</h4>
                    <button type="button" class="btn-icon btn-remove-step">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <div class="step-body">
                    <div class="form-group">
                        <label>Step Name</label>
                        <input type="text" class="step-name" value="${step.name || ''}" placeholder="e.g., Manager Approval" required>
                    </div>
                    <div class="form-group">
                        <label>Role/Person</label>
                        <input type="text" class="step-role" value="${step.role || ''}" placeholder="e.g., Manager, Finance Team" required>
                    </div>
                    <div class="form-group">
                        <label>Action</label>
                        <select class="step-action">
                            <option value="review" ${step.action === 'review' ? 'selected' : ''}>Review</option>
                            <option value="approve" ${step.action === 'approve' ? 'selected' : ''}>Approve</option>
                            <option value="sign" ${step.action === 'sign' ? 'selected' : ''}>Sign</option>
                            <option value="process" ${step.action === 'process' ? 'selected' : ''}>Process</option>
                            <option value="upload" ${step.action === 'upload' ? 'selected' : ''}>Upload</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Instructions (Optional)</label>
                        <textarea class="step-instructions" rows="2" placeholder="Additional instructions...">${step.instructions || ''}</textarea>
                    </div>
                </div>
            `;
            
            stepsContainer.appendChild(stepElement);
            
            // Add remove step functionality
            const removeBtn = stepElement.querySelector('.btn-remove-step');
            removeBtn.addEventListener('click', () => {
                stepElement.remove();
                this.renumberSteps();
                this.markDirty();
            });
            
            // Add input listeners for dirty flag
            const inputs = stepElement.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                input.addEventListener('change', () => this.markDirty());
            });
        });
        
        this.markDirty();
    },
    
    setupEventListeners() {
        // Form submission
        const workflowForm = document.getElementById('workflowForm');
        if (workflowForm) {
            workflowForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.saveWorkflow();
            });
        }
        
        // Form input changes
        const formInputs = document.querySelectorAll('#workflowForm input, #workflowForm select, #workflowForm textarea');
        formInputs.forEach(input => {
            input.addEventListener('change', () => this.markDirty());
        });
        
        // Save button
        const saveBtn = document.getElementById('saveWorkflowBtn');
        if (saveBtn) {
            saveBtn.addEventListener('click', () => this.saveWorkflow());
        }
        
        // New workflow button
        const newWorkflowBtn = document.getElementById('newWorkflowBtn');
        if (newWorkflowBtn) {
            newWorkflowBtn.addEventListener('click', () => this.newWorkflow());
        }
    },
    
    async loadWorkflows() {
        try {
            const response = await Auth.protectedFetch('/api/workflows');
            if (response.ok) {
                const data = await response.json();
                this.displayWorkflows(data.workflows);
            }
        } catch (error) {
            console.error('Error loading workflows:', error);
        }
    },
    
    displayWorkflows(workflows) {
        const container = document.getElementById('workflowsList');
        if (!container) return;
        
        if (workflows.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-project-diagram"></i>
                    <h3>No workflows yet</h3>
                    <p>Create your first workflow to automate document processes</p>
                    <button class="btn btn-primary" onclick="WorkflowBuilder.newWorkflow()">
                        <i class="fas fa-plus"></i> Create Workflow
                    </button>
                </div>
            `;
            return;
        }
        
        container.innerHTML = workflows.map(wf => `
            <div class="workflow-item">
                <div class="workflow-icon">
                    <i class="fas fa-project-diagram"></i>
                </div>
                <div class="workflow-info">
                    <h4>${wf.name}</h4>
                    <p>${wf.description || 'No description'}</p>
                    <div class="workflow-meta">
                        <span>${wf.workflow_type}</span>
                        <span>${wf.steps?.length || 0} steps</span>
                        <span>Created ${this.formatDate(wf.created_at)}</span>
                    </div>
                </div>
                <div class="workflow-actions">
                    <button class="btn-icon" onclick="WorkflowBuilder.editWorkflow(${wf.id})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-icon" onclick="WorkflowBuilder.deleteWorkflow(${wf.id})">
                        <i class="fas fa-trash"></i>
                    </button>
                    <button class="btn-icon" onclick="WorkflowBuilder.startWorkflow(${wf.id})">
                        <i class="fas fa-play"></i>
                    </button>
                </div>
            </div>
        `).join('');
    },
    
    updateForm() {
        if (!this.currentWorkflow) return;
        
        const nameInput = document.getElementById('workflowName');
        const descriptionInput = document.getElementById('workflowDescription');
        const typeSelect = document.getElementById('workflowType');
        
        if (nameInput) nameInput.value = this.currentWorkflow.name || '';
        if (descriptionInput) descriptionInput.value = this.currentWorkflow.description || '';
        if (typeSelect) typeSelect.value = this.currentWorkflow.workflow_type || 'approval';
    },
    
    async saveWorkflow() {
        const nameInput = document.getElementById('workflowName');
        const descriptionInput = document.getElementById('workflowDescription');
        const typeSelect = document.getElementById('workflowType');
        
        if (!nameInput || !nameInput.value.trim()) {
            alert('Workflow name is required');
            return;
        }
        
        // Collect steps data
        const steps = [];
        const stepElements = document.querySelectorAll('.workflow-step');
        stepElements.forEach(step => {
            const name = step.querySelector('.step-name').value;
            const role = step.querySelector('.step-role').value;
            const action = step.querySelector('.step-action').value;
            const instructions = step.querySelector('.step-instructions').value;
            
            if (name && role) {
                steps.push({
                    name,
                    role,
                    action,
                    instructions: instructions || undefined
                });
            }
        });
        
        if (steps.length === 0) {
            alert('At least one step is required');
            return;
        }
        
        const workflowData = {
            name: nameInput.value.trim(),
            description: descriptionInput.value.trim(),
            workflow_type: typeSelect.value,
            steps: JSON.stringify(steps)
        };
        
        try {
            const workflowId = this.currentWorkflow?.id;
            const url = workflowId ? `/api/workflows/${workflowId}` : '/api/workflows';
            const method = workflowId ? 'PUT' : 'POST';
            
            const response = await Auth.protectedFetch(url, {
                method: method,
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(workflowData)
            });
            
            if (response.ok) {
                const data = await response.json();
                this.isDirty = false;
                alert(workflowId ? 'Workflow updated successfully' : 'Workflow created successfully');
                
                // Reload workflows list
                this.loadWorkflows();
                
                // If new workflow, switch to my workflows tab
                if (!workflowId) {
                    const myWorkflowsTab = document.querySelector('[data-tab="my-workflows"]');
                    if (myWorkflowsTab) myWorkflowsTab.click();
                }
            } else {
                const error = await response.json();
                alert(error.error || 'Failed to save workflow');
            }
        } catch (error) {
            console.error('Error saving workflow:', error);
            alert('Network error. Please try again.');
        }
    },
    
    async editWorkflow(workflowId) {
        try {
            const response = await Auth.protectedFetch(`/api/workflows/${workflowId}`);
            if (response.ok) {
                const workflow = await response.json();
                this.currentWorkflow = workflow;
                this.updateForm();
                this.buildStepsPreview();
                
                // Switch to create tab
                const createTab = document.querySelector('[data-tab="create"]');
                if (createTab) createTab.click();
                
                this.markDirty();
            }
        } catch (error) {
            console.error('Error loading workflow:', error);
        }
    },
    
    async deleteWorkflow(workflowId) {
        if (confirm('Are you sure you want to delete this workflow?')) {
            try {
                const response = await Auth.protectedFetch(`/api/workflows/${workflowId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    this.loadWorkflows();
                    alert('Workflow deleted successfully');
                }
            } catch (error) {
                console.error('Error deleting workflow:', error);
                alert('Failed to delete workflow');
            }
        }
    },
    
    async startWorkflow(workflowId) {
        // In a real implementation, this would open a modal
        // to select a document and configure the workflow instance
        console.log('Starting workflow:', workflowId);
        // You would typically redirect to a page or open a modal here
    },
    
    newWorkflow() {
        if (this.isDirty && !confirm('You have unsaved changes. Create a new workflow anyway?')) {
            return;
        }
        
        this.currentWorkflow = {
            name: '',
            description: '',
            workflow_type: 'approval',
            steps: []
        };
        
        this.updateForm();
        this.buildStepsPreview();
        
        // Switch to create tab
        const createTab = document.querySelector('[data-tab="create"]');
        if (createTab) createTab.click();
    },
    
    markDirty() {
        this.isDirty = true;
        const saveBtn = document.getElementById('saveWorkflowBtn');
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save Workflow*';
        }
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

// Initialize workflow builder when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname === '/workflows') {
        WorkflowBuilder.init();
    }
});

window.WorkflowBuilder = WorkflowBuilder;
