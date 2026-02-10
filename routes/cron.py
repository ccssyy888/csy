"""Cron jobs management routes"""

import json

from flask import Blueprint, jsonify

from config import CRON_JOBS_JSON, CRON_RUNS_DIR
from utils import read_json

cron_bp = Blueprint('cron', __name__)


@cron_bp.route('/api/cron')
def api_cron():
    """Get cron jobs list with recent runs"""
    jobs_data = read_json(CRON_JOBS_JSON)
    jobs = []
    if jobs_data and 'jobs' in jobs_data:
        for job in jobs_data['jobs']:
            schedule = job.get('schedule', {})
            state = job.get('state', {})
            payload = job.get('payload', {})
            delivery = job.get('delivery', {})

            recent_runs = []
            runs_file = CRON_RUNS_DIR / f"{job.get('id', '')}.jsonl"
            if runs_file.exists():
                try:
                    with open(runs_file, 'r') as f:
                        lines = f.readlines()
                    for line in lines[-5:]:
                        try:
                            run = json.loads(line.strip())
                            recent_runs.append({
                                'status': run.get('status'),
                                'summary': (run.get('summary', '')[:200]
                                           if run.get('summary') else ''),
                                'duration_ms': run.get('durationMs'),
                                'run_at': run.get('runAtMs'),
                                'action': run.get('action')
                            })
                        except json.JSONDecodeError:
                            pass
                except (PermissionError, UnicodeDecodeError):
                    pass

            jobs.append({
                'id': job.get('id'),
                'name': job.get('name'),
                'agent_id': job.get('agentId'),
                'enabled': job.get('enabled', True),
                'schedule': {
                    'kind': schedule.get('kind'),
                    'expr': schedule.get('expr'),
                    'every_ms': schedule.get('everyMs'),
                    'tz': schedule.get('tz')
                },
                'next_run_ms': state.get('nextRunAtMs'),
                'payload_kind': payload.get('kind'),
                'channel': payload.get('channel'),
                'delivery_mode': delivery.get('mode'),
                'session_target': job.get('sessionTarget'),
                'recent_runs': recent_runs
            })

    return jsonify({
        'jobs': jobs,
        'total': len(jobs)
    })
