from flask import Blueprint, request, jsonify, make_response, session, redirect
from flask_login import login_user, logout_user, login_required, current_user
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json
import hashlib
import os
import secrets
import re

from models import db, User, ActivityLog, TeamInvite
from config import Config

auth_bp = Blueprint('auth', __name__)

OAUTH_PROVIDERS = {'google', 'microsoft'}


def _safe_redirect_path(path):
    if isinstance(path, str) and path.startswith('/') and not path.startswith('//'):
        return path
    return '/dashboard'


def _oauth_redirect_uri(provider):
    return request.url_root.rstrip('/') + f'/api/auth/oauth/{provider}/callback'


def _exchange_oauth_code(token_url, payload):
    body = urlencode(payload).encode('utf-8')
    req = Request(
        token_url,
        data=body,
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        method='POST'
    )
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _fetch_user_info(userinfo_url, access_token):
    req = Request(
        userinfo_url,
        headers={'Authorization': f'Bearer {access_token}'},
        method='GET'
    )
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _oauth_error_redirect(message):
    return redirect(f"/login?oauth_error={message}")

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one digit"
    if not any(char.isupper() for char in password):
        return False, "Password must contain at least one uppercase letter"
    if not any(char.islower() for char in password):
        return False, "Password must contain at least one lowercase letter"
    return True, ""


def _get_invite_by_token(token):
    token_hash = hashlib.sha256((token or '').encode('utf-8')).hexdigest()
    return TeamInvite.query.filter_by(token_hash=token_hash).first()


def _invite_status(invite):
    if not invite:
        return 'invalid'
    if invite.revoked_at:
        return 'revoked'
    if invite.accepted_at:
        return 'accepted'
    if invite.expires_at <= datetime.utcnow():
        return 'expired'
    return 'pending'


def get_default_role_for_new_user(company_name):
    normalized_company = (company_name or '').strip()
    if not normalized_company:
        return 'user'
    has_company_user = User.query.filter(
        User.company.ilike(normalized_company),
        User.is_active == True
    ).count() > 0
    return 'user' if has_company_user else 'org_admin'


@auth_bp.route('/invite/<token>', methods=['GET'])
def get_invite_details(token):
    invite = _get_invite_by_token(token)
    status = _invite_status(invite)
    if status != 'pending':
        return jsonify({'error': 'Invite is not valid', 'status': status}), 400

    return jsonify({
        'email': invite.email,
        'role': invite.role,
        'company': invite.company,
        'organization_type': invite.organization_type,
        'expires_at': invite.expires_at.isoformat(),
        'status': status
    }), 200


@auth_bp.route('/invite/accept', methods=['POST'])
def accept_invite():
    try:
        data = request.get_json() or {}
        token = (data.get('token') or '').strip()
        name = (data.get('name') or '').strip()
        password = data.get('password') or ''
        if not token:
            return jsonify({'error': 'token is required'}), 400
        if not name:
            return jsonify({'error': 'name is required'}), 400

        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'error': message}), 400

        invite = _get_invite_by_token(token)
        status = _invite_status(invite)
        if status != 'pending':
            return jsonify({'error': 'Invite is not valid', 'status': status}), 400

        if User.query.filter(db.func.lower(User.email) == invite.email.lower()).first():
            return jsonify({'error': 'A user with this email already exists'}), 400

        user = User(
            email=invite.email,
            name=name,
            company=(invite.company or '').strip(),
            organization_type=(invite.organization_type or 'general').strip(),
            role=invite.role or 'user',
            plan=invite.plan or 'free',
            is_active=True
        )
        user.set_password(password)
        user.last_login = datetime.utcnow()
        db.session.add(user)
        db.session.flush()

        invite.accepted_at = datetime.utcnow()
        db.session.add(ActivityLog(
            user_id=user.id,
            action='invite_accepted',
            resource_type='team_invite',
            resource_id=invite.id,
            details=f'Invite accepted for {user.email}'
        ))
        db.session.commit()

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        login_user(user)

        response = jsonify({
            'message': 'Invite accepted',
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'role': user.role,
                'plan': user.plan
            }
        })
        response.set_cookie('access_token', access_token, httponly=True, secure=False, samesite='Lax')
        response.set_cookie('refresh_token', refresh_token, httponly=True, secure=False, samesite='Lax')
        return response, 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/oauth/<provider>/start', methods=['GET'])
def oauth_start(provider):
    provider = (provider or '').lower()
    if provider not in OAUTH_PROVIDERS:
        return jsonify({'error': 'Unsupported OAuth provider'}), 400

    next_path = _safe_redirect_path(request.args.get('next', '/dashboard'))
    state = secrets.token_urlsafe(24)
    session[f'oauth_state_{provider}'] = state
    session['oauth_next'] = next_path

    if provider == 'google':
        client_id = os.environ.get('GOOGLE_CLIENT_ID')
        if not client_id:
            return jsonify({'error': 'Google OAuth is not configured'}), 500

        params = {
            'client_id': client_id,
            'redirect_uri': _oauth_redirect_uri(provider),
            'response_type': 'code',
            'scope': 'openid email profile',
            'state': state,
            'access_type': 'offline',
            'prompt': 'select_account'
        }
        auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
        return redirect(auth_url)

    client_id = os.environ.get('MICROSOFT_CLIENT_ID')
    tenant_id = os.environ.get('MICROSOFT_TENANT_ID', 'common')
    if not client_id:
        return jsonify({'error': 'Microsoft OAuth is not configured'}), 500

    params = {
        'client_id': client_id,
        'redirect_uri': _oauth_redirect_uri(provider),
        'response_type': 'code',
        'scope': 'openid profile email User.Read',
        'state': state,
        'response_mode': 'query',
        'prompt': 'select_account'
    }
    auth_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/authorize?{urlencode(params)}"
    return redirect(auth_url)


@auth_bp.route('/oauth/<provider>/callback', methods=['GET'])
def oauth_callback(provider):
    provider = (provider or '').lower()
    if provider not in OAUTH_PROVIDERS:
        return _oauth_error_redirect('Unsupported provider')

    error = request.args.get('error')
    if error:
        return _oauth_error_redirect('Authentication was cancelled')

    sent_state = request.args.get('state')
    saved_state = session.pop(f'oauth_state_{provider}', None)
    if not sent_state or not saved_state or sent_state != saved_state:
        return _oauth_error_redirect('Invalid OAuth state')

    code = request.args.get('code')
    if not code:
        return _oauth_error_redirect('Missing authorization code')

    try:
        if provider == 'google':
            client_id = os.environ.get('GOOGLE_CLIENT_ID')
            client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')
            if not client_id or not client_secret:
                return _oauth_error_redirect('Google OAuth is not configured')

            token_data = _exchange_oauth_code(
                'https://oauth2.googleapis.com/token',
                {
                    'client_id': client_id,
                    'client_secret': client_secret,
                    'code': code,
                    'grant_type': 'authorization_code',
                    'redirect_uri': _oauth_redirect_uri(provider)
                }
            )
            access_token = token_data.get('access_token')
            if not access_token:
                return _oauth_error_redirect('Unable to get Google access token')

            userinfo = _fetch_user_info(
                'https://openidconnect.googleapis.com/v1/userinfo',
                access_token
            )
            email = (userinfo.get('email') or '').strip().lower()
            name = (userinfo.get('name') or '').strip() or 'Google User'

        else:
            tenant_id = os.environ.get('MICROSOFT_TENANT_ID', 'common')
            client_id = os.environ.get('MICROSOFT_CLIENT_ID')
            client_secret = os.environ.get('MICROSOFT_CLIENT_SECRET')
            if not client_id or not client_secret:
                return _oauth_error_redirect('Microsoft OAuth is not configured')

            token_data = _exchange_oauth_code(
                f'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token',
                {
                    'client_id': client_id,
                    'client_secret': client_secret,
                    'code': code,
                    'grant_type': 'authorization_code',
                    'redirect_uri': _oauth_redirect_uri(provider)
                }
            )
            access_token = token_data.get('access_token')
            if not access_token:
                return _oauth_error_redirect('Unable to get Microsoft access token')

            userinfo = _fetch_user_info('https://graph.microsoft.com/oidc/userinfo', access_token)
            email = (userinfo.get('email') or userinfo.get('preferred_username') or '').strip().lower()
            name = (userinfo.get('name') or '').strip() or 'Microsoft User'

        if not email:
            return _oauth_error_redirect('Unable to get your email address')

        user = User.query.filter_by(email=email).first()
        if user and not user.is_active:
            return _oauth_error_redirect('Account is deactivated')

        if not user:
            user = User(
                email=email,
                name=name,
                company='',
                organization_type='general',
                role='user',
                plan='free'
            )
            user.set_password(secrets.token_urlsafe(32))
            db.session.add(user)
            db.session.flush()

        user.last_login = datetime.utcnow()
        db.session.add(ActivityLog(
            user_id=user.id,
            action='user_login_social',
            resource_type='user',
            resource_id=user.id,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string,
            details=f'User logged in with {provider}'
        ))
        db.session.commit()

        app_access_token = create_access_token(identity=str(user.id))
        app_refresh_token = create_refresh_token(identity=str(user.id))
        login_user(user)

        next_path = _safe_redirect_path(session.pop('oauth_next', '/dashboard'))
        response = make_response(redirect(next_path))
        response.set_cookie('access_token', app_access_token, httponly=True, secure=False, samesite='Lax')
        response.set_cookie('refresh_token', app_refresh_token, httponly=True, secure=False, samesite='Lax')
        return response
    except (HTTPError, URLError, TimeoutError):
        db.session.rollback()
        return _oauth_error_redirect('OAuth request failed')
    except Exception:
        db.session.rollback()
        return _oauth_error_redirect('OAuth login failed')

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'name']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate email
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email address'}), 400
        
        # Validate password
        is_valid, message = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        org_type = data.get('organization_type', 'general')
        if org_type not in Config.ORGANIZATION_TYPES:
            return jsonify({'error': 'Invalid organization type'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user
        user = User(
            email=data['email'],
            name=data['name'],
            company=(data.get('company') or '').strip(),
            organization_type=org_type,
            role=get_default_role_for_new_user(data.get('company', '')),
            plan='free'
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        
        # Create activity log
        log = ActivityLog(
            user_id=user.id,
            action='user_registered',
            resource_type='user',
            resource_id=user.id,
            details=f'User {data["email"]} registered'
        )
        db.session.add(log)
        db.session.commit()
        
        # Create tokens
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        # Login user
        login_user(user)
        
        response = jsonify({
            'message': 'Registration successful',
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'organization_type': user.organization_type,
                'role': user.role,
                'plan': user.plan
            },
            'access_token': access_token
        })
        
        # Set cookies for frontend
        response.set_cookie('access_token', access_token, httponly=True, secure=False, samesite='Lax')
        response.set_cookie('refresh_token', refresh_token, httponly=True, secure=False, samesite='Lax')
        
        return response, 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'Account is deactivated'}), 403
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create activity log
        log = ActivityLog(
            user_id=user.id,
            action='user_login',
            resource_type='user',
            resource_id=user.id,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string,
            details=f'User logged in from {request.remote_addr}'
        )
        db.session.add(log)
        db.session.commit()
        
        # Create tokens
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        login_user(user)
        
        response = jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'organization_type': user.organization_type,
                'role': user.role,
                'plan': user.plan
            },
            'access_token': access_token
        })
        
        # Set cookies for frontend
        response.set_cookie('access_token', access_token, httponly=True, secure=False, samesite='Lax')
        response.set_cookie('refresh_token', refresh_token, httponly=True, secure=False, samesite='Lax')
        
        return response, 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    try:
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='user_logout',
            resource_type='user',
            resource_id=current_user.id,
            details='User logged out'
        )
        db.session.add(log)
        db.session.commit()
        
        logout_user()
        
        response = jsonify({'message': 'Logout successful'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    try:
        current_user_id = get_jwt_identity()
        access_token = create_access_token(identity=current_user_id)
        
        response = jsonify({'access_token': access_token})
        response.set_cookie('access_token', access_token, httponly=True, secure=False, samesite='Lax')
        
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 401

@auth_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    return jsonify({
        'id': current_user.id,
        'email': current_user.email,
        'name': current_user.name,
        'company': current_user.company,
        'organization_type': current_user.organization_type,
        'role': current_user.role,
        'plan': current_user.plan,
        'created_at': current_user.created_at.isoformat(),
        'last_login': current_user.last_login.isoformat() if current_user.last_login else None
    }), 200

@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    try:
        data = request.get_json()
        
        if 'name' in data:
            current_user.name = data['name']
        if 'company' in data:
            current_user.company = data['company']
        if 'organization_type' in data:
            if data['organization_type'] not in Config.ORGANIZATION_TYPES:
                return jsonify({'error': 'Invalid organization type'}), 400
            current_user.organization_type = data['organization_type']
        
        db.session.commit()
        
        return jsonify({'message': 'Profile updated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    try:
        data = request.get_json()
        
        if 'current_password' not in data or 'new_password' not in data:
            return jsonify({'error': 'Current and new passwords are required'}), 400
        
        if not current_user.check_password(data['current_password']):
            return jsonify({'error': 'Current password is incorrect'}), 400
        
        is_valid, message = validate_password(data['new_password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        current_user.set_password(data['new_password'])
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='password_changed',
            resource_type='user',
            resource_id=current_user.id,
            details='User changed password'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'name': current_user.name,
                'organization_type': current_user.organization_type,
                'role': current_user.role,
                'plan': current_user.plan
            }
        }), 200
    return jsonify({'authenticated': False}), 200

@auth_bp.route('/select-plan', methods=['POST'])
@login_required
def select_plan():
    try:
        data = request.get_json() or {}
        requested_plan = data.get('plan')
        if requested_plan not in Config.PLAN_LIMITS:
            return jsonify({'error': 'Invalid plan'}), 400

        # Prevent bypassing billing for paid plans.
        if requested_plan in ('pro', 'business') and current_user.plan != requested_plan:
            return jsonify({
                'error': 'Paid plans require payment via MoMo checkout',
                'next': '/pricing'
            }), 402

        current_user.plan = requested_plan
        log = ActivityLog(
            user_id=current_user.id,
            action='plan_selected',
            resource_type='subscription',
            resource_id=current_user.id,
            details=f'User selected {requested_plan} plan'
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({
            'message': 'Plan updated',
            'plan': current_user.plan,
            'note': 'Connect this endpoint to Stripe/webhooks in production.'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
