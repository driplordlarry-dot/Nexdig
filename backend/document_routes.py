from flask import Blueprint, request, jsonify, send_file, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime, timedelta
import json

from models import db, Document, DocumentShare, ActivityLog, Tag, Workflow, WorkflowInstance
from config import Config

document_bp = Blueprint('document', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def generate_share_token():
    return str(uuid.uuid4())

def get_plan_limits(user):
    return Config.PLAN_LIMITS.get(user.plan, Config.PLAN_LIMITS['free'])

@document_bp.route('/upload', methods=['POST'])
@login_required
def upload_document():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            limits = get_plan_limits(current_user)
            active_docs_count = Document.query.filter_by(
                user_id=current_user.id,
                status='active'
            ).count()
            if limits['max_documents'] is not None and active_docs_count >= limits['max_documents']:
                return jsonify({
                    'error': 'Document limit reached for your plan',
                    'plan': current_user.plan
                }), 403

            # Generate unique filename
            original_filename = secure_filename(file.filename)
            file_ext = original_filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}.{file_ext}"
            
            # Create upload directory if it doesn't exist
            upload_dir = os.path.join(current_app.root_path, '..', Config.UPLOAD_FOLDER)
            os.makedirs(upload_dir, exist_ok=True)
            
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            # Get file size
            file_size = os.path.getsize(file_path)
            current_total_size = db.session.query(db.func.sum(Document.file_size)).filter(
                Document.user_id == current_user.id,
                Document.status == 'active'
            ).scalar() or 0
            new_total_size = current_total_size + file_size
            max_storage_mb = limits['max_storage_mb']
            if max_storage_mb is not None and new_total_size > (max_storage_mb * 1024 * 1024):
                os.remove(file_path)
                return jsonify({
                    'error': 'Storage limit reached for your plan',
                    'plan': current_user.plan
                }), 403
            
            # Create document record
            document = Document(
                filename=unique_filename,
                original_filename=original_filename,
                file_type=file_ext,
                file_size=file_size,
                file_path=file_path,
                title=request.form.get('title') or original_filename.rsplit('.', 1)[0],
                description=request.form.get('description', ''),
                tags=request.form.get('tags', ''),
                category=request.form.get('category', 'uncategorized'),
                user_id=current_user.id
            )
            
            db.session.add(document)
            
            # Create activity log
            log = ActivityLog(
                user_id=current_user.id,
                action='document_uploaded',
                resource_type='document',
                resource_id=document.id,
                details=f'Uploaded {original_filename}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': 'File uploaded successfully',
                'document': {
                    'id': document.id,
                    'filename': original_filename,
                    'title': document.title,
                    'file_type': document.file_type,
                    'file_size': file_size,
                    'created_at': document.created_at.isoformat()
                }
            }), 201
        
        return jsonify({'error': 'File type not allowed'}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('', methods=['GET'])
@document_bp.route('/', methods=['GET'])
@document_bp.route('/documents', methods=['GET'])
@login_required
def get_documents():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        category = request.args.get('category')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'created_at')
        sort_order = request.args.get('sort_order', 'desc')
        
        # Build query
        query = Document.query.filter_by(user_id=current_user.id, status='active')
        
        if category and category != 'all':
            query = query.filter_by(category=category)
        
        if search:
            query = query.filter(
                (Document.title.ilike(f'%{search}%')) |
                (Document.description.ilike(f'%{search}%')) |
                (Document.tags.ilike(f'%{search}%')) |
                (Document.original_filename.ilike(f'%{search}%'))
            )
        
        # Apply sorting
        if sort_by == 'name':
            sort_column = Document.original_filename
        elif sort_by == 'size':
            sort_column = Document.file_size
        elif sort_by == 'modified':
            sort_column = Document.updated_at
        else:  # created_at
            sort_column = Document.created_at
        
        if sort_order == 'asc':
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())
        
        # Pagination
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        documents = pagination.items
        
        return jsonify({
            'documents': [{
                'id': doc.id,
                'title': doc.title,
                'original_filename': doc.original_filename,
                'file_type': doc.file_type,
                'file_size': doc.file_size,
                'category': doc.category,
                'tags': doc.tags.split(',') if doc.tags else [],
                'description': doc.description,
                'created_at': doc.created_at.isoformat(),
                'updated_at': doc.updated_at.isoformat(),
                'access_count': doc.access_count
            } for doc in documents],
            'total': pagination.total,
            'pages': pagination.pages,
            'page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>', methods=['GET'])
@document_bp.route('/documents/<int:doc_id>', methods=['GET'])
@login_required
def get_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        
        # Check permission
        if document.user_id != current_user.id:
            # Check if shared
            share = DocumentShare.query.filter_by(
                document_id=doc_id,
                shared_with_id=current_user.id
            ).first()
            if not share:
                return jsonify({'error': 'Unauthorized'}), 403
        
        # Update access count and timestamp
        document.access_count += 1
        document.last_accessed = datetime.utcnow()
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='document_viewed',
            resource_type='document',
            resource_id=document.id,
            details=f'Viewed {document.original_filename}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'id': document.id,
            'title': document.title,
            'original_filename': document.original_filename,
            'file_type': document.file_type,
            'file_size': document.file_size,
            'category': document.category,
            'tags': document.tags.split(',') if document.tags else [],
            'description': document.description,
            'version': document.version,
            'created_at': document.created_at.isoformat(),
            'updated_at': document.updated_at.isoformat(),
            'access_count': document.access_count
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>', methods=['PUT'])
@document_bp.route('/documents/<int:doc_id>', methods=['PUT'])
@login_required
def update_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        if 'title' in data:
            document.title = data['title']
        if 'description' in data:
            document.description = data['description']
        if 'tags' in data:
            document.tags = ','.join(data['tags']) if isinstance(data['tags'], list) else data['tags']
        if 'category' in data:
            document.category = data['category']
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='document_updated',
            resource_type='document',
            resource_id=document.id,
            details=f'Updated {document.original_filename}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Document updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>', methods=['DELETE'])
@document_bp.route('/documents/<int:doc_id>', methods=['DELETE'])
@login_required
def delete_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Soft delete
        document.status = 'deleted'
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='document_deleted',
            resource_type='document',
            resource_id=document.id,
            details=f'Deleted {document.original_filename}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Document deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>/download', methods=['GET'])
@document_bp.route('/documents/<int:doc_id>/download', methods=['GET'])
@login_required
def download_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        
        if document.user_id != current_user.id:
            # Check if shared with download permission
            share = DocumentShare.query.filter_by(
                document_id=doc_id,
                shared_with_id=current_user.id,
                permission='edit'
            ).first()
            if not share:
                return jsonify({'error': 'Unauthorized'}), 403
        
        # Update access count
        document.access_count += 1
        document.last_accessed = datetime.utcnow()
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='document_downloaded',
            resource_type='document',
            resource_id=document.id,
            details=f'Downloaded {document.original_filename}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return send_file(
            document.file_path,
            as_attachment=True,
            download_name=document.original_filename
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/share', methods=['POST'])
@login_required
def share_document():
    try:
        data = request.get_json()
        
        required_fields = ['document_id', 'permission']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        document = Document.query.get_or_404(data['document_id'])
        
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Generate share token
        share_token = generate_share_token()
        
        # Set expiration (default 7 days)
        expires_at = None
        if data.get('expiry_days'):
            expires_at = datetime.utcnow() + timedelta(days=data['expiry_days'])
        
        share = DocumentShare(
            document_id=document.id,
            shared_with_email=data.get('shared_with_email'),
            permission=data['permission'],
            share_token=share_token,
            expires_at=expires_at,
            created_by_id=current_user.id
        )
        
        db.session.add(share)
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='document_shared',
            resource_type='document',
            resource_id=document.id,
            details=f'Shared {document.original_filename} with {data.get("shared_with_email", "unknown")}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        share_url = f"{request.host_url}shared/{share_token}"
        
        return jsonify({
            'message': 'Document shared successfully',
            'share_token': share_token,
            'share_url': share_url
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@document_bp.route('/shared/<token>', methods=['GET'])
def get_shared_document(token):
    try:
        share = DocumentShare.query.filter_by(share_token=token).first_or_404()
        
        if share.expires_at and share.expires_at < datetime.utcnow():
            return jsonify({'error': 'Share link has expired'}), 410
        
        document = share.document
        
        # Update access count
        document.access_count += 1
        document.last_accessed = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'document': {
                'id': document.id,
                'title': document.title,
                'original_filename': document.original_filename,
                'file_type': document.file_type,
                'file_size': document.file_size,
                'description': document.description,
                'shared_by': share.created_by.name if share.created_by else 'Unknown',
                'permission': share.permission,
                'expires_at': share.expires_at.isoformat() if share.expires_at else None,
                'preview_url': f'/api/documents/shared/{token}/view',
                'download_url': f'/api/documents/shared/{token}/download'
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/categories', methods=['GET'])
@login_required
def get_categories():
    try:
        categories = db.session.query(Document.category).filter(
            Document.user_id == current_user.id,
            Document.status == 'active',
            Document.category.isnot(None),
            Document.category != ''
        ).distinct().all()
        
        return jsonify({
            'categories': [cat[0] for cat in categories]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    try:
        # Total documents
        total_docs = Document.query.filter_by(
            user_id=current_user.id,
            status='active'
        ).count()
        
        # Total size
        total_size = db.session.query(db.func.sum(Document.file_size)).filter(
            Document.user_id == current_user.id,
            Document.status == 'active'
        ).scalar() or 0
        
        # Recent documents
        recent_docs = Document.query.filter_by(
            user_id=current_user.id,
            status='active'
        ).order_by(Document.created_at.desc()).limit(5).all()
        
        # Shared documents count
        shared_count = DocumentShare.query.join(Document).filter(
            Document.user_id == current_user.id
        ).count()
        active_workflows = WorkflowInstance.query.join(Workflow).filter(
            Workflow.user_id == current_user.id,
            WorkflowInstance.status.in_(['pending', 'in_progress'])
        ).count()
        limits = get_plan_limits(current_user)
        docs_limit = limits['max_documents']
        storage_limit_mb = limits['max_storage_mb']
        estimated_pages_per_doc = 3
        estimated_pages_preserved = total_docs * estimated_pages_per_doc

        return jsonify({
            'total_documents': total_docs,
            'total_size': total_size,
            'storage_used_mb': round(total_size / (1024 * 1024), 2),
            'shared_documents': shared_count,
            'active_workflows': active_workflows,
            'plan_limits': {
                'documents': docs_limit,
                'storage_mb': storage_limit_mb,
                'workflows': limits['max_workflows']
            },
            'usage': {
                'documents_percent': round((total_docs / docs_limit) * 100, 2) if docs_limit else None,
                'storage_percent': round(((total_size / (1024 * 1024)) / storage_limit_mb) * 100, 2) if storage_limit_mb else None
            },
            'impact': {
                'estimated_pages_digitized': estimated_pages_preserved,
                'estimated_trees_preserved': round(estimated_pages_preserved / 8333, 3)
            },
            'recent_documents': [{
                'id': doc.id,
                'title': doc.title,
                'file_type': doc.file_type,
                'created_at': doc.created_at.isoformat()
            } for doc in recent_docs]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/tags', methods=['GET'])
@login_required
def get_tags():
    try:
        tags = db.session.query(Document.tags).filter(
            Document.user_id == current_user.id,
            Document.status == 'active',
            Document.tags.isnot(None),
            Document.tags != ''
        ).distinct().all()
        
        all_tags = []
        for tag_string in tags:
            if tag_string[0]:
                all_tags.extend(tag_string[0].split(','))
        
        # Remove duplicates and empty strings
        unique_tags = list(set([tag.strip() for tag in all_tags if tag.strip()]))
        
        return jsonify({
            'tags': unique_tags
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/activity', methods=['GET'])
@login_required
def get_activity():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        # Get user's activity
        activity = ActivityLog.query.filter_by(user_id=current_user.id)\
            .order_by(ActivityLog.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'activity': [{
                'id': log.id,
                'action': log.action,
                'resource_type': log.resource_type,
                'resource_id': log.resource_id,
                'details': log.details,
                'created_at': log.created_at.isoformat()
            } for log in activity.items],
            'total': activity.total,
            'pages': activity.pages,
            'page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/impact', methods=['GET'])
@login_required
def get_impact_metrics():
    try:
        total_docs = Document.query.filter_by(
            user_id=current_user.id,
            status='active'
        ).count()
        total_shares = DocumentShare.query.join(Document).filter(
            Document.user_id == current_user.id
        ).count()
        total_accesses = db.session.query(db.func.sum(Document.access_count)).filter(
            Document.user_id == current_user.id,
            Document.status == 'active'
        ).scalar() or 0
        completed_workflows = WorkflowInstance.query.join(Workflow).filter(
            Workflow.user_id == current_user.id,
            WorkflowInstance.status == 'completed'
        ).count()

        estimated_pages_per_doc = 3
        pages_digitized = total_docs * estimated_pages_per_doc

        return jsonify({
            'organization_type': current_user.organization_type,
            'documents_digitized': total_docs,
            'estimated_pages_digitized': pages_digitized,
            'estimated_trees_preserved': round(pages_digitized / 8333, 3),
            'collaboration_events': total_shares,
            'document_access_events': int(total_accesses),
            'workflows_completed': int(completed_workflows)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/shared/<token>/view', methods=['GET'])
def view_shared_document_file(token):
    try:
        share = DocumentShare.query.filter_by(share_token=token).first_or_404()
        if share.expires_at and share.expires_at < datetime.utcnow():
            return jsonify({'error': 'Share link has expired'}), 410

        document = share.document
        if not document or document.status != 'active':
            return jsonify({'error': 'Document is not available'}), 404
        if not document.file_path or not os.path.exists(document.file_path):
            return jsonify({'error': 'File not found'}), 404

        return send_file(document.file_path, as_attachment=False, download_name=document.original_filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/shared/<token>/download', methods=['GET'])
def download_shared_document_file(token):
    try:
        share = DocumentShare.query.filter_by(share_token=token).first_or_404()
        if share.expires_at and share.expires_at < datetime.utcnow():
            return jsonify({'error': 'Share link has expired'}), 410

        document = share.document
        if not document or document.status != 'active':
            return jsonify({'error': 'Document is not available'}), 404
        if not document.file_path or not os.path.exists(document.file_path):
            return jsonify({'error': 'File not found'}), 404

        return send_file(document.file_path, as_attachment=True, download_name=document.original_filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/tags/summary', methods=['GET'])
@login_required
def get_tags_summary():
    try:
        documents = Document.query.filter(
            Document.user_id == current_user.id,
            Document.status == 'active'
        ).all()

        counts = {}
        for doc in documents:
            if not doc.tags:
                continue
            for raw_tag in doc.tags.split(','):
                tag = raw_tag.strip()
                if not tag:
                    continue
                key = tag.lower()
                if key not in counts:
                    counts[key] = {'name': tag, 'count': 0}
                counts[key]['count'] += 1

        summary = sorted(counts.values(), key=lambda item: (-item['count'], item['name'].lower()))
        return jsonify({'tags': summary}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/trash', methods=['GET'])
@login_required
def get_trash_documents():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '').strip()

        query = Document.query.filter_by(user_id=current_user.id, status='deleted')
        if search:
            query = query.filter(
                (Document.title.ilike(f'%{search}%')) |
                (Document.description.ilike(f'%{search}%')) |
                (Document.tags.ilike(f'%{search}%')) |
                (Document.original_filename.ilike(f'%{search}%'))
            )

        pagination = query.order_by(Document.updated_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        documents = pagination.items

        return jsonify({
            'documents': [{
                'id': doc.id,
                'title': doc.title,
                'original_filename': doc.original_filename,
                'file_type': doc.file_type,
                'file_size': doc.file_size,
                'category': doc.category,
                'tags': doc.tags.split(',') if doc.tags else [],
                'description': doc.description,
                'created_at': doc.created_at.isoformat(),
                'updated_at': doc.updated_at.isoformat(),
                'access_count': doc.access_count
            } for doc in documents],
            'total': pagination.total,
            'pages': pagination.pages,
            'page': page,
            'per_page': per_page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>/restore', methods=['POST'])
@document_bp.route('/documents/<int:doc_id>/restore', methods=['POST'])
@login_required
def restore_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        if document.status != 'deleted':
            return jsonify({'error': 'Document is not in trash'}), 400

        document.status = 'active'
        log = ActivityLog(
            user_id=current_user.id,
            action='document_restored',
            resource_type='document',
            resource_id=document.id,
            details=f'Restored {document.original_filename}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        return jsonify({'message': 'Document restored successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:doc_id>/permanent', methods=['DELETE'])
@document_bp.route('/documents/<int:doc_id>/permanent', methods=['DELETE'])
@login_required
def permanently_delete_document(doc_id):
    try:
        document = Document.query.get_or_404(doc_id)
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        if document.status != 'deleted':
            return jsonify({'error': 'Only trashed documents can be permanently deleted'}), 400

        if document.file_path and os.path.exists(document.file_path):
            try:
                os.remove(document.file_path)
            except OSError:
                pass

        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='document_permanently_deleted',
            resource_type='document',
            resource_id=document.id,
            details=f'Permanently deleted {document.original_filename}',
            ip_address=request.remote_addr
        ))
        db.session.delete(document)
        db.session.commit()
        return jsonify({'message': 'Document permanently deleted'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
