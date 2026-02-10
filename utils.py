"""Utility functions for OpenClaw Dashboard"""

import json
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any

import psutil


def read_json(path: Path) -> Optional[Dict[str, Any]]:
    """Safely read and parse a JSON file."""
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError):
        return None


def write_json(path: Path, data: Dict[str, Any]) -> bool:
    """Safely write data to a JSON file."""
    try:
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except (PermissionError, IOError):
        return False


def sanitize_openclaw_config(config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Remove sensitive fields from openclaw.json data."""
    if not config:
        return {}
    safe = json.loads(json.dumps(config))
    if 'gateway' in safe and 'auth' in safe['gateway']:
        safe['gateway']['auth'] = {'mode': safe['gateway']['auth'].get('mode', 'unknown')}
    if 'channels' in safe and 'feishu' in safe['channels']:
        feishu = safe['channels']['feishu']
        if 'accounts' in feishu:
            for acc in feishu['accounts'].values():
                acc.pop('appSecret', None)
    if 'tools' in safe and 'web' in safe['tools']:
        web = safe['tools']['web']
        if 'search' in web:
            web['search'].pop('apiKey', None)
    if 'models' in safe and 'providers' in safe['models']:
        for prov in safe['models']['providers'].values():
            prov.pop('apiKey', None)
    return safe


def get_process_info(name_filter: str) -> Optional[Dict[str, Any]]:
    """Find process info by process name."""
    for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
        try:
            pname = proc.info.get('name', '')
            if pname == name_filter:
                mem_mb = (proc.info['memory_info'].rss / 1024 / 1024) if proc.info.get('memory_info') else 0
                return {
                    'pid': proc.info['pid'],
                    'cpu_percent': proc.cpu_percent(interval=0.1),
                    'memory_mb': round(mem_mb, 1)
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None


def get_skill_description(skill_dir: Path) -> str:
    """Extract description from SKILL.md first line(s)."""
    skill_md = skill_dir / 'SKILL.md'
    if not skill_md.exists():
        return ''
    try:
        with open(skill_md, 'r') as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line.startswith('description:'):
                return line.split('description:', 1)[1].strip()
            if line.startswith('#'):
                return line.lstrip('#').strip()
        return lines[0].strip() if lines else ''
    except (PermissionError, UnicodeDecodeError):
        return ''


def get_service_status(service_name: str) -> str:
    """Get systemd user service status."""
    try:
        result = subprocess.run(
            ['systemctl', '--user', 'is-active', service_name],
            capture_output=True, text=True, timeout=5
        )
        return result.stdout.strip()
    except Exception:
        return 'unknown'


def restart_service(service_name: str) -> tuple[bool, Optional[str]]:
    """Restart systemd user service."""
    try:
        result = subprocess.run(
            ['systemctl', '--user', 'restart', service_name],
            capture_output=True, text=True, timeout=15
        )
        success = result.returncode == 0
        error = result.stderr.strip() if not success else None
        return success, error
    except Exception as e:
        return False, str(e)
