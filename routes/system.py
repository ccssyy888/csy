"""System monitoring routes"""

import os
import time

import psutil
from flask import Blueprint, jsonify

from config import *

system_bp = Blueprint('system', __name__)


@system_bp.route('/api/system')
def api_system():
    """Get system metrics (CPU, memory, disk, load, uptime, process count)"""
    cpu_pct = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    load = os.getloadavg()
    boot = psutil.boot_time()
    uptime_sec = time.time() - boot

    return jsonify({
        'cpu': {
            'percent': cpu_pct,
            'count': psutil.cpu_count()
        },
        'memory': {
            'total_mb': round(mem.total / 1024 / 1024, 1),
            'used_mb': round(mem.used / 1024 / 1024, 1),
            'percent': mem.percent
        },
        'disk': {
            'total_gb': round(disk.total / 1024 / 1024 / 1024, 1),
            'used_gb': round(disk.used / 1024 / 1024 / 1024, 1),
            'percent': disk.percent
        },
        'load': {'1m': load[0], '5m': load[1], '15m': load[2]},
        'uptime_seconds': int(uptime_sec),
        'process_count': len(psutil.pids()),
        'timestamp': time.time()
    })
