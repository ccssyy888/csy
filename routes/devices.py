"""Devices management routes"""

from flask import Blueprint, jsonify

from config import DEVICES_JSON
from utils import read_json

devices_bp = Blueprint('devices', __name__)


@devices_bp.route('/api/devices')
def api_devices():
    """Get paired devices list (sanitized)"""
    devices_data = read_json(DEVICES_JSON)
    devices = []
    if devices_data:
        for dev_id, dev in devices_data.items():
            last_used = 0
            if 'tokens' in dev:
                for tok in dev['tokens'].values():
                    lu = tok.get('lastUsedAtMs', 0)
                    if lu > last_used:
                        last_used = lu

            devices.append({
                'device_id': dev_id,
                'platform': dev.get('platform'),
                'client_id': dev.get('clientId'),
                'client_mode': dev.get('clientMode'),
                'role': dev.get('role'),
                'roles': dev.get('roles', []),
                'scopes': dev.get('scopes', []),
                'created_at': dev.get('createdAtMs'),
                'last_used_at': last_used
            })

    return jsonify({
        'devices': devices,
        'total': len(devices)
    })
