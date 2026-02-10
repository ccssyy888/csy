"""Models management routes"""

from flask import Blueprint, jsonify, request

from config import OPENCLAW_JSON
from utils import read_json, write_json, restart_service

models_bp = Blueprint('models', __name__)


@models_bp.route('/api/models')
def api_models():
    """Get available models with current primary and fallbacks"""
    config = read_json(OPENCLAW_JSON)
    if not config:
        return jsonify({'error': 'Cannot read openclaw.json'}), 500

    agents_cfg = config.get('agents', {})
    model_cfg = agents_cfg.get('defaults', {}).get('model', {})
    primary = model_cfg.get('primary', '')
    fallbacks = model_cfg.get('fallbacks', [])

    providers = config.get('models', {}).get('providers', {})
    available = {}
    for prov_id, prov in providers.items():
        models = prov.get('models', [])
        available[prov_id] = []
        for m in models:
            if isinstance(m, dict):
                model_id = m.get('id', '')
            else:
                model_id = str(m)
            available[prov_id].append(model_id)

    all_refs = [primary] + fallbacks
    for ref in all_refs:
        if '/' not in ref:
            continue
        prov_id, model_id = ref.split('/', 1)
        if prov_id not in available:
            available[prov_id] = []
        if model_id not in available[prov_id]:
            available[prov_id].append(model_id)

    return jsonify({
        'primary': primary,
        'fallbacks': fallbacks,
        'available': available
    })


@models_bp.route('/api/model/switch', methods=['POST'])
def api_model_switch():
    """Switch primary model and restart gateway"""
    data = request.get_json()
    if not data or 'model' not in data:
        return jsonify({'error': 'Missing "model" field'}), 400

    new_model = data['model']

    if '/' not in new_model:
        return jsonify({'error': 'Model must be in "provider/model-id" format'}), 400

    provider_id = new_model.split('/')[0]

    config = read_json(OPENCLAW_JSON)
    if not config:
        return jsonify({'error': 'Cannot read openclaw.json'}), 500

    providers = config.get('models', {}).get('providers', {})
    if provider_id not in providers:
        return jsonify({'error': f'Provider "{provider_id}" not found in config'}), 400

    prov_models = providers[provider_id].get('models', [])
    model_suffix = '/'.join(new_model.split('/')[1:])
    found = False
    for m in prov_models:
        mid = m.get('id', '') if isinstance(m, dict) else str(m)
        if mid == model_suffix or mid == new_model:
            found = True
            break
    if not found:
        return jsonify({'error': f'Model "{new_model}" not found under provider "{provider_id}"'}), 400

    old_model = config.get('agents', {}).get('defaults', {}).get('model', {}).get('primary', '')
    config.setdefault('agents', {}).setdefault('defaults', {}).setdefault('model', {})['primary'] = new_model

    if not write_json(OPENCLAW_JSON, config):
        return jsonify({'error': 'Failed to write openclaw.json'}), 500

    gateway_restarted, gateway_error = restart_service('openclaw-gateway')

    return jsonify({
        'success': True,
        'old_model': old_model,
        'new_model': new_model,
        'gateway_restarted': gateway_restarted,
        'gateway_error': gateway_error
    })
