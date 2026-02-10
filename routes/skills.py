"""Skills management routes"""

from flask import Blueprint, jsonify

from config import USER_SKILLS_DIR
from utils import get_skill_description

skills_bp = Blueprint('skills', __name__)


@skills_bp.route('/api/skills')
def api_skills():
    """Get installed skills list"""
    skills = []

    if USER_SKILLS_DIR.exists():
        for d in sorted(USER_SKILLS_DIR.iterdir()):
            if d.is_dir():
                skills.append({
                    'name': d.name,
                    'description': get_skill_description(d)
                })

    return jsonify({
        'skills': skills,
        'total': len(skills)
    })
