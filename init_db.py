from app import create_app, db
from app.models import User, Alumni, DonationProject, Donation, FundApplication, \
    Achievement, Venue, Reservation, Activity, ActivityParticipation, Notification, Todo
from werkzeug.security import generate_password_hash
from datetime import date, datetime

app = create_app()

with app.app_context():
    db.create_all()
    print("数据库表创建成功!")
    
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin = User(
            username='admin',
            email='admin@alumni.edu',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("管理员用户创建成功!")
        print(f"用户名: admin, 密码: admin123")
    
    venue1 = Venue.query.filter_by(name='校友活动中心A').first()
    if not venue1:
        venue1 = Venue(
            name='校友活动中心A',
            location='学校主楼一层',
            capacity=100,
            venue_type='会议室',
            priority_level='high',
            is_active=True,
            amenities='投影仪、音响、白板'
        )
        venue2 = Venue(
            name='多功能报告厅',
            location='图书馆五层',
            capacity=300,
            venue_type='报告厅',
            priority_level='high',
            is_active=True,
            amenities='LED大屏、专业音响、舞台灯光'
        )
        venue3 = Venue(
            name='小型会议室B',
            location='行政楼三层',
            capacity=20,
            venue_type='会议室',
            priority_level='normal',
            min_graduation_year=2000,
            max_graduation_year=2010,
            is_active=True,
            amenities='投影仪、白板'
        )
        db.session.add_all([venue1, venue2, venue3])
        db.session.commit()
        print("测试场地数据创建成功!")
    
    project1 = DonationProject.query.filter_by(name='校友奖助学金').first()
    if not project1:
        project1 = DonationProject(
            name='校友奖助学金',
            description='用于资助品学兼优的家庭经济困难学生',
            total_budget=500000.0,
            status='active',
            start_date=date(2024, 1, 1),
            end_date=date(2026, 12, 31)
        )
        project2 = DonationProject(
            name='校园建设基金',
            description='用于校园基础设施建设和改善',
            total_budget=2000000.0,
            status='active',
            start_date=date(2024, 1, 1)
        )
        db.session.add_all([project1, project2])
        db.session.commit()
        print("测试捐赠项目数据创建成功!")
    
    print("\n初始化完成!")
