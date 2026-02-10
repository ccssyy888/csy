"""Sessions management routes"""

from flask import Blueprint, jsonify

from config import SESSIONS_DIR, SESSIONS_JSON
from utils import read_json

sessions_bp = Blueprint('sessions', __name__)


@sessions_bp.route('/api/sessions')
def api_sessions():
    """Get active sessions with storage stats"""
    sessions_data = read_json(SESSIONS_JSON)
    sessions = []
    if sessions_data:
        for key, session in sessions_data.items():
            sessions.append({
                'key': key,
                'channel': session.get('channel', session.get('lastChannel')),
                'model_provider': session.get('modelProvider'),
                'updated_at': session.get('updatedAt'),
                'session_id': session.get('sessionId'),
                'last_channel': session.get('lastChannel'),
                'last_to': session.get('lastTo', '')[:20] + '...' if session.get('lastTo', '') and len(session.get('lastTo', '')) > 20 else session.get('lastTo', '')
            })

    total_size = 0
    total_files = 0
    total_lines = 0
    if SESSIONS_DIR.exists():
        for f in SESSIONS_DIR.iterdir():
            if f.suffix == '.jsonl' and not '.deleted.' in f.name:
                total_files += 1
                try:
                    size = f.stat().st_size
                    total_size += size
                    with open(f, 'r') as fh:
                        total_lines += sum(1 for _ in fh)
                except (PermissionError, UnicodeDecodeError):
                    pass

    return jsonify({
        'sessions': sessions,
        'total': len(sessions),
        'storage': {
            'total_size_mb': round(total_size / 1024 / 1024, 1),
            'total_files': total_files,
            'total_lines': total_lines
        }
    })
