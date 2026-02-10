"""Agents management routes"""

from flask import Blueprint, jsonify

from config import OPENCLAW_JSON, AGENTS_JSON
from utils import read_json

agents_bp = Blueprint('agents', __name__)


@agents_bp.route('/api/agents')
def api_agents():
    """Get agents list with model defaults"""
    agents_data = read_json(AGENTS_JSON)
    config = read_json(OPENCLAW_JSON)

    model_defaults = {}
    if config and 'agents' in config:
        defaults = config['agents'].get('defaults', {})
        model_config = defaults.get('model', {})
        model_defaults = {
            'primary': model_config.get('primary'),
            'fallbacks': model_config.get('fallbacks', [])
        }

    agents_list = []
    if agents_data and 'agents' in agents_data:
        for agent_id, agent in agents_data['agents'].items():
            agents_list.append({
                'id': agent.get('id'),
                'name': agent.get('name'),
                'type': agent.get('type'),
                'description': agent.get('description'),
                'model': agent.get('model'),
                'enabled': agent.get('enabled', True),
                'capabilities': agent.get('capabilities', []),
                'skills': agent.get('skills', []),
                'modules': {k: {'name': v.get('name'), 'enabled': v.get('enabled', True)}
                           for k, v in agent.get('modules', {}).items()},
                'workspace': agent.get('workspace')
            })

    return jsonify({
        'agents': agents_list,
        'model_defaults': model_defaults,
        'total': len(agents_list)
    })
