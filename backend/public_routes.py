from flask import Blueprint, request, jsonify

from models import db, ContactMessage, DemoRequest

public_bp = Blueprint('public', __name__)


def _require_fields(payload, required):
    missing = [field for field in required if not str(payload.get(field, '')).strip()]
    return missing


@public_bp.route('/contact', methods=['POST'])
def submit_contact():
    try:
        data = request.get_json() or {}
        required = ['name', 'email', 'subject', 'message']
        missing = _require_fields(data, required)
        if missing:
            return jsonify({'error': f'Missing required fields: {", ".join(missing)}'}), 400

        row = ContactMessage(
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            company=(data.get('company') or '').strip(),
            subject=data['subject'].strip(),
            message=data['message'].strip()
        )
        db.session.add(row)
        db.session.commit()
        return jsonify({'message': 'Message sent successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@public_bp.route('/demo/schedule', methods=['POST'])
def schedule_demo():
    try:
        data = request.get_json() or {}
        required = ['name', 'email', 'company', 'employees', 'interest', 'date', 'time']
        missing = _require_fields(data, required)
        if missing:
            return jsonify({'error': f'Missing required fields: {", ".join(missing)}'}), 400

        row = DemoRequest(
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            company=data['company'].strip(),
            employees=data['employees'].strip(),
            interest=data['interest'].strip(),
            preferred_date=data['date'].strip(),
            preferred_time=data['time'].strip(),
            notes=(data.get('message') or '').strip()
        )
        db.session.add(row)
        db.session.commit()
        return jsonify({'message': 'Demo scheduled successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
