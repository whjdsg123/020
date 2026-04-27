from datetime import datetime, date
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

class DonationProject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    total_budget = db.Column(db.Float, nullable=False, default=0.0)
    used_amount = db.Column(db.Float, default=0.0)
    frozen_amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='active')
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    donations = db.relationship('Donation', backref='project', lazy=True)
    fund_applications = db.relationship('FundApplication', backref='project', lazy=True)
    
    @property
    def available_balance(self):
        return self.total_budget - self.used_amount - self.frozen_amount
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'total_budget': self.total_budget,
            'used_amount': self.used_amount,
            'frozen_amount': self.frozen_amount,
            'available_balance': self.available_balance,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('donation_project.id'))
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='CNY')
    donation_type = db.Column(db.String(20), default='cash')
    payment_method = db.Column(db.String(50))
    payment_reference = db.Column(db.String(100))
    donor_name = db.Column(db.String(100))
    is_anonymous = db.Column(db.Boolean, default=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    donation_date = db.Column(db.Date, default=date.today)
    receipt_number = db.Column(db.String(50))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'alumni_id': self.alumni_id,
            'project_id': self.project_id,
            'amount': self.amount,
            'currency': self.currency,
            'donation_type': self.donation_type,
            'payment_method': self.payment_method,
            'payment_reference': self.payment_reference,
            'donor_name': self.donor_name,
            'is_anonymous': self.is_anonymous,
            'message': self.message,
            'status': self.status,
            'donation_date': self.donation_date.isoformat() if self.donation_date else None,
            'receipt_number': self.receipt_number,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class FundApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('donation_project.id'), nullable=False)
    applicant_name = db.Column(db.String(100), nullable=False)
    applicant_department = db.Column(db.String(100))
    purpose = db.Column(db.Text, nullable=False)
    requested_amount = db.Column(db.Float, nullable=False)
    approved_amount = db.Column(db.Float)
    status = db.Column(db.String(20), default='draft')
    application_date = db.Column(db.Date, default=date.today)
    review_date = db.Column(db.Date)
    reviewer_name = db.Column(db.String(100))
    review_comments = db.Column(db.Text)
    disbursement_date = db.Column(db.Date)
    disbursement_reference = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'applicant_name': self.applicant_name,
            'applicant_department': self.applicant_department,
            'purpose': self.purpose,
            'requested_amount': self.requested_amount,
            'approved_amount': self.approved_amount,
            'status': self.status,
            'application_date': self.application_date.isoformat() if self.application_date else None,
            'review_date': self.review_date.isoformat() if self.review_date else None,
            'reviewer_name': self.reviewer_name,
            'review_comments': self.review_comments,
            'disbursement_date': self.disbursement_date.isoformat() if self.disbursement_date else None,
            'disbursement_reference': self.disbursement_reference,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    achievement_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    award_date = db.Column(db.Date)
    awarding_organization = db.Column(db.String(200))
    certificate_number = db.Column(db.String(100))
    patent_number = db.Column(db.String(100))
    verification_status = db.Column(db.String(20), default='pending')
    submit_date = db.Column(db.Date, default=date.today)
    review_date = db.Column(db.Date)
    reviewer_name = db.Column(db.String(100))
    review_comments = db.Column(db.Text)
    duplicate_check_result = db.Column(db.Text)
    is_duplicate = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'alumni_id': self.alumni_id,
            'title': self.title,
            'achievement_type': self.achievement_type,
            'description': self.description,
            'award_date': self.award_date.isoformat() if self.award_date else None,
            'awarding_organization': self.awarding_organization,
            'certificate_number': self.certificate_number,
            'patent_number': self.patent_number,
            'verification_status': self.verification_status,
            'submit_date': self.submit_date.isoformat() if self.submit_date else None,
            'review_date': self.review_date.isoformat() if self.review_date else None,
            'reviewer_name': self.reviewer_name,
            'review_comments': self.review_comments,
            'is_duplicate': self.is_duplicate,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Venue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))
    capacity = db.Column(db.Integer)
    venue_type = db.Column(db.String(50))
    priority_level = db.Column(db.String(20), default='normal')
    min_graduation_year = db.Column(db.Integer)
    max_graduation_year = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
    amenities = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    reservations = db.relationship('Reservation', backref='venue', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'capacity': self.capacity,
            'venue_type': self.venue_type,
            'priority_level': self.priority_level,
            'min_graduation_year': self.min_graduation_year,
            'max_graduation_year': self.max_graduation_year,
            'is_active': self.is_active,
            'amenities': self.amenities,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venue_id = db.Column(db.Integer, db.ForeignKey('venue.id'), nullable=False)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'))
    organizer_name = db.Column(db.String(100), nullable=False)
    organizer_phone = db.Column(db.String(20))
    event_name = db.Column(db.String(200), nullable=False)
    event_type = db.Column(db.String(50))
    participants_count = db.Column(db.Integer)
    purpose = db.Column(db.Text)
    reservation_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    actual_duration_minutes = db.Column(db.Integer)
    status = db.Column(db.String(20), default='pending')
    qr_code = db.Column(db.String(200))
    review_comments = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'venue_id': self.venue_id,
            'alumni_id': self.alumni_id,
            'organizer_name': self.organizer_name,
            'organizer_phone': self.organizer_phone,
            'event_name': self.event_name,
            'event_type': self.event_type,
            'participants_count': self.participants_count,
            'purpose': self.purpose,
            'reservation_date': self.reservation_date.isoformat() if self.reservation_date else None,
            'start_time': str(self.start_time) if self.start_time else None,
            'end_time': str(self.end_time) if self.end_time else None,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'check_out_time': self.check_out_time.isoformat() if self.check_out_time else None,
            'actual_duration_minutes': self.actual_duration_minutes,
            'status': self.status,
            'qr_code': self.qr_code,
            'review_comments': self.review_comments,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    activity_type = db.Column(db.String(50))
    description = db.Column(db.Text)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    location = db.Column(db.String(200))
    max_participants = db.Column(db.Integer)
    registration_deadline = db.Column(db.Date)
    is_public = db.Column(db.Boolean, default=True)
    target_graduation_years = db.Column(db.String(200))
    status = db.Column(db.String(20), default='draft')
    organizer = db.Column(db.String(100))
    contact_phone = db.Column(db.String(20))
    contact_email = db.Column(db.String(120))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    participations = db.relationship('ActivityParticipation', backref='activity', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'activity_type': self.activity_type,
            'description': self.description,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'location': self.location,
            'max_participants': self.max_participants,
            'registration_deadline': self.registration_deadline.isoformat() if self.registration_deadline else None,
            'is_public': self.is_public,
            'target_graduation_years': self.target_graduation_years,
            'status': self.status,
            'organizer': self.organizer,
            'contact_phone': self.contact_phone,
            'contact_email': self.contact_email,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ActivityParticipation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activity.id'), nullable=False)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'), nullable=False)
    registration_date = db.Column(db.Date, default=date.today)
    status = db.Column(db.String(20), default='registered')
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    guests_count = db.Column(db.Integer, default=0)
    special_requests = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('activity_id', 'alumni_id'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'activity_id': self.activity_id,
            'alumni_id': self.alumni_id,
            'registration_date': self.registration_date.isoformat() if self.registration_date else None,
            'status': self.status,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'check_out_time': self.check_out_time.isoformat() if self.check_out_time else None,
            'guests_count': self.guests_count,
            'special_requests': self.special_requests,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'))
    notification_type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    channel = db.Column(db.String(20), default='site')
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)
    send_time = db.Column(db.DateTime, default=datetime.utcnow)
    scheduled_time = db.Column(db.DateTime)
    reference_id = db.Column(db.Integer)
    reference_type = db.Column(db.String(50))
    recipient_email = db.Column(db.String(120))
    recipient_phone = db.Column(db.String(20))
    delivery_status = db.Column(db.String(20), default='pending')
    delivery_error = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'alumni_id': self.alumni_id,
            'notification_type': self.notification_type,
            'title': self.title,
            'content': self.content,
            'channel': self.channel,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'send_time': self.send_time.isoformat() if self.send_time else None,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'reference_id': self.reference_id,
            'reference_type': self.reference_type,
            'recipient_email': self.recipient_email,
            'recipient_phone': self.recipient_phone,
            'delivery_status': self.delivery_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), default='normal')
    status = db.Column(db.String(20), default='pending')
    due_date = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    reference_id = db.Column(db.Integer)
    reference_type = db.Column(db.String(50))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'status': self.status,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'reference_id': self.reference_id,
            'reference_type': self.reference_type,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
