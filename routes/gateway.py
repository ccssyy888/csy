"""Gateway management routes"""

from flask import Blueprint, jsonify

from config import OPENCLAW_JSON, UPDATE_CHECK_JSON
from utils import read_json, sanitize_openclaw_config, get_process_info, get_service_status

gateway_bp = Blueprint('gateway', __name__)


@gateway_bp.route('/api/gateway')
def api_gateway():
    """Get gateway status, version, process info"""
    service_status = get_service_status('openclaw-gateway')
    config = read_json(OPENCLAW_JSON)
    safe_config = sanitize_openclaw_config(config)

    gateway_info = {}
    if config:
        gw = config.get('gateway', {})
        gateway_info = {
            'port': gw.get('port'),
            'bind': gw.get('bind'),
            'mode': gw.get('mode')
        }

    version = None
    if config and 'meta' in config:
        version = config['meta'].get('lastTouchedVersion')

    update_info = read_json(UPDATE_CHECK_JSON) or {}
    gateway_proc = get_process_info('openclaw-gateway')
    openclaw_proc = get_process_info('openclaw')

    return jsonify({
        'service_status': service_status,
        'gateway': gateway_info,
        'version': version,
        'update_check': update_info,
        'gateway_process': gateway_proc,
        'openclaw_process': openclaw_proc
    })
