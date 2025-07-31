from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from datetime import date
from itsdangerous import URLSafeTimedSerializer
from flask import current_app


# Admission Model

class Admission(db.Model):
    __tablename__ = 'class_admissions'
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=True) 
    email = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    style_id = db.Column(db.Integer, db.ForeignKey('dance_styles.id'), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructor.id'), nullable=False)

   
    style = db.relationship('DanceStyle', backref='admissions', lazy=True)
    instructor = db.relationship('Instructor', backref='admissions', lazy=True)
    level = db.Column(db.String(50), nullable=False)
    schedule = db.Column(db.String(100), nullable=True)
    description = db.Column(db.String(100), nullable=True)
    day = db.Column(db.String(20), nullable=True)
    time = db.Column(db.String(20), nullable=True)
    photo = db.Column(db.String(200)) 
    signature = db.Column(db.String(100))
    username = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    fee = db.Column(db.Integer, nullable=False)
    
    amount_paid = db.Column(db.Integer, default=0)

    payment_method = db.Column(db.String(50), nullable=False)
  


# Feedback Model

class Feedback(db.Model):
    __tablename__ = 'feedback'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
#DanceStyle

class DanceStyle(db.Model):
    __tablename__ = 'dance_styles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    image_filename = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    fee = db.Column(db.String(50))

    # One-to-many: A style has many instructors
    instructors = db.relationship('Instructor', backref='style', lazy=True)


#Instructor 

class Instructor(db.Model):
    __tablename__ = 'instructor'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(200), nullable=False)
    photo = db.Column(db.String(100), nullable=True)
    contact = db.Column(db.String(20), nullable=True)
    description = db.Column(db.Text, nullable=True)

    style_id = db.Column(db.Integer, db.ForeignKey('dance_styles.id'), nullable=False)


#Admin Login

class AdminUser(db.Model, UserMixin):
    __tablename__ = 'admin_users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False) 
    email = db.Column(db.String(100), unique=True, nullable=False)
    photo = db.Column(db.String(255), nullable=True) 
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='admin')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    permissions = db.Column(db.String(255), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_reset_token(self, expires_sec=1800):
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        return s.dumps({'admin_id': self.id}, salt='password-reset')

    @staticmethod
    def verify_reset_token(token, expires_sec=1800):
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            user_id = s.loads(token, salt='password-reset', max_age=expires_sec)['admin_id']
        except:
            return None
        return AdminUser.query.get(user_id)
    
    
# Audit Log

class AuditLog(db.Model):
    __tablename__ = 'audit_log'

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin_users.id'), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    admin = db.relationship('AdminUser', backref='audit_logs')





