from datetime import datetime, date
from app import db
from app.models import Alumni, User, Notification, Todo

class AlumniService:
    
    @staticmethod
    def create_alumni(user_id, student_id, name, department, enrollment_year, graduation_year, **kwargs):
        existing = Alumni.query.filter_by(student_id=student_id).first()
        if existing:
            raise ValueError(f"校友学号 {student_id} 已存在")
        
        alumni = Alumni(
            user_id=user_id,
            student_id=student_id,
            name=name,
            department=department,
            enrollment_year=enrollment_year,
            graduation_year=graduation_year,
            **kwargs
        )
        db.session.add(alumni)
        db.session.commit()
        return alumni
    
    @staticmethod
    def get_alumni_by_id(alumni_id):
        return Alumni.query.get(alumni_id)
    
    @staticmethod
    def get_alumni_by_student_id(student_id):
        return Alumni.query.filter_by(student_id=student_id).first()
    
    @staticmethod
    def get_alumni_by_user_id(user_id):
        return Alumni.query.filter_by(user_id=user_id).first()
    
    @staticmethod
    def update_alumni(alumni_id, **kwargs):
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        for key, value in kwargs.items():
            if hasattr(alumni, key):
                setattr(alumni, key, value)
        
        alumni.updated_at = datetime.utcnow()
        db.session.commit()
        return alumni
    
    @staticmethod
    def search_alumni(name=None, department=None, graduation_year=None, major=None, page=1, per_page=20):
        query = Alumni.query
        
        if name:
            query = query.filter(Alumni.name.ilike(f'%{name}%'))
        if department:
            query = query.filter(Alumni.department.ilike(f'%{department}%'))
        if graduation_year:
            query = query.filter_by(graduation_year=graduation_year)
        if major:
            query = query.filter(Alumni.major.ilike(f'%{major}%'))
        
        query = query.order_by(Alumni.graduation_year.desc(), Alumni.name)
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_graduation_years():
        years = db.session.query(Alumni.graduation_year).distinct().order_by(Alumni.graduation_year.desc()).all()
        return [y[0] for y in years if y[0]]
    
    @staticmethod
    def get_departments():
        depts = db.session.query(Alumni.department).distinct().order_by(Alumni.department).all()
        return [d[0] for d in depts if d[0]]
    
    @staticmethod
    def update_contact_info(alumni_id, phone=None, email_verified=None, current_address=None):
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        if phone:
            alumni.phone = phone
        if email_verified:
            alumni.email_verified = email_verified
        if current_address:
            alumni.current_address = current_address
        
        alumni.last_contact_date = date.today()
        alumni.updated_at = datetime.utcnow()
        db.session.commit()
        return alumni
    
    @staticmethod
    def get_alumni_statistics():
        total = Alumni.query.count()
        active = Alumni.query.filter_by(is_active=True).count()
        
        by_year = db.session.query(
            Alumni.graduation_year,
            db.func.count(Alumni.id).label('count')
        ).group_by(Alumni.graduation_year).order_by(Alumni.graduation_year.desc()).all()
        
        by_dept = db.session.query(
            Alumni.department,
            db.func.count(Alumni.id).label('count')
        ).group_by(Alumni.department).order_by(db.func.count(Alumni.id).desc()).all()
        
        return {
            'total_alumni': total,
            'active_alumni': active,
            'by_graduation_year': [{'year': y, 'count': c} for y, c in by_year],
            'by_department': [{'department': d, 'count': c} for d, c in by_dept]
        }
