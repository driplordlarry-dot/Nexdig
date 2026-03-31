from flask import Flask, render_template, send_from_directory, url_for
from flask_cors import CORS
from flask_login import LoginManager
from flask_jwt_extended import JWTManager
import os
import sqlite3
from jinja2 import TemplateNotFound
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

from config import config
from models import db, User
from auth import auth_bp
from document_routes import document_bp
from workflow_routes import workflow_bp
from admin_routes import admin_bp
from billing_routes import billing_bp
from public_routes import public_bp

def create_app(config_name='default'):
    app = Flask(__name__, 
                static_folder='../frontend',
                template_folder='../frontend')
    app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    CORS(app, supports_credentials=True)
    
    # JWT Manager
    jwt = JWTManager(app)
    
    # Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    def run_startup_migrations():
        inspector = inspect(db.engine)
        user_columns = {col['name'] for col in inspector.get_columns('users')}
        if 'organization_type' not in user_columns:
            db.session.execute(
                text("ALTER TABLE users ADD COLUMN organization_type VARCHAR(30) DEFAULT 'general'")
            )
            db.session.commit()

        table_names = set(inspector.get_table_names())
        if 'contact_messages' in table_names:
            contact_columns = {col['name'] for col in inspector.get_columns('contact_messages')}
            contact_migrations = [
                ('is_replied', "ALTER TABLE contact_messages ADD COLUMN is_replied BOOLEAN DEFAULT 0"),
                ('replied_at', "ALTER TABLE contact_messages ADD COLUMN replied_at DATETIME"),
                ('reply_message', "ALTER TABLE contact_messages ADD COLUMN reply_message TEXT"),
                ('replied_by_user_id', "ALTER TABLE contact_messages ADD COLUMN replied_by_user_id INTEGER")
            ]
            for column_name, sql in contact_migrations:
                if column_name not in contact_columns:
                    db.session.execute(text(sql))
            db.session.commit()

    def import_legacy_users_if_needed():
        # Only import from legacy DB for an empty target DB.
        # Otherwise, soft-deleted users can reappear on every restart.
        if User.query.count() > 0:
            return

        legacy_db = os.path.abspath(os.path.join(app.root_path, '..', 'instance', 'dochub.db'))
        current_db = os.path.abspath(os.path.join(app.root_path, 'instance', 'dochub.db'))
        if not os.path.exists(legacy_db) or legacy_db == current_db:
            return

        try:
            conn = sqlite3.connect(legacy_db)
            cur = conn.cursor()
            cur.execute("PRAGMA table_info(users)")
            cols = [c[1] for c in cur.fetchall()]
            if not cols:
                conn.close()
                return

            # Support old and new schemas.
            has_org_type = 'organization_type' in cols
            if has_org_type:
                cur.execute(
                    "SELECT email, password_hash, name, company, organization_type, role, plan, is_active, created_at, last_login FROM users"
                )
            else:
                cur.execute(
                    "SELECT email, password_hash, name, company, role, plan, is_active, created_at, last_login FROM users"
                )

            rows = cur.fetchall()
            conn.close()
            for row in rows:
                if has_org_type:
                    email, password_hash, name, company, organization_type, role, plan, is_active, _created_at, _last_login = row
                else:
                    email, password_hash, name, company, role, plan, is_active, _created_at, _last_login = row
                    organization_type = 'general'

                if not email:
                    continue
                if User.query.filter_by(email=email).first():
                    continue
                user = User(
                    email=email,
                    password_hash=password_hash,
                    name=name or 'User',
                    company=company or '',
                    organization_type=organization_type or 'general',
                    role=role or 'user',
                    plan=plan or 'free',
                    is_active=bool(is_active)
                )
                db.session.add(user)
            db.session.commit()
        except Exception:
            db.session.rollback()

    def ensure_admin_user():
        admin_email = os.environ.get('DOCHUB_ADMIN_EMAIL', 'admin@dochub.local')
        admin_password = os.environ.get('DOCHUB_ADMIN_PASSWORD', 'Admin1234')
        existing_admin = User.query.filter_by(email=admin_email).first()
        if existing_admin:
            if existing_admin.role != 'super_admin':
                existing_admin.role = 'super_admin'
                db.session.commit()
            return

        if User.query.filter_by(role='super_admin').first():
            return

        admin = User(
            email=admin_email,
            name='Admin User',
            company='DocHub',
            organization_type='general',
            role='super_admin',
            plan='business',
            is_active=True
        )
        admin.password_hash = generate_password_hash(admin_password)
        db.session.add(admin)
        db.session.commit()
    
    # Create upload directory
    with app.app_context():
        upload_dir = os.path.join(app.root_path, '..', app.config['UPLOAD_FOLDER'])
        os.makedirs(upload_dir, exist_ok=True)
        
        # Create database tables
        db.create_all()
        run_startup_migrations()
        import_legacy_users_if_needed()
        ensure_admin_user()
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(document_bp, url_prefix='/api/documents')
    app.register_blueprint(workflow_bp, url_prefix='/api/workflows')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(billing_bp, url_prefix='/api/billing')
    app.register_blueprint(public_bp, url_prefix='/api/public')

    def render_with_fallback(template_name, fallback='index.html', status_code=200):
        try:
            return render_template(template_name), status_code
        except TemplateNotFound:
            return render_template(fallback), status_code
    
    # Frontend routes
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/login')
    def login():
        return render_template('login.html')
    
    @app.route('/register')
    def register():
        return render_template('register.html')
    
    @app.route('/dashboard')
    def dashboard():
        return render_template('user_dashboard.html')
    
    @app.route('/documents')
    def documents():
        return render_template('documents.html')
    
    @app.route('/workflows')
    def workflows():
        return render_template('workflows.html')

    @app.route('/templates')
    def templates_page():
        return render_with_fallback('templates.html', fallback='workflows.html')

    @app.route('/shared')
    def shared_page():
        return render_with_fallback('shared.html', fallback='documents.html')

    @app.route('/shared/<token>')
    def shared_link_page(token):
        return render_with_fallback('shared_link.html', fallback='shared.html')

    @app.route('/categories')
    def categories_page():
        return render_with_fallback('categories.html', fallback='documents.html')

    @app.route('/tags')
    def tags_page():
        return render_with_fallback('tags.html', fallback='documents.html')

    @app.route('/trash')
    def trash_page():
        return render_with_fallback('trash.html', fallback='documents.html')

    @app.route('/profile')
    def profile_page():
        return render_with_fallback('profile.html', fallback='user_dashboard.html')

    @app.route('/team')
    def team_page():
        return render_with_fallback('team.html', fallback='user_dashboard.html')

    @app.route('/invite/<token>')
    def invite_page(token):
        return render_with_fallback('invite.html', fallback='login.html')

    @app.route('/settings')
    def settings_page():
        return render_with_fallback('settings.html', fallback='user_dashboard.html')

    @app.route('/documents/<int:doc_id>')
    def document_detail_page(doc_id):
        return render_with_fallback('document_detail.html', fallback='documents.html')

    @app.route('/workflows/<int:workflow_id>')
    def workflow_detail_page(workflow_id):
        return render_with_fallback('workflow_detail.html', fallback='workflows.html')
    
    @app.route('/features')
    def features():
        return render_template('features.html')
    
    @app.route('/solutions')
    def solutions():
        return render_template('solutions.html')
    
    @app.route('/pricing')
    def pricing():
        return render_template('pricing.html')
    
    @app.route('/contact')
    def contact():
        return render_template('contact.html')

    @app.route('/about')
    def about():
        return render_template('about.html')

    @app.route('/blog')
    def blog():
        return render_template('blog.html')

    @app.route('/careers')
    def careers():
        return render_template('careers.html')

    @app.route('/privacy')
    def privacy():
        return render_template('privacy.html')

    @app.route('/terms')
    def terms():
        return render_template('terms.html')

    @app.route('/security')
    def security():
        return render_template('security.html')

    @app.route('/compliance')
    def compliance():
        return render_template('compliance.html')
    
    @app.route('/demo')
    def demo():
        return render_template('demo.html')
    
    @app.route('/admin/dashboard')
    def admin_dashboard():
        return render_template('admin_dashboard.html')
    
    @app.route('/admin/users')
    def admin_users():
        return render_template('admin_users.html')
    
    @app.route('/admin/logs')
    def admin_logs():
        return render_template('admin_logs.html')
    
    @app.route('/admin/documents')
    def admin_documents():
        return render_with_fallback('admin_documents.html', fallback='admin_dashboard.html')
    
    # Serve CSS files from frontend/styles/
    @app.route('/styles/<path:filename>')
    def serve_styles(filename):
        response = send_from_directory('../frontend/styles', filename)
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        return response
    
    # Serve JS files from frontend/scripts/
    @app.route('/scripts/<path:filename>')
    def serve_scripts(filename):
        response = send_from_directory('../frontend/scripts', filename)
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        return response
    
    # Serve images or other static assets
    @app.route('/assets/<path:filename>')
    def serve_assets(filename):
        return send_from_directory('../frontend/assets', filename)
    
    # Context processor to add URL generation for static files
    @app.context_processor
    def utility_processor():
        def static_url_for(folder, filename):
            if folder == 'styles':
                return url_for('serve_styles', filename=filename)
            elif folder == 'scripts':
                return url_for('serve_scripts', filename=filename)
            elif folder == 'assets':
                return url_for('serve_assets', filename=filename)
            else:
                return url_for('static', filename=filename)
        return dict(static_url_for=static_url_for)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_with_fallback('404.html', fallback='index.html', status_code=404)
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_with_fallback('500.html', fallback='index.html', status_code=500)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
