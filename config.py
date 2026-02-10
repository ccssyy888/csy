"""OpenClaw Dashboard Configuration"""

from pathlib import Path

# Path constants
OPENCLAW_DIR = Path.home() / '.openclaw'
OPENCLAW_JSON = OPENCLAW_DIR / 'openclaw.json'
AGENTS_JSON = OPENCLAW_DIR / 'config' / 'agents.json'
CRON_JOBS_JSON = OPENCLAW_DIR / 'cron' / 'jobs.json'
CRON_RUNS_DIR = OPENCLAW_DIR / 'cron' / 'runs'
SESSIONS_DIR = OPENCLAW_DIR / 'agents' / 'main' / 'sessions'
SESSIONS_JSON = SESSIONS_DIR / 'sessions.json'
DEVICES_JSON = OPENCLAW_DIR / 'devices' / 'paired.json'
USER_SKILLS_DIR = OPENCLAW_DIR / 'skills'
BUNDLED_SKILLS_DIR = Path('/usr/lib/node_modules/openclaw/skills')
UPDATE_CHECK_JSON = OPENCLAW_DIR / 'update-check.json'

# Flask configuration
HOST = '0.0.0.0'
PORT = 18790
DEBUG = False
