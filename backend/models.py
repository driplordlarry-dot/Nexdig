from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    organization_type = db.Column(db.String(30), default='general')
    role = db.Column(db.String(20), default='user')  # 'user', 'org_admin', 'super_admin' (legacy: 'admin')
    plan = db.Column(db.String(20), default='free')  # 'free', 'pro', 'business'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    documents = db.relationship('Document', backref='owner', lazy=True)
    workflows = db.relationship('Workflow', backref='creator', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_role_permissions(self):
        permissions = {
            'user': ['view_documents', 'upload_documents', 'edit_own_documents'],
            'org_admin': ['view_documents', 'upload_documents', 'edit_all_documents',
                          'delete_documents', 'manage_users', 'view_logs'],
            'super_admin': ['view_documents', 'upload_documents', 'edit_all_documents',
                            'delete_documents', 'manage_users', 'view_logs'],
            'admin': ['view_documents', 'upload_documents', 'edit_all_documents', 
                     'delete_documents', 'manage_users', 'view_logs']
        }
        return permissions.get(self.role, [])

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50))
    file_size = db.Column(db.Integer)  # in bytes
    file_path = db.Column(db.String(500), nullable=False)
    thumbnail_path = db.Column(db.String(500))
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    tags = db.Column(db.String(500))  # comma-separated tags
    category = db.Column(db.String(50))
    status = db.Column(db.String(20), default='active')  # 'active', 'archived', 'deleted'
    is_public = db.Column(db.Boolean, default=False)
    version = db.Column(db.Integer, default=1)
    parent_document_id = db.Column(db.Integer, db.ForeignKey('documents.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_accessed = db.Column(db.DateTime)
    access_count = db.Column(db.Integer, default=0)
    
    # OCR fields
    ocr_text = db.Column(db.Text)
    ocr_processed = db.Column(db.Boolean, default=False)
    
    # Relationships
    versions = db.relationship('Document', backref=db.backref('parent', remote_side=[id]))
    shares = db.relationship('DocumentShare', backref='document', lazy=True)

class DocumentShare(db.Model):
    __tablename__ = 'document_shares'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    shared_with_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    shared_with_email = db.Column(db.String(120))
    permission = db.Column(db.String(20), default='view')  # 'view', 'edit', 'comment'
    share_token = db.Column(db.String(100), unique=True)
    expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_by = db.relationship('User', foreign_keys=[created_by_id])

class Workflow(db.Model):
    __tablename__ = 'workflows'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    workflow_type = db.Column(db.String(50))  # 'approval', 'review', 'signature'
    steps = db.Column(db.Text)  # JSON string of workflow steps
    status = db.Column(db.String(20), default='draft')  # 'draft', 'active', 'archived'
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class WorkflowInstance(db.Model):
    __tablename__ = 'workflow_instances'
    
    id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(db.Integer, db.ForeignKey('workflows.id'), nullable=False)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    current_step = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'in_progress', 'completed', 'rejected'
    participants = db.Column(db.Text)  # JSON string of participant info
    steps_data = db.Column(db.Text)  # JSON string of step data
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(120))
    subject = db.Column(db.String(80), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_replied = db.Column(db.Boolean, default=False)
    replied_at = db.Column(db.DateTime)
    reply_message = db.Column(db.Text)
    replied_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DemoRequest(db.Model):
    __tablename__ = 'demo_requests'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(120), nullable=False)
    employees = db.Column(db.String(40), nullable=False)
    interest = db.Column(db.String(80), nullable=False)
    preferred_date = db.Column(db.String(30), nullable=False)
    preferred_time = db.Column(db.String(30), nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Tag(db.Model):
    __tablename__ = 'tags'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    color = db.Column(db.String(7))  # hex color
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class TeamInvite(db.Model):
    __tablename__ = 'team_invites'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    role = db.Column(db.String(20), default='user')
    plan = db.Column(db.String(20), default='free')
    company = db.Column(db.String(100))
    organization_type = db.Column(db.String(30), default='general')
    token_hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    invited_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    invited_by = db.relationship('User', foreign_keys=[invited_by_user_id])
    expires_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.utcnow() + timedelta(days=3))
    accepted_at = db.Column(db.DateTime)
    revoked_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
