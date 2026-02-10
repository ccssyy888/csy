"""OpenClaw VM Dashboard - Flask Backend (Refactored)"""

from flask import Flask, render_template

from config import HOST, PORT, DEBUG
from routes.system import system_bp
from routes.gateway import gateway_bp
from routes.skills import skills_bp
from routes.agents import agents_bp
from routes.cron import cron_bp
from routes.sessions import sessions_bp
from routes.devices import devices_bp
from routes.channels import channels_bp
from routes.models import models_bp

app = Flask(__name__)

app.register_blueprint(system_bp)
app.register_blueprint(gateway_bp)
app.register_blueprint(skills_bp)
app.register_blueprint(agents_bp)
app.register_blueprint(cron_bp)
app.register_blueprint(sessions_bp)
app.register_blueprint(devices_bp)
app.register_blueprint(channels_bp)
app.register_blueprint(models_bp)


@app.route('/')
def index():
    """Render dashboard page"""
    return render_template('dashboard.html')


if __name__ == '__main__':
    app.run(host=HOST, port=PORT, debug=DEBUG)
