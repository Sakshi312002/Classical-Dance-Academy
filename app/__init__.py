from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_mail import Mail
import os
from datetime import datetime
from .config import Config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
mail = Mail()


def time_ago_detailed(dt):
    now = datetime.utcnow()
    diff = now - dt

    seconds = int(diff.total_seconds())

    if seconds < 10:
        return "Just now"

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    parts = []
    if hours > 0:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes > 0:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
    if secs > 0 and hours == 0:  
        parts.append(f"{secs} second{'s' if secs != 1 else ''}")

    return ' '.join(parts) + " ago"


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static/image')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'admin_login'
    migrate.init_app(app, db)
    CSRFProtect(app)


    app.jinja_env.filters['time_ago_detailed'] = time_ago_detailed

    from app.routes import routes_bp
    app.register_blueprint(routes_bp)

    with app.app_context():
        from app import routes  
        db.create_all()

    return app

