from app import db
from app.models import AuditLog
from flask_login import current_user
from datetime import datetime

def log_action(action):
    if current_user.is_authenticated:
        log = AuditLog(
            admin_id=current_user.id,
            action=action,
            timestamp=datetime.utcnow()
        )
        db.session.add(log)
        db.session.commit()
