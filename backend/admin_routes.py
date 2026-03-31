from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from functools import wraps
import hashlib
import os
import secrets
import smtplib
from email.message import EmailMessage

from models import db, User, Document, ActivityLog, ContactMessage, TeamInvite

admin_bp = Blueprint('admin', __name__)


def _is_super_admin(user):
    return bool(user and user.role == 'super_admin')


def _is_org_admin(user):
    return bool(user and user.role in ('org_admin', 'admin'))


def _is_admin_user(user):
    return _is_super_admin(user) or _is_org_admin(user)


def _same_company(user_a, user_b):
    if not user_a or not user_b:
        return False
    return (user_a.company or '').strip().lower() == (user_b.company or '').strip().lower()


def require_admin(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not _is_admin_user(current_user):
            return jsonify({'error': 'Admin access required'}), 403
        return func(*args, **kwargs)
    return wrapper


def _scoped_user_query():
    query = User.query
    if _is_org_admin(current_user):
        query = query.filter(User.company == current_user.company)
    return query


def _scoped_activity_query():
    query = ActivityLog.query.join(User, ActivityLog.user_id == User.id).add_columns(User.name, User.email)
    if _is_org_admin(current_user):
        query = query.filter(User.company == current_user.company)
    return query


def _scoped_documents_query():
    query = Document.query.join(User, Document.user_id == User.id)
    if _is_org_admin(current_user):
        query = query.filter(User.company == current_user.company)
    return query


def _can_manage_user(target_user):
    if not target_user:
        return False
    if _is_super_admin(current_user):
        return True
    if not _is_org_admin(current_user):
        return False
    if target_user.id == current_user.id:
        return True
    if not _same_company(current_user, target_user):
        return False
    if target_user.role == 'super_admin':
        return False
    return True


def _sanitize_role_input(requested_role):
    role = (requested_role or '').strip().lower()
    if _is_super_admin(current_user):
        if role in ('user', 'org_admin', 'super_admin'):
            return role
        return None
    if _is_org_admin(current_user):
        if role == 'admin':
            return 'org_admin'
        if role in ('user', 'org_admin'):
            return role
    return None


def _send_admin_reply_email(to_email, to_name, original_subject, reply_body):
    smtp_host = os.environ.get('DOCHUB_SMTP_HOST', '').strip()
    smtp_user = os.environ.get('DOCHUB_SMTP_USER', '').strip()
    smtp_password = os.environ.get('DOCHUB_SMTP_PASSWORD', '')
    smtp_from = os.environ.get('DOCHUB_SMTP_FROM', smtp_user).strip()
    smtp_port = int(os.environ.get('DOCHUB_SMTP_PORT', '587'))
    use_tls = os.environ.get('DOCHUB_SMTP_USE_TLS', 'true').strip().lower() in ('1', 'true', 'yes', 'on')

    if not smtp_host or not smtp_from:
        raise ValueError('SMTP is not configured. Set DOCHUB_SMTP_HOST and DOCHUB_SMTP_FROM.')

    msg = EmailMessage()
    msg['From'] = smtp_from
    msg['To'] = to_email
    msg['Subject'] = f"Re: {original_subject}"
    greeting_name = (to_name or '').strip() or 'there'
    msg.set_content(f"Hi {greeting_name},\n\n{reply_body}\n\nRegards,\nDocHub Support Team")

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        if use_tls:
            server.starttls()
        if smtp_user:
            server.login(smtp_user, smtp_password)
        server.send_message(msg)


def _is_smtp_configured():
    smtp_host = os.environ.get('DOCHUB_SMTP_HOST', '').strip()
    smtp_from = os.environ.get('DOCHUB_SMTP_FROM', '').strip()
    smtp_user = os.environ.get('DOCHUB_SMTP_USER', '').strip()
    return bool(smtp_host and (smtp_from or smtp_user))


def _invite_expiry_hours():
    raw = os.environ.get('DOCHUB_INVITE_EXPIRY_HOURS', '72').strip()
    try:
        hours = int(raw)
    except ValueError:
        hours = 72
    return min(max(hours, 1), 24 * 14)


def _invite_link(token):
    return f"{request.url_root.rstrip('/')}/invite/{token}"


def _send_team_invite_email(to_email, inviter_name, role, invite_url, expires_at):
    smtp_host = os.environ.get('DOCHUB_SMTP_HOST', '').strip()
    smtp_user = os.environ.get('DOCHUB_SMTP_USER', '').strip()
    smtp_password = os.environ.get('DOCHUB_SMTP_PASSWORD', '')
    smtp_from = os.environ.get('DOCHUB_SMTP_FROM', smtp_user).strip()
    smtp_port = int(os.environ.get('DOCHUB_SMTP_PORT', '587'))
    use_tls = os.environ.get('DOCHUB_SMTP_USE_TLS', 'true').strip().lower() in ('1', 'true', 'yes', 'on')

    if not smtp_host or not smtp_from:
        raise ValueError('SMTP is not configured. Set DOCHUB_SMTP_HOST and DOCHUB_SMTP_FROM.')

    msg = EmailMessage()
    msg['From'] = smtp_from
    msg['To'] = to_email
    msg['Subject'] = f"You're invited to DocHub"
    msg.set_content(
        f"Hello,\n\n"
        f"{inviter_name} invited you to join DocHub as {role}.\n"
        f"Use this secure link to accept your invite and set your password:\n\n"
        f"{invite_url}\n\n"
        f"This link expires on {expires_at.strftime('%Y-%m-%d %H:%M UTC')}.\n\n"
        f"If you did not expect this invite, you can ignore this email."
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        if use_tls:
            server.starttls()
        if smtp_user:
            server.login(smtp_user, smtp_password)
        server.send_message(msg)


@admin_bp.route('/stats', methods=['GET'])
@login_required
@require_admin
def get_admin_stats():
    try:
        user_query = User.query.filter(User.is_active == True)
        documents_query = Document.query.filter(Document.status == 'active')
        if _is_org_admin(current_user):
            user_query = user_query.filter(User.company == current_user.company)
            documents_query = documents_query.join(User, Document.user_id == User.id).filter(
                User.company == current_user.company
            )

        total_users = user_query.count()
        total_documents = documents_query.count()
        storage_query = db.session.query(db.func.sum(Document.file_size)).filter(Document.status == 'active')
        if _is_org_admin(current_user):
            storage_query = storage_query.join(User, Document.user_id == User.id).filter(
                User.company == current_user.company
            )
        total_storage = storage_query.scalar() or 0
        total_storage_gb = round(total_storage / (1024 * 1024 * 1024), 2)

        active_threshold = datetime.utcnow() - timedelta(hours=24)
        active_users_query = User.query.filter(User.last_login >= active_threshold, User.is_active == True)
        if _is_org_admin(current_user):
            active_users_query = active_users_query.filter(User.company == current_user.company)
        active_users = active_users_query.count()

        signup_threshold = datetime.utcnow() - timedelta(days=7)
        recent_signups_query = User.query.filter(User.created_at >= signup_threshold, User.is_active == True)
        if _is_org_admin(current_user):
            recent_signups_query = recent_signups_query.filter(User.company == current_user.company)
        recent_signups = recent_signups_query.count()

        doc_threshold = datetime.utcnow() - timedelta(hours=24)
        recent_docs_query = Document.query.filter(Document.created_at >= doc_threshold, Document.status == 'active')
        if _is_org_admin(current_user):
            recent_docs_query = recent_docs_query.join(User, Document.user_id == User.id).filter(
                User.company == current_user.company
            )
        recent_documents = recent_docs_query.count()

        return jsonify({
            'total_users': total_users,
            'total_documents': total_documents,
            'total_storage_gb': total_storage_gb,
            'active_users': active_users,
            'recent_signups': recent_signups,
            'recent_documents': recent_documents
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/activity', methods=['GET'])
@login_required
@require_admin
def get_admin_activity():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)

        activity = _scoped_activity_query().order_by(ActivityLog.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return jsonify({
            'activity': [{
                'id': log.ActivityLog.id,
                'user_id': log.ActivityLog.user_id,
                'user_name': log.name,
                'user_email': log.email,
                'action': log.ActivityLog.action,
                'resource_type': log.ActivityLog.resource_type,
                'resource_id': log.ActivityLog.resource_id,
                'details': log.ActivityLog.details,
                'ip_address': log.ActivityLog.ip_address,
                'created_at': log.ActivityLog.created_at.isoformat()
            } for log in activity.items],
            'total': activity.total,
            'pages': activity.pages,
            'page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/contact-messages', methods=['GET'])
@login_required
@require_admin
def get_contact_messages():
    try:
        if not _is_super_admin(current_user):
            return jsonify({'error': 'Super admin access required'}), 403

        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        pagination = ContactMessage.query.order_by(ContactMessage.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return jsonify({
            'messages': [{
                'id': row.id,
                'name': row.name,
                'email': row.email,
                'company': row.company,
                'subject': row.subject,
                'message': row.message,
                'is_replied': bool(row.is_replied),
                'replied_at': row.replied_at.isoformat() if row.replied_at else None,
                'reply_message': row.reply_message,
                'created_at': row.created_at.isoformat()
            } for row in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/contact-messages/<int:message_id>/reply', methods=['POST'])
@login_required
@require_admin
def reply_contact_message(message_id):
    try:
        if not _is_super_admin(current_user):
            return jsonify({'error': 'Super admin access required'}), 403

        row = ContactMessage.query.get_or_404(message_id)
        data = request.get_json() or {}
        reply_body = (data.get('reply_message') or '').strip()
        if not reply_body:
            return jsonify({'error': 'reply_message is required'}), 400

        email_sent = False
        email_error = None
        if _is_smtp_configured():
            try:
                _send_admin_reply_email(
                    to_email=row.email,
                    to_name=row.name,
                    original_subject=row.subject,
                    reply_body=reply_body
                )
                email_sent = True
            except Exception as e:
                email_error = str(e)
        else:
            email_error = 'SMTP not configured. Reply was saved but no email was sent.'

        row.is_replied = True
        row.replied_at = datetime.utcnow()
        row.reply_message = reply_body
        row.replied_by_user_id = current_user.id
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_replied_contact_message',
            resource_type='contact_message',
            resource_id=row.id,
            details=f'Admin {current_user.email} replied to contact message from {row.email} (email_sent={email_sent})'
        ))
        db.session.commit()
        if email_sent:
            return jsonify({'message': 'Reply sent successfully', 'email_sent': True}), 200
        return jsonify({
            'message': 'Reply saved, but email was not sent.',
            'email_sent': False,
            'email_error': email_error
        }), 200
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users', methods=['GET'])
@login_required
@require_admin
def get_admin_users():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search')

        query = _scoped_user_query()
        if search:
            query = query.filter(
                (User.name.ilike(f'%{search}%')) |
                (User.email.ilike(f'%{search}%')) |
                (User.company.ilike(f'%{search}%'))
            )

        pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
        users = pagination.items

        user_data = []
        for user in users:
            doc_count = Document.query.filter_by(user_id=user.id, status='active').count()
            storage_used = db.session.query(db.func.sum(Document.file_size)).filter_by(
                user_id=user.id, status='active'
            ).scalar() or 0
            user_data.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'company': user.company,
                'role': user.role,
                'plan': user.plan,
                'is_active': user.is_active,
                'document_count': doc_count,
                'storage_used': storage_used,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            })

        return jsonify({
            'users': user_data,
            'total': pagination.total,
            'pages': pagination.pages,
            'page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@login_required
@require_admin
def get_admin_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        if not _can_manage_user(user):
            return jsonify({'error': 'Unauthorized'}), 403

        doc_count = Document.query.filter_by(user_id=user.id, status='active').count()
        storage_used = db.session.query(db.func.sum(Document.file_size)).filter_by(
            user_id=user.id, status='active'
        ).scalar() or 0
        return jsonify({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'company': user.company,
            'role': user.role,
            'plan': user.plan,
            'is_active': user.is_active,
            'document_count': doc_count,
            'storage_used': storage_used,
            'created_at': user.created_at.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@login_required
@require_admin
def update_admin_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        if not _can_manage_user(user):
            return jsonify({'error': 'Unauthorized'}), 403

        data = request.get_json() or {}
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            user.email = data['email']
        if _is_super_admin(current_user) and 'company' in data:
            user.company = data['company']
        if 'role' in data:
            role = _sanitize_role_input(data['role'])
            if not role:
                return jsonify({'error': 'Invalid role for your permissions'}), 400
            user.role = role
        if 'plan' in data:
            if _is_org_admin(current_user):
                return jsonify({'error': 'Organization admins cannot change plan'}), 403
            user.plan = data['plan']
        if 'is_active' in data:
            if user.id == current_user.id and not bool(data['is_active']):
                return jsonify({'error': 'Cannot deactivate your own account'}), 400
            user.is_active = bool(data['is_active'])

        db.session.commit()
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_updated_user',
            resource_type='user',
            resource_id=user.id,
            details=f'Admin {current_user.email} updated user {user.email}'
        ))
        db.session.commit()
        return jsonify({'message': 'User updated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@login_required
@require_admin
def delete_admin_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        if not _can_manage_user(user):
            return jsonify({'error': 'Unauthorized'}), 403
        if user.id == current_user.id:
            return jsonify({'error': 'Cannot delete your own account'}), 400

        user.is_active = False
        user.email = f"deleted_{user.id}_{user.email}"
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_deleted_user',
            resource_type='user',
            resource_id=user.id,
            details=f'Admin {current_user.email} deleted user {user.email}'
        ))
        db.session.commit()
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/bulk-activate', methods=['POST'])
@login_required
@require_admin
def bulk_activate_users():
    try:
        data = request.get_json() or {}
        user_ids = data.get('user_ids', [])
        if not user_ids:
            return jsonify({'error': 'No users selected'}), 400

        users = _scoped_user_query().filter(User.id.in_(user_ids)).all()
        for user in users:
            if _can_manage_user(user):
                user.is_active = True
        db.session.commit()
        return jsonify({'message': 'Users activated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/bulk-deactivate', methods=['POST'])
@login_required
@require_admin
def bulk_deactivate_users():
    try:
        data = request.get_json() or {}
        user_ids = data.get('user_ids', [])
        if not user_ids:
            return jsonify({'error': 'No users selected'}), 400
        if current_user.id in user_ids:
            return jsonify({'error': 'Cannot deactivate your own account'}), 400

        users = _scoped_user_query().filter(User.id.in_(user_ids)).all()
        for user in users:
            if _can_manage_user(user):
                user.is_active = False
        db.session.commit()
        return jsonify({'message': 'Users deactivated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/create', methods=['POST'])
@login_required
@require_admin
def create_admin_user():
    try:
        data = request.get_json() or {}
        required = ['email', 'name', 'password']
        for field in required:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400

        requested_role = _sanitize_role_input(data.get('role', 'user'))
        if not requested_role:
            return jsonify({'error': 'Invalid role for your permissions'}), 400

        company = data.get('company', current_user.company) if _is_super_admin(current_user) else current_user.company
        plan = data.get('plan', 'free') if _is_super_admin(current_user) else current_user.plan
        user = User(
            email=data['email'],
            name=data['name'],
            company=company,
            organization_type=data.get('organization_type', current_user.organization_type or 'general'),
            role=requested_role,
            plan=plan,
            is_active=True
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.flush()

        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_created_user',
            resource_type='user',
            resource_id=user.id,
            details=f'Admin {current_user.email} created user {user.email}'
        ))
        db.session.commit()
        return jsonify({
            'message': 'User created successfully',
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'role': user.role,
                'plan': user.plan
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/invitations', methods=['GET'])
@login_required
@require_admin
def list_team_invitations():
    try:
        query = TeamInvite.query
        if _is_org_admin(current_user):
            query = query.filter(TeamInvite.company == current_user.company)

        invites = query.order_by(TeamInvite.created_at.desc()).limit(200).all()
        payload = []
        now = datetime.utcnow()
        for invite in invites:
            if invite.revoked_at:
                status = 'revoked'
            elif invite.accepted_at:
                status = 'accepted'
            elif invite.expires_at <= now:
                status = 'expired'
            else:
                status = 'pending'

            payload.append({
                'id': invite.id,
                'email': invite.email,
                'role': invite.role,
                'plan': invite.plan,
                'company': invite.company,
                'organization_type': invite.organization_type,
                'invited_by_user_id': invite.invited_by_user_id,
                'status': status,
                'expires_at': invite.expires_at.isoformat(),
                'accepted_at': invite.accepted_at.isoformat() if invite.accepted_at else None,
                'revoked_at': invite.revoked_at.isoformat() if invite.revoked_at else None,
                'created_at': invite.created_at.isoformat()
            })

        return jsonify({'invitations': payload}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/invitations', methods=['POST'])
@login_required
@require_admin
def create_team_invitation():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        requested_role = data.get('role', 'user')
        if not email:
            return jsonify({'error': 'email is required'}), 400

        if User.query.filter(db.func.lower(User.email) == email).first():
            return jsonify({'error': 'A user with this email already exists'}), 400

        role = _sanitize_role_input(requested_role)
        if not role:
            return jsonify({'error': 'Invalid role for your permissions'}), 400

        if _is_org_admin(current_user):
            company = current_user.company
            organization_type = current_user.organization_type or 'general'
            plan = current_user.plan
        else:
            company = (data.get('company') or current_user.company or '').strip()
            organization_type = (data.get('organization_type') or current_user.organization_type or 'general').strip()
            plan = (data.get('plan') or 'free').strip().lower()

        if plan not in ('free', 'pro', 'business'):
            return jsonify({'error': 'Invalid plan'}), 400

        # Revoke existing pending invites for same email and company.
        pending = TeamInvite.query.filter(
            db.func.lower(TeamInvite.email) == email,
            TeamInvite.company == company,
            TeamInvite.accepted_at.is_(None),
            TeamInvite.revoked_at.is_(None),
            TeamInvite.expires_at > datetime.utcnow()
        ).all()
        for invite in pending:
            invite.revoked_at = datetime.utcnow()

        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
        expires_at = datetime.utcnow() + timedelta(hours=_invite_expiry_hours())
        invite = TeamInvite(
            email=email,
            role=role,
            plan=plan,
            company=company,
            organization_type=organization_type,
            token_hash=token_hash,
            invited_by_user_id=current_user.id,
            expires_at=expires_at
        )
        db.session.add(invite)
        db.session.flush()

        invite_url = _invite_link(token)
        email_sent = False
        email_error = None
        if _is_smtp_configured():
            try:
                _send_team_invite_email(
                    to_email=email,
                    inviter_name=current_user.name or current_user.email,
                    role=role,
                    invite_url=invite_url,
                    expires_at=expires_at
                )
                email_sent = True
            except Exception as e:
                email_error = str(e)
        else:
            email_error = 'SMTP not configured. Share invite URL manually.'

        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_invited_user',
            resource_type='team_invite',
            resource_id=invite.id,
            details=f'Admin {current_user.email} invited {email} as {role} (email_sent={email_sent})'
        ))
        db.session.commit()

        response = {
            'message': 'Invitation created',
            'invitation': {
                'id': invite.id,
                'email': invite.email,
                'role': invite.role,
                'status': 'pending',
                'expires_at': invite.expires_at.isoformat(),
                'invite_url': invite_url
            },
            'email_sent': email_sent
        }
        if email_error:
            response['email_error'] = email_error
        return jsonify(response), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/invitations/<int:invite_id>', methods=['DELETE'])
@login_required
@require_admin
def revoke_team_invitation(invite_id):
    try:
        invite = TeamInvite.query.get_or_404(invite_id)
        if _is_org_admin(current_user):
            if (invite.company or '').strip().lower() != (current_user.company or '').strip().lower():
                return jsonify({'error': 'Unauthorized'}), 403
        if invite.accepted_at:
            return jsonify({'error': 'Cannot revoke an accepted invite'}), 400
        if invite.revoked_at:
            return jsonify({'message': 'Invite already revoked'}), 200

        invite.revoked_at = datetime.utcnow()
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_revoked_invite',
            resource_type='team_invite',
            resource_id=invite.id,
            details=f'Admin {current_user.email} revoked invite {invite.email}'
        ))
        db.session.commit()
        return jsonify({'message': 'Invite revoked'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@login_required
@require_admin
def update_admin_user_status(user_id):
    try:
        user = User.query.get_or_404(user_id)
        if not _can_manage_user(user):
            return jsonify({'error': 'Unauthorized'}), 403
        data = request.get_json() or {}
        if 'is_active' not in data:
            return jsonify({'error': 'is_active is required'}), 400
        if user.id == current_user.id and not data['is_active']:
            return jsonify({'error': 'Cannot deactivate your own account'}), 400
        user.is_active = bool(data['is_active'])
        db.session.commit()
        return jsonify({'message': 'User status updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/bulk-delete', methods=['POST'])
@login_required
@require_admin
def bulk_delete_users():
    try:
        data = request.get_json() or {}
        user_ids = data.get('user_ids', [])
        if not user_ids:
            return jsonify({'error': 'No users selected'}), 400
        if current_user.id in user_ids:
            return jsonify({'error': 'Cannot delete your own account'}), 400

        users = _scoped_user_query().filter(User.id.in_(user_ids)).all()
        for user in users:
            if _can_manage_user(user):
                user.is_active = False
                user.email = f"deleted_{user.id}_{user.email}"
        db.session.commit()
        return jsonify({'message': 'Users deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/search', methods=['GET'])
@login_required
@require_admin
def search_admin_users():
    try:
        q = request.args.get('q', '')
        query = _scoped_user_query()
        if q:
            query = query.filter(
                (User.name.ilike(f'%{q}%')) |
                (User.email.ilike(f'%{q}%')) |
                (User.company.ilike(f'%{q}%'))
            )
        users = query.order_by(User.created_at.desc()).limit(100).all()
        data = []
        for user in users:
            doc_count = Document.query.filter_by(user_id=user.id, status='active').count()
            storage_used = db.session.query(db.func.sum(Document.file_size)).filter_by(
                user_id=user.id, status='active'
            ).scalar() or 0
            data.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'company': user.company,
                'role': user.role,
                'plan': user.plan,
                'is_active': user.is_active,
                'document_count': doc_count,
                'storage_used': storage_used,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            })
        return jsonify({'users': data}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/contact-messages/<int:message_id>', methods=['DELETE'])
@login_required
@require_admin
def delete_contact_message(message_id):
    try:
        if not _is_super_admin(current_user):
            return jsonify({'error': 'Super admin access required'}), 403

        row = ContactMessage.query.get_or_404(message_id)
        db.session.delete(row)
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='admin_deleted_contact_message',
            resource_type='contact_message',
            resource_id=message_id,
            details=f'Admin {current_user.email} deleted contact message from {row.email}'
        ))
        db.session.commit()
        return jsonify({'message': 'Contact message deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/documents', methods=['GET'])
@login_required
@require_admin
def get_admin_documents():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 25, type=int)
        search = request.args.get('search', '')
        status = request.args.get('status')

        query = _scoped_documents_query()
        if status:
            query = query.filter(Document.status == status)
        if search:
            query = query.filter(
                (Document.title.ilike(f'%{search}%')) |
                (Document.original_filename.ilike(f'%{search}%')) |
                (User.email.ilike(f'%{search}%')) |
                (User.name.ilike(f'%{search}%'))
            )
        pagination = query.order_by(Document.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        docs = [{
            'id': d.id,
            'title': d.title,
            'original_filename': d.original_filename,
            'file_type': d.file_type,
            'file_size': d.file_size,
            'status': d.status,
            'owner_name': d.owner.name if d.owner else None,
            'owner_email': d.owner.email if d.owner else None,
            'created_at': d.created_at.isoformat(),
            'updated_at': d.updated_at.isoformat()
        } for d in pagination.items]
        return jsonify({
            'documents': docs,
            'total': pagination.total,
            'pages': pagination.pages,
            'page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/documents/<int:document_id>', methods=['PUT'])
@login_required
@require_admin
def update_admin_document(document_id):
    try:
        document = Document.query.get_or_404(document_id)
        if _is_org_admin(current_user):
            owner = User.query.get(document.user_id)
            if not owner or not _same_company(current_user, owner):
                return jsonify({'error': 'Unauthorized'}), 403

        data = request.get_json() or {}
        if 'status' in data:
            document.status = data['status']
        if 'category' in data:
            document.category = data['category']
        db.session.commit()
        return jsonify({'message': 'Document updated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
