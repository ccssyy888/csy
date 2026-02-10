"""Channels and tools management routes"""

from flask import Blueprint, jsonify

from config import OPENCLAW_JSON
from utils import read_json, sanitize_openclaw_config

channels_bp = Blueprint('channels', __name__)


@channels_bp.route('/api/channels')
def api_channels():
    """Get channels and tools status"""
    config = read_json(OPENCLAW_JSON)
    if not config:
        return jsonify({'channels': {}, 'tools': {}})

    channels = {}
    if 'channels' in config:
        ch = config['channels']
        if 'feishu' in ch:
            feishu = ch['feishu']
            accounts = {}
            for acc_id, acc in feishu.get('accounts', {}).items():
                accounts[acc_id] = {
                    'botName': acc.get('botName'),
                    'appId': acc.get('appId')
                }
            channels['feishu'] = {
                'enabled': feishu.get('enabled', False),
                'dm_policy': feishu.get('dmPolicy'),
                'accounts': accounts,
                'media_max_mb': feishu.get('mediaMaxMb')
            }

    tools = {}
    if 'tools' in config:
        t = config['tools']
        if 'web' in t:
            web = t['web']
            if 'search' in web:
                tools['web_search'] = {
                    'enabled': web['search'].get('enabled', False),
                    'provider': web['search'].get('provider')
                }
            if 'fetch' in web:
                tools['web_fetch'] = {
                    'enabled': web['fetch'].get('enabled', False)
                }

    return jsonify({
        'channels': channels,
        'tools': tools
    })
