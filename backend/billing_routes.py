from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
import os
import hmac
import hashlib
import requests

from models import db, User, ActivityLog

billing_bp = Blueprint('billing', __name__)

PLAN_PRICING = {
    'pro': {'monthly': 29.0, 'annual': 23.0 * 12},
    'business': {'monthly': 99.0, 'annual': 79.0 * 12}
}


def _is_billing_admin(user):
    return bool(user and user.role in ('org_admin', 'admin'))


def _normalize_plan(value):
    plan = (value or '').strip().lower()
    return plan if plan in PLAN_PRICING else None


def _normalize_cycle(value):
    cycle = (value or 'monthly').strip().lower()
    return cycle if cycle in ('monthly', 'annual') else 'monthly'


def _paystack_secret():
    return os.environ.get('PAYSTACK_SECRET_KEY', '').strip()


def _paystack_public():
    return os.environ.get('PAYSTACK_PUBLIC_KEY', '').strip()


def _billing_currency():
    return os.environ.get('BILLING_CURRENCY', 'GHS').strip().upper()


def _callback_url():
    root = request.url_root.rstrip('/')
    return f"{root}/pricing?payment=callback"


@billing_bp.route('/config', methods=['GET'])
@login_required
def billing_config():
    return jsonify({
        'enabled': bool(_paystack_secret()),
        'provider': 'paystack',
        'method': 'momo',
        'currency': _billing_currency(),
        'plans': PLAN_PRICING,
        'user_role': current_user.role
    }), 200


@billing_bp.route('/momo/initialize', methods=['POST'])
@login_required
def momo_initialize():
    try:
        if not _is_billing_admin(current_user):
            return jsonify({'error': 'Only company admins can start billing'}), 403

        secret = _paystack_secret()
        if not secret:
            return jsonify({'error': 'MoMo billing is not configured yet'}), 503

        data = request.get_json() or {}
        plan = _normalize_plan(data.get('plan'))
        cycle = _normalize_cycle(data.get('billing_cycle'))
        if not plan:
            return jsonify({'error': 'Invalid plan'}), 400

        amount_major = PLAN_PRICING[plan][cycle]
        amount_minor = int(round(amount_major * 100))
        currency = _billing_currency()
        tx_ref = f"dochub_{current_user.id}_{plan}_{cycle}_{int(hashlib.md5(os.urandom(16)).hexdigest()[:10],16)}"

        payload = {
            'email': current_user.email,
            'amount': amount_minor,
            'currency': currency,
            'callback_url': _callback_url(),
            'channels': ['mobile_money'],
            'reference': tx_ref,
            'metadata': {
                'purpose': 'subscription',
                'plan': plan,
                'billing_cycle': cycle,
                'user_id': current_user.id,
                'user_email': current_user.email,
                'company': current_user.company or ''
            }
        }

        resp = requests.post(
            'https://api.paystack.co/transaction/initialize',
            json=payload,
            headers={
                'Authorization': f'Bearer {secret}',
                'Content-Type': 'application/json'
            },
            timeout=20
        )
        result = resp.json() if resp.content else {}
        if not resp.ok or not result.get('status'):
            return jsonify({'error': (result.get('message') or 'Failed to initialize MoMo payment')}), 400

        data_out = result.get('data') or {}
        db.session.add(ActivityLog(
            user_id=current_user.id,
            action='billing_momo_initialized',
            resource_type='subscription',
            resource_id=current_user.id,
            details=f'Initialized MoMo payment for {plan} ({cycle})'
        ))
        db.session.commit()
        return jsonify({
            'provider': 'paystack',
            'method': 'momo',
            'plan': plan,
            'billing_cycle': cycle,
            'currency': currency,
            'amount': amount_major,
            'authorization_url': data_out.get('authorization_url'),
            'reference': data_out.get('reference') or tx_ref
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def _apply_subscription_from_metadata(metadata):
    if not metadata:
        return None, 'Missing metadata'
    if metadata.get('purpose') != 'subscription':
        return None, 'Not a subscription payment'
    user_id = metadata.get('user_id')
    plan = _normalize_plan(metadata.get('plan'))
    if not user_id or not plan:
        return None, 'Invalid subscription metadata'

    user = User.query.get(int(user_id))
    if not user:
        return None, 'User not found'

    user.plan = plan
    db.session.add(ActivityLog(
        user_id=user.id,
        action='billing_subscription_activated',
        resource_type='subscription',
        resource_id=user.id,
        details=f'Subscription activated via MoMo: {plan}'
    ))
    return user, None


@billing_bp.route('/momo/verify', methods=['GET'])
@login_required
def momo_verify():
    try:
        reference = (request.args.get('reference') or '').strip()
        if not reference:
            return jsonify({'error': 'Missing reference'}), 400

        secret = _paystack_secret()
        if not secret:
            return jsonify({'error': 'MoMo billing is not configured yet'}), 503

        resp = requests.get(
            f'https://api.paystack.co/transaction/verify/{reference}',
            headers={'Authorization': f'Bearer {secret}'},
            timeout=20
        )
        result = resp.json() if resp.content else {}
        if not resp.ok or not result.get('status'):
            return jsonify({'error': result.get('message') or 'Unable to verify payment'}), 400

        tx_data = result.get('data') or {}
        paid = (tx_data.get('status') == 'success')
        metadata = tx_data.get('metadata') or {}
        if paid:
            user, err = _apply_subscription_from_metadata(metadata)
            if err:
                return jsonify({'error': err}), 400
            if user.id != current_user.id and current_user.role != 'super_admin':
                return jsonify({'error': 'Unauthorized payment verification'}), 403
            db.session.commit()
            return jsonify({
                'status': 'success',
                'plan': user.plan,
                'message': 'Payment verified and subscription activated'
            }), 200

        return jsonify({'status': tx_data.get('status') or 'pending', 'message': 'Payment not successful yet'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@billing_bp.route('/webhook/paystack', methods=['POST'])
def paystack_webhook():
    secret = _paystack_secret()
    if not secret:
        return jsonify({'error': 'Billing not configured'}), 503

    raw = request.get_data() or b''
    signature = request.headers.get('x-paystack-signature', '')
    computed = hmac.new(secret.encode('utf-8'), raw, hashlib.sha512).hexdigest()
    if not signature or not hmac.compare_digest(signature, computed):
        return jsonify({'error': 'Invalid signature'}), 401

    try:
        event = request.get_json(silent=True) or {}
        event_type = event.get('event')
        data = event.get('data') or {}
        if event_type == 'charge.success':
            metadata = data.get('metadata') or {}
            user, err = _apply_subscription_from_metadata(metadata)
            if not err and user:
                db.session.commit()
        return jsonify({'status': 'ok'}), 200
    except Exception:
        db.session.rollback()
        return jsonify({'status': 'ignored'}), 200
