from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
import json

from models import db, Workflow, WorkflowInstance, Document, ActivityLog
from config import Config

workflow_bp = Blueprint('workflow', __name__)

def get_plan_limits(user):
    return Config.PLAN_LIMITS.get(user.plan, Config.PLAN_LIMITS['free'])

@workflow_bp.route('', methods=['POST'])
@workflow_bp.route('/', methods=['POST'])
@workflow_bp.route('/workflows', methods=['POST'])
@login_required
def create_workflow():
    try:
        data = request.get_json()
        
        required_fields = ['name', 'workflow_type', 'steps']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        limits = get_plan_limits(current_user)
        workflow_count = Workflow.query.filter_by(user_id=current_user.id).count()
        if limits['max_workflows'] is not None and workflow_count >= limits['max_workflows']:
            return jsonify({
                'error': 'Workflow limit reached for your plan',
                'plan': current_user.plan
            }), 403
        
        # Validate steps JSON
        try:
            steps = json.loads(data['steps']) if isinstance(data['steps'], str) else data['steps']
            if not isinstance(steps, list):
                return jsonify({'error': 'Steps must be an array'}), 400
        except json.JSONDecodeError:
            return jsonify({'error': 'Invalid steps JSON'}), 400
        
        workflow = Workflow(
            name=data['name'],
            description=data.get('description', ''),
            workflow_type=data['workflow_type'],
            steps=json.dumps(steps),
            user_id=current_user.id
        )
        
        db.session.add(workflow)
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='workflow_created',
            resource_type='workflow',
            resource_id=workflow.id,
            details=f'Created workflow: {data["name"]}'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Workflow created successfully',
            'workflow': {
                'id': workflow.id,
                'name': workflow.name,
                'workflow_type': workflow.workflow_type,
                'status': workflow.status,
                'created_at': workflow.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('', methods=['GET'])
@workflow_bp.route('/', methods=['GET'])
@workflow_bp.route('/workflows', methods=['GET'])
@login_required
def get_workflows():
    try:
        workflows = Workflow.query.filter_by(user_id=current_user.id).all()
        
        return jsonify({
            'workflows': [{
                'id': wf.id,
                'name': wf.name,
                'description': wf.description,
                'workflow_type': wf.workflow_type,
                'status': wf.status,
                'steps': json.loads(wf.steps) if wf.steps else [],
                'created_at': wf.created_at.isoformat(),
                'updated_at': wf.updated_at.isoformat()
            } for wf in workflows]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/<int:workflow_id>', methods=['GET'])
@workflow_bp.route('/workflows/<int:workflow_id>', methods=['GET'])
@login_required
def get_workflow(workflow_id):
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify({
            'id': workflow.id,
            'name': workflow.name,
            'description': workflow.description,
            'workflow_type': workflow.workflow_type,
            'status': workflow.status,
            'steps': json.loads(workflow.steps) if workflow.steps else [],
            'created_at': workflow.created_at.isoformat(),
            'updated_at': workflow.updated_at.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/<int:workflow_id>', methods=['PUT'])
@workflow_bp.route('/workflows/<int:workflow_id>', methods=['PUT'])
@login_required
def update_workflow(workflow_id):
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        if 'name' in data:
            workflow.name = data['name']
        if 'description' in data:
            workflow.description = data['description']
        if 'status' in data:
            workflow.status = data['status']
        if 'steps' in data:
            try:
                steps = json.loads(data['steps']) if isinstance(data['steps'], str) else data['steps']
                workflow.steps = json.dumps(steps)
            except json.JSONDecodeError:
                return jsonify({'error': 'Invalid steps JSON'}), 400
        
        db.session.commit()
        
        return jsonify({'message': 'Workflow updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/<int:workflow_id>', methods=['DELETE'])
@workflow_bp.route('/workflows/<int:workflow_id>', methods=['DELETE'])
@login_required
def delete_workflow(workflow_id):
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        db.session.delete(workflow)
        db.session.commit()
        
        return jsonify({'message': 'Workflow deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/<int:workflow_id>/start', methods=['POST'])
@workflow_bp.route('/workflows/<int:workflow_id>/start', methods=['POST'])
@login_required
def start_workflow(workflow_id):
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        if 'document_id' not in data:
            return jsonify({'error': 'document_id is required'}), 400
        
        document = Document.query.get_or_404(data['document_id'])
        
        if document.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized to use this document'}), 403
        
        # Create workflow instance
        instance = WorkflowInstance(
            workflow_id=workflow.id,
            document_id=document.id,
            status='in_progress',
            current_step=0,
            participants=json.dumps(data.get('participants', []))
        )
        
        db.session.add(instance)
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='workflow_started',
            resource_type='workflow_instance',
            resource_id=instance.id,
            details=f'Started workflow: {workflow.name} for document: {document.title}'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Workflow started successfully',
            'instance_id': instance.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/instances', methods=['GET'])
@login_required
def get_workflow_instances():
    try:
        instances = WorkflowInstance.query.join(Workflow).filter(
            Workflow.user_id == current_user.id
        ).all()
        
        return jsonify({
            'instances': [{
                'id': inst.id,
                'workflow_name': inst.workflow.name,
                'document_title': inst.document.title if inst.document else 'Unknown',
                'current_step': inst.current_step,
                'status': inst.status,
                'created_at': inst.created_at.isoformat(),
                'updated_at': inst.updated_at.isoformat()
            } for inst in instances]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/instances/<int:instance_id>/approve', methods=['POST'])
@login_required
def approve_workflow_step(instance_id):
    try:
        instance = WorkflowInstance.query.get_or_404(instance_id)
        workflow = instance.workflow
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        comment = data.get('comment', '')
        
        # Get workflow steps
        steps = json.loads(workflow.steps) if workflow.steps else []
        
        # Move to next step
        if instance.current_step < len(steps) - 1:
            instance.current_step += 1
        else:
            instance.status = 'completed'
            instance.completed_at = db.func.now()
        
        db.session.commit()
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='workflow_step_approved',
            resource_type='workflow_instance',
            resource_id=instance.id,
            details=f'Approved step {instance.current_step} for workflow instance {instance.id}'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Step approved successfully',
            'current_step': instance.current_step,
            'status': instance.status
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/instances/<int:instance_id>/reject', methods=['POST'])
@login_required
def reject_workflow_step(instance_id):
    try:
        instance = WorkflowInstance.query.get_or_404(instance_id)
        workflow = instance.workflow
        
        if workflow.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        comment = data.get('comment', '')
        
        instance.status = 'rejected'
        db.session.commit()
        
        # Create activity log
        log = ActivityLog(
            user_id=current_user.id,
            action='workflow_step_rejected',
            resource_type='workflow_instance',
            resource_id=instance.id,
            details=f'Rejected workflow instance {instance.id}: {comment}'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Workflow rejected'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workflow_bp.route('/templates', methods=['GET'])
@login_required
def get_workflow_templates():
    # Predefined workflow templates
    templates = [
        {
            'id': 'invoice_approval',
            'name': 'Invoice Approval',
            'description': 'Standard invoice approval workflow',
            'type': 'approval',
            'steps': [
                {'name': 'Upload Invoice', 'role': 'uploader', 'action': 'upload'},
                {'name': 'Manager Approval', 'role': 'manager', 'action': 'approve'},
                {'name': 'Finance Review', 'role': 'finance', 'action': 'review'},
                {'name': 'Payment Processing', 'role': 'accounting', 'action': 'process'}
            ]
        },
        {
            'id': 'contract_review',
            'name': 'Contract Review',
            'description': 'Legal contract review and approval',
            'type': 'review',
            'steps': [
                {'name': 'Initial Draft', 'role': 'drafter', 'action': 'create'},
                {'name': 'Legal Review', 'role': 'legal', 'action': 'review'},
                {'name': 'Management Approval', 'role': 'management', 'action': 'approve'},
                {'name': 'Client Signature', 'role': 'client', 'action': 'sign'}
            ]
        },
        {
            'id': 'employee_onboarding',
            'name': 'Employee Onboarding',
            'description': 'New employee document processing',
            'type': 'processing',
            'steps': [
                {'name': 'HR Documents', 'role': 'hr', 'action': 'prepare'},
                {'name': 'Manager Welcome', 'role': 'manager', 'action': 'review'},
                {'name': 'IT Setup', 'role': 'it', 'action': 'process'},
                {'name': 'Final Approval', 'role': 'hr_director', 'action': 'approve'}
            ]
        },
        {
            'id': 'compliance_audit',
            'name': 'Compliance Audit',
            'description': 'Internal compliance review and evidence sign-off',
            'type': 'review',
            'steps': [
                {'name': 'Policy Evidence Upload', 'role': 'compliance_officer', 'action': 'upload'},
                {'name': 'Risk Review', 'role': 'risk_manager', 'action': 'review'},
                {'name': 'Leadership Approval', 'role': 'leadership', 'action': 'approve'},
                {'name': 'Archive and Report', 'role': 'compliance_team', 'action': 'process'}
            ]
        },
        {
            'id': 'sales_proposal_approval',
            'name': 'Sales Proposal Approval',
            'description': 'Proposal preparation and internal approvals before client send',
            'type': 'approval',
            'steps': [
                {'name': 'Draft Proposal', 'role': 'sales_rep', 'action': 'create'},
                {'name': 'Pricing Review', 'role': 'finance', 'action': 'review'},
                {'name': 'Legal Check', 'role': 'legal', 'action': 'review'},
                {'name': 'Director Approval', 'role': 'sales_director', 'action': 'approve'}
            ]
        }
    ]
    sector_templates = {
        'school': [
            {
                'id': 'student_admission_packet',
                'name': 'Student Admission Packet',
                'description': 'Admissions document collection and approval',
                'type': 'processing',
                'steps': [
                    {'name': 'Parent Submission', 'role': 'parent', 'action': 'upload'},
                    {'name': 'Admissions Review', 'role': 'admissions', 'action': 'review'},
                    {'name': 'Principal Approval', 'role': 'principal', 'action': 'approve'},
                    {'name': 'Archive and Notify', 'role': 'admin', 'action': 'process'}
                ]
            },
            {
                'id': 'school_procurement',
                'name': 'School Procurement Approval',
                'description': 'Classroom procurement request workflow',
                'type': 'approval',
                'steps': [
                    {'name': 'Teacher Request', 'role': 'teacher', 'action': 'create'},
                    {'name': 'Department Head Review', 'role': 'department_head', 'action': 'review'},
                    {'name': 'Finance Approval', 'role': 'finance', 'action': 'approve'},
                    {'name': 'Purchase Order', 'role': 'procurement', 'action': 'process'}
                ]
            }
        ],
        'clinic': [
            {
                'id': 'patient_intake',
                'name': 'Patient Intake Processing',
                'description': 'Patient forms review before consultation',
                'type': 'processing',
                'steps': [
                    {'name': 'Front Desk Intake', 'role': 'front_desk', 'action': 'upload'},
                    {'name': 'Insurance Verification', 'role': 'billing', 'action': 'review'},
                    {'name': 'Nurse Validation', 'role': 'nurse', 'action': 'review'},
                    {'name': 'Doctor Ready', 'role': 'doctor', 'action': 'approve'}
                ]
            },
            {
                'id': 'clinical_referral',
                'name': 'Referral Approval',
                'description': 'Specialist referral documentation workflow',
                'type': 'approval',
                'steps': [
                    {'name': 'Primary Physician Request', 'role': 'physician', 'action': 'create'},
                    {'name': 'Medical Director Review', 'role': 'director', 'action': 'review'},
                    {'name': 'Insurance Authorization', 'role': 'billing', 'action': 'approve'},
                    {'name': 'Referral Dispatch', 'role': 'coordinator', 'action': 'process'}
                ]
            }
        ],
        'ngo': [
            {
                'id': 'grant_application',
                'name': 'Grant Application Lifecycle',
                'description': 'Draft, review, approval and submission for grants',
                'type': 'review',
                'steps': [
                    {'name': 'Program Draft', 'role': 'program_manager', 'action': 'create'},
                    {'name': 'Finance Review', 'role': 'finance', 'action': 'review'},
                    {'name': 'Executive Approval', 'role': 'executive_director', 'action': 'approve'},
                    {'name': 'Submit and Archive', 'role': 'grants_officer', 'action': 'process'}
                ]
            },
            {
                'id': 'donor_reporting',
                'name': 'Donor Reporting Workflow',
                'description': 'Collect and approve impact reports',
                'type': 'processing',
                'steps': [
                    {'name': 'Data Collection', 'role': 'field_team', 'action': 'upload'},
                    {'name': 'Impact Review', 'role': 'monitoring', 'action': 'review'},
                    {'name': 'Leadership Signoff', 'role': 'leadership', 'action': 'approve'},
                    {'name': 'Donor Submission', 'role': 'partnerships', 'action': 'process'}
                ]
            }
        ]
    }

    requested_sector = request.args.get('sector', current_user.organization_type or 'general')
    templates.extend(sector_templates.get(requested_sector, []))
    return jsonify({'sector': requested_sector, 'templates': templates}), 200
