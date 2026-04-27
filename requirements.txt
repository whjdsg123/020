from datetime import datetime
from app import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='alumni')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    alumni = db.relationship('Alumni', backref='user', uselist=False, lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Alumni(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email_verified = db.Column(db.String(120))
    current_address = db.Column(db.String(200))
    permanent_address = db.Column(db.String(200))
    
    department = db.Column(db.String(100), nullable=False)
    major = db.Column(db.String(100))
    class_name = db.Column(db.String(50))
    enrollment_year = db.Column(db.Integer, nullable=False)
    graduation_year = db.Column(db.Integer, nullable=False)
    degree = db.Column(db.String(20))
    
    current_company = db.Column(db.String(100))
    current_position = db.Column(db.String(100))
    industry = db.Column(db.String(50))
    work_city = db.Column(db.String(50))
    
    is_active = db.Column(db.Boolean, default=True)
    last_contact_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    donations = db.relationship('Donation', backref='alumni', lazy=True)
    achievements = db.relationship('Achievement', backref='alumni', lazy=True)
    activity_participations = db.relationship('ActivityParticipation', backref='alumni', lazy=True)
    notifications = db.relationship('Notification', backref='alumni', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'student_id': self.student_id,
            'name': self.name,
            'gender': self.gender,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'phone': self.phone,
            'email_verified': self.email_verified,
            'current_address': self.current_address,
            'permanent_address': self.permanent_address,
            'department': self.department,
            'major': self.major,
            'class_name': self.class_name,
            'enrollment_year': self.enrollment_year,
            'graduation_year': self.graduation_year,
            'degree': self.degree,
            'current_company': self.current_company,
            'current_position': self.current_position,
            'industry': self.industry,
            'work_city': self.work_city,
            'is_active': self.is_active,
            'last_contact_date': self.last_contact_date.isoformat() if self.last_contact_date else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
