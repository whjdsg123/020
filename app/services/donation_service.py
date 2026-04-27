from datetime import datetime, date
from app import db
from app.models import DonationProject, Donation, FundApplication

class DonationService:
    
    @staticmethod
    def create_project(name, description, total_budget, start_date=None, end_date=None, **kwargs):
        if total_budget <= 0:
            raise ValueError("项目预算必须大于0")
        
        project = DonationProject(
            name=name,
            description=description,
            total_budget=total_budget,
            start_date=start_date,
            end_date=end_date,
            status='active',
            **kwargs
        )
        db.session.add(project)
        db.session.commit()
        return project
    
    @staticmethod
    def get_project_by_id(project_id):
        return DonationProject.query.get(project_id)
    
    @staticmethod
    def get_all_projects(status=None, page=1, per_page=20):
        query = DonationProject.query
        if status:
            query = query.filter_by(status=status)
        query = query.order_by(DonationProject.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def update_project(project_id, **kwargs):
        project = DonationProject.query.get(project_id)
        if not project:
            raise ValueError(f"捐赠项目 {project_id} 不存在")
        
        if 'total_budget' in kwargs:
            new_budget = kwargs['total_budget']
            used_plus_frozen = project.used_amount + project.frozen_amount
            if new_budget < used_plus_frozen:
                raise ValueError(f"新预算不能小于已使用和已冻结金额之和 ({used_plus_frozen})")
        
        for key, value in kwargs.items():
            if hasattr(project, key):
                setattr(project, key, value)
        
        project.updated_at = datetime.utcnow()
        db.session.commit()
        return project
    
    @staticmethod
    def create_donation(alumni_id, amount, project_id=None, **kwargs):
        if amount <= 0:
            raise ValueError("捐赠金额必须大于0")
        
        alumni = db.session.query(db.Model.metadata.tables.get('alumni')).filter_by(id=alumni_id).first() if False else None
        
        donation = Donation(
            alumni_id=alumni_id,
            project_id=project_id,
            amount=amount,
            status='pending',
            donation_date=date.today(),
            **kwargs
        )
        db.session.add(donation)
        db.session.commit()
        return donation
    
    @staticmethod
    def confirm_donation(donation_id, payment_reference=None, receipt_number=None):
        donation = Donation.query.get(donation_id)
        if not donation:
            raise ValueError(f"捐赠记录 {donation_id} 不存在")
        
        if donation.status == 'confirmed':
            raise ValueError("该捐赠已经确认")
        
        donation.status = 'confirmed'
        donation.payment_reference = payment_reference or donation.payment_reference
        donation.receipt_number = receipt_number or donation.receipt_number
        
        if donation.project_id:
            project = DonationProject.query.get(donation.project_id)
            if project:
                project.total_budget += donation.amount
        
        db.session.commit()
        return donation
    
    @staticmethod
    def get_donations_by_alumni(alumni_id, page=1, per_page=20):
        query = Donation.query.filter_by(alumni_id=alumni_id).order_by(Donation.donation_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_donations_by_project(project_id, page=1, per_page=20):
        query = Donation.query.filter_by(project_id=project_id, status='confirmed').order_by(Donation.donation_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def create_fund_application(project_id, applicant_name, purpose, requested_amount, **kwargs):
        if requested_amount <= 0:
            raise ValueError("申请金额必须大于0")
        
        project = DonationProject.query.get(project_id)
        if not project:
            raise ValueError(f"捐赠项目 {project_id} 不存在")
        
        if project.status != 'active':
            raise ValueError(f"项目 {project.name} 状态不是活跃状态，无法申请")
        
        available = project.available_balance
        if requested_amount > available:
            raise ValueError(
                f"申请金额 ({requested_amount}) 超过项目可用余额 ({available})，申请被拒绝"
            )
        
        application = FundApplication(
            project_id=project_id,
            applicant_name=applicant_name,
            purpose=purpose,
            requested_amount=requested_amount,
            status='pending_approval',
            application_date=date.today(),
            **kwargs
        )
        db.session.add(application)
        db.session.commit()
        return application
    
    @staticmethod
    def freeze_budget_for_application(application_id):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        if application.status != 'pending_approval':
            raise ValueError("只有待审批状态的申请才能冻结预算")
        
        project = DonationProject.query.get(application.project_id)
        if not project:
            raise ValueError(f"关联的项目不存在")
        
        available = project.available_balance
        requested = application.requested_amount
        
        if requested > available:
            raise ValueError(
                f"申请金额 ({requested}) 超过项目可用余额 ({available})，无法冻结"
            )
        
        project.frozen_amount += requested
        application.status = 'frozen'
        db.session.commit()
        return application
    
    @staticmethod
    def approve_application(application_id, approved_amount=None, reviewer_name=None, review_comments=None):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        if application.status not in ['pending_approval', 'frozen']:
            raise ValueError("只有待审批或已冻结状态的申请才能审批")
        
        project = DonationProject.query.get(application.project_id)
        if not project:
            raise ValueError(f"关联的项目不存在")
        
        if approved_amount is None:
            approved_amount = application.requested_amount
        
        if approved_amount <= 0:
            raise ValueError("批准金额必须大于0")
        
        if application.status == 'pending_approval':
            available = project.available_balance
            if approved_amount > available:
                raise ValueError(
                    f"批准金额 ({approved_amount}) 超过项目可用余额 ({available})，超支禁止拨付"
                )
        else:
            if approved_amount > application.requested_amount:
                raise ValueError(
                    f"批准金额 ({approved_amount}) 不能超过申请金额 ({application.requested_amount})"
                )
        
        if application.status == 'frozen':
            project.frozen_amount -= application.requested_amount
        
        project.used_amount += approved_amount
        
        application.approved_amount = approved_amount
        application.status = 'approved'
        application.review_date = date.today()
        application.reviewer_name = reviewer_name
        application.review_comments = review_comments
        
        db.session.commit()
        return application
    
    @staticmethod
    def reject_application(application_id, reviewer_name=None, review_comments=None):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        if application.status not in ['pending_approval', 'frozen']:
            raise ValueError("只有待审批或已冻结状态的申请才能拒绝")
        
        project = DonationProject.query.get(application.project_id)
        
        if application.status == 'frozen' and project:
            project.frozen_amount -= application.requested_amount
        
        application.status = 'rejected'
        application.review_date = date.today()
        application.reviewer_name = reviewer_name
        application.review_comments = review_comments
        
        db.session.commit()
        return application
    
    @staticmethod
    def disburse_funds(application_id, disbursement_date=None, disbursement_reference=None):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        if application.status != 'approved':
            raise ValueError("只有已审批通过的申请才能拨付")
        
        application.status = 'disbursed'
        application.disbursement_date = disbursement_date or date.today()
        application.disbursement_reference = disbursement_reference
        
        db.session.commit()
        return application
    
    @staticmethod
    def get_applications_by_project(project_id, status=None, page=1, per_page=20):
        query = FundApplication.query.filter_by(project_id=project_id)
        if status:
            query = query.filter_by(status=status)
        query = query.order_by(FundApplication.application_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_application_by_id(application_id):
        return FundApplication.query.get(application_id)
    
    @staticmethod
    def get_project_statistics(project_id):
        project = DonationProject.query.get(project_id)
        if not project:
            raise ValueError(f"捐赠项目 {project_id} 不存在")
        
        donations_count = Donation.query.filter_by(
            project_id=project_id, 
            status='confirmed'
        ).count()
        
        total_donations = db.session.query(
            db.func.coalesce(db.func.sum(Donation.amount), 0)
        ).filter_by(
            project_id=project_id,
            status='confirmed'
        ).scalar()
        
        applications = FundApplication.query.filter_by(project_id=project_id).all()
        approved_count = sum(1 for a in applications if a.status in ['approved', 'disbursed'])
        pending_count = sum(1 for a in applications if a.status in ['pending_approval', 'frozen'])
        
        total_approved = db.session.query(
            db.func.coalesce(db.func.sum(FundApplication.approved_amount), 0)
        ).filter(
            FundApplication.project_id == project_id,
            FundApplication.status.in_(['approved', 'disbursed'])
        ).scalar()
        
        return {
            'project_id': project.id,
            'project_name': project.name,
            'total_budget': project.total_budget,
            'used_amount': project.used_amount,
            'frozen_amount': project.frozen_amount,
            'available_balance': project.available_balance,
            'donations_count': donations_count,
            'total_donations': total_donations,
            'total_applications': len(applications),
            'approved_count': approved_count,
            'pending_count': pending_count,
            'total_approved_amount': total_approved
        }
