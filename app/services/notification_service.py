from datetime import datetime, date, timedelta
from app import db
from app.models import Notification, Todo, Alumni, User, Activity, FundApplication, Achievement, Reservation

class NotificationService:
    
    NOTIFICATION_TYPES = {
        'alumni_day': '校友日通知',
        'donation_thanks': '捐赠鸣谢',
        'registration_deadline': '返校报名截止提醒',
        'activity_reminder': '活动提醒',
        'fund_approved': '资助申请审批通过',
        'fund_rejected': '资助申请审批拒绝',
        'achievement_approved': '成果审核通过',
        'achievement_rejected': '成果审核拒绝',
        'reservation_confirmed': '预约确认',
        'reservation_reminder': '预约提醒',
        'system': '系统通知',
        'todo': '待办事项'
    }
    
    CHANNELS = ['site', 'email', 'sms', 'all']
    
    @staticmethod
    def create_notification(alumni_id, notification_type, title, content, 
                            channel='site', reference_id=None, reference_type=None,
                            recipient_email=None, recipient_phone=None, scheduled_time=None):
        if notification_type not in NotificationService.NOTIFICATION_TYPES:
            raise ValueError(f"无效的通知类型: {notification_type}")
        
        if channel not in NotificationService.CHANNELS:
            raise ValueError(f"无效的通知渠道: {channel}")
        
        notification = Notification(
            alumni_id=alumni_id,
            notification_type=notification_type,
            title=title,
            content=content,
            channel=channel,
            reference_id=reference_id,
            reference_type=reference_type,
            recipient_email=recipient_email,
            recipient_phone=recipient_phone,
            scheduled_time=scheduled_time,
            delivery_status='pending',
            is_read=False
        )
        db.session.add(notification)
        db.session.commit()
        return notification
    
    @staticmethod
    def send_donation_thanks(alumni_id, donation_id, amount, project_name=None):
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        title = "感谢您的爱心捐赠"
        content = f"亲爱的{alumni.name}校友：\n\n"
        content += f"感谢您对母校的慷慨捐赠！\n\n"
        content += f"捐赠金额：¥{amount:,.2f}\n"
        if project_name:
            content += f"捐赠项目：{project_name}\n"
        content += "\n您的善举将帮助更多学子实现梦想，母校因您而骄傲！\n\n"
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=alumni_id,
            notification_type='donation_thanks',
            title=title,
            content=content,
            channel='all',
            reference_id=donation_id,
            reference_type='donation',
            recipient_email=alumni.email_verified
        )
    
    @staticmethod
    def send_alumni_day_notification(alumni_id, activity_id, activity_name, activity_date, location):
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        title = f"校友日活动邀请：{activity_name}"
        content = f"亲爱的{alumni.name}校友：\n\n"
        content += f"诚挚邀请您参加母校{alumni.graduation_year}届校友日活动！\n\n"
        content += f"活动名称：{activity_name}\n"
        content += f"活动日期：{activity_date}\n"
        content += f"活动地点：{location}\n\n"
        content += "期待与您相聚，共忆青春岁月！\n\n"
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=alumni_id,
            notification_type='alumni_day',
            title=title,
            content=content,
            channel='all',
            reference_id=activity_id,
            reference_type='activity',
            recipient_email=alumni.email_verified
        )
    
    @staticmethod
    def send_registration_deadline_reminder(alumni_id, activity_id, activity_name, deadline_date):
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        title = f"报名截止提醒：{activity_name}"
        content = f"亲爱的{alumni.name}校友：\n\n"
        content += f"您报名的\"{activity_name}\"活动报名即将截止！\n\n"
        content += f"截止日期：{deadline_date}\n\n"
        content += "请尽快完成报名确认，以免错过参与机会。\n\n"
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=alumni_id,
            notification_type='registration_deadline',
            title=title,
            content=content,
            channel='all',
            reference_id=activity_id,
            reference_type='activity',
            recipient_email=alumni.email_verified
        )
    
    @staticmethod
    def send_achievement_notification(achievement_id, is_approved, review_comments=None):
        achievement = Achievement.query.get(achievement_id)
        if not achievement:
            raise ValueError(f"成果记录 {achievement_id} 不存在")
        
        alumni = Alumni.query.get(achievement.alumni_id)
        if not alumni:
            raise ValueError(f"校友 {achievement.alumni_id} 不存在")
        
        if is_approved:
            notification_type = 'achievement_approved'
            title = "成果审核通过通知"
            content = f"亲爱的{alumni.name}校友：\n\n"
            content += f"恭喜！您提交的\"{achievement.title}\"成果已通过审核。\n\n"
            content += "该成果已正式收录至校友荣誉档案。\n\n"
        else:
            notification_type = 'achievement_rejected'
            title = "成果审核结果通知"
            content = f"亲爱的{alumni.name}校友：\n\n"
            content += f"您提交的\"{achievement.title}\"成果审核未通过。\n\n"
        
        if review_comments:
            content += f"审核意见：{review_comments}\n\n"
        
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=achievement.alumni_id,
            notification_type=notification_type,
            title=title,
            content=content,
            channel='site',
            reference_id=achievement_id,
            reference_type='achievement',
            recipient_email=alumni.email_verified
        )
    
    @staticmethod
    def send_fund_application_notification(application_id, is_approved, approved_amount=None, review_comments=None):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        if is_approved:
            notification_type = 'fund_approved'
            title = "资助申请审批通过"
            content = f"您好，\n\n"
            content += f"您提交的\"{application.purpose}\"资助申请已通过审批。\n\n"
            if approved_amount:
                content += f"批准金额：¥{approved_amount:,.2f}\n\n"
        else:
            notification_type = 'fund_rejected'
            title = "资助申请审批结果"
            content = f"您好，\n\n"
            content += f"您提交的\"{application.purpose}\"资助申请未通过审批。\n\n"
        
        if review_comments:
            content += f"审批意见：{review_comments}\n\n"
        
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=None,
            notification_type=notification_type,
            title=title,
            content=content,
            channel='site',
            reference_id=application_id,
            reference_type='fund_application'
        )
    
    @staticmethod
    def send_reservation_reminder(reservation_id, hours_before=24):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ValueError(f"预约记录 {reservation_id} 不存在")
        
        if reservation.alumni_id:
            alumni = Alumni.query.get(reservation.alumni_id)
            alumni_name = alumni.name if alumni else reservation.organizer_name
            alumni_email = alumni.email_verified if alumni else None
        else:
            alumni_name = reservation.organizer_name
            alumni_email = None
        
        title = f"预约提醒：{reservation.event_name}"
        content = f"亲爱的{alumni_name}：\n\n"
        content += f"您预约的\"{reservation.event_name}\"活动即将开始。\n\n"
        content += f"预约日期：{reservation.reservation_date}\n"
        content += f"预约时间：{reservation.start_time} - {reservation.end_time}\n\n"
        content += f"签到二维码：{reservation.qr_code}\n\n"
        content += "请准时到场，使用二维码签到。\n\n"
        content += "此致\n敬礼\n\n校友总会"
        
        return NotificationService.create_notification(
            alumni_id=reservation.alumni_id,
            notification_type='reservation_reminder',
            title=title,
            content=content,
            channel='all',
            reference_id=reservation_id,
            reference_type='reservation',
            recipient_email=alumni_email
        )
    
    @staticmethod
    def batch_send_to_graduation_year(graduation_year, notification_type, title, content, 
                                       reference_id=None, reference_type=None):
        alumni_list = Alumni.query.filter_by(
            graduation_year=graduation_year,
            is_active=True
        ).all()
        
        notifications = []
        for alumni in alumni_list:
            notification = Notification(
                alumni_id=alumni.id,
                notification_type=notification_type,
                title=title,
                content=content,
                channel='all',
                reference_id=reference_id,
                reference_type=reference_type,
                recipient_email=alumni.email_verified,
                delivery_status='pending',
                is_read=False
            )
            notifications.append(notification)
        
        db.session.bulk_save_objects(notifications)
        db.session.commit()
        return len(notifications)
    
    @staticmethod
    def get_notifications(alumni_id=None, is_read=None, notification_type=None, 
                          page=1, per_page=20):
        query = Notification.query
        
        if alumni_id:
            query = query.filter_by(alumni_id=alumni_id)
        if is_read is not None:
            query = query.filter_by(is_read=is_read)
        if notification_type:
            query = query.filter_by(notification_type=notification_type)
        
        query = query.order_by(Notification.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def mark_as_read(notification_id):
        notification = Notification.query.get(notification_id)
        if not notification:
            raise ValueError(f"通知 {notification_id} 不存在")
        
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        db.session.commit()
        return notification
    
    @staticmethod
    def mark_all_as_read(alumni_id):
        notifications = Notification.query.filter_by(
            alumni_id=alumni_id,
            is_read=False
        ).all()
        
        for notification in notifications:
            notification.is_read = True
            notification.read_at = datetime.utcnow()
        
        db.session.commit()
        return len(notifications)
    
    @staticmethod
    def get_unread_count(alumni_id):
        return Notification.query.filter_by(
            alumni_id=alumni_id,
            is_read=False
        ).count()


class TodoService:
    
    TODO_PRIORITIES = ['low', 'normal', 'high', 'urgent']
    
    @staticmethod
    def create_todo(user_id, title, description=None, priority='normal', 
                    due_date=None, reference_id=None, reference_type=None):
        if priority not in TodoService.TODO_PRIORITIES:
            raise ValueError(f"无效的优先级: {priority}")
        
        todo = Todo(
            user_id=user_id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            reference_id=reference_id,
            reference_type=reference_type,
            status='pending'
        )
        db.session.add(todo)
        db.session.commit()
        return todo
    
    @staticmethod
    def create_achievement_review_todo(achievement_id, reviewer_user_id):
        achievement = Achievement.query.get(achievement_id)
        if not achievement:
            raise ValueError(f"成果记录 {achievement_id} 不存在")
        
        alumni = Alumni.query.get(achievement.alumni_id)
        alumni_name = alumni.name if alumni else '未知'
        
        title = f"审核成果：{achievement.title}"
        description = f"校友{alumni_name}提交了新的成果待审核\n"
        description += f"成果类型：{achievement.achievement_type}\n"
        if achievement.is_duplicate:
            description += "⚠️ 存在疑似重复记录，请重点关注\n"
        
        return TodoService.create_todo(
            user_id=reviewer_user_id,
            title=title,
            description=description,
            priority='high',
            reference_id=achievement_id,
            reference_type='achievement'
        )
    
    @staticmethod
    def create_fund_review_todo(application_id, reviewer_user_id):
        application = FundApplication.query.get(application_id)
        if not application:
            raise ValueError(f"资助申请 {application_id} 不存在")
        
        title = f"审批资助申请：{application.purpose[:30]}{'...' if len(application.purpose) > 30 else ''}"
        description = f"申请人：{application.applicant_name}\n"
        description += f"申请金额：¥{application.requested_amount:,.2f}\n"
        description += f"申请用途：{application.purpose}"
        
        return TodoService.create_todo(
            user_id=reviewer_user_id,
            title=title,
            description=description,
            priority='high',
            reference_id=application_id,
            reference_type='fund_application'
        )
    
    @staticmethod
    def get_todos(user_id, status=None, priority=None, page=1, per_page=20):
        query = Todo.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        if priority:
            query = query.filter_by(priority=priority)
        
        query = query.order_by(
            db.case(
                (Todo.priority == 'urgent', 1),
                (Todo.priority == 'high', 2),
                (Todo.priority == 'normal', 3),
                (Todo.priority == 'low', 4),
                else_=5
            ),
            Todo.due_date.asc().nullslast(),
            Todo.created_at.desc()
        )
        
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def complete_todo(todo_id):
        todo = Todo.query.get(todo_id)
        if not todo:
            raise ValueError(f"待办事项 {todo_id} 不存在")
        
        todo.status = 'completed'
        todo.completed_at = datetime.utcnow()
        todo.updated_at = datetime.utcnow()
        db.session.commit()
        return todo
    
    @staticmethod
    def update_todo(todo_id, **kwargs):
        todo = Todo.query.get(todo_id)
        if not todo:
            raise ValueError(f"待办事项 {todo_id} 不存在")
        
        for key, value in kwargs.items():
            if hasattr(todo, key) and key not in ['id', 'user_id', 'created_at']:
                setattr(todo, key, value)
        
        todo.updated_at = datetime.utcnow()
        db.session.commit()
        return todo
    
    @staticmethod
    def delete_todo(todo_id):
        todo = Todo.query.get(todo_id)
        if not todo:
            raise ValueError(f"待办事项 {todo_id} 不存在")
        
        db.session.delete(todo)
        db.session.commit()
        return True
    
    @staticmethod
    def get_overdue_todos(user_id):
        now = datetime.utcnow()
        return Todo.query.filter(
            Todo.user_id == user_id,
            Todo.status == 'pending',
            Todo.due_date < now
        ).order_by(Todo.due_date.asc()).all()
    
    @staticmethod
    def get_upcoming_todos(user_id, days_ahead=7):
        now = datetime.utcnow()
        cutoff = now + timedelta(days=days_ahead)
        return Todo.query.filter(
            Todo.user_id == user_id,
            Todo.status == 'pending',
            Todo.due_date >= now,
            Todo.due_date <= cutoff
        ).order_by(Todo.due_date.asc()).all()


class NotificationScheduler:
    
    @staticmethod
    def check_and_send_reminders():
        now = datetime.utcnow()
        today = date.today()
        
        pending_notifications = Notification.query.filter(
            Notification.delivery_status == 'pending',
            db.or_(
                Notification.scheduled_time.is_(None),
                Notification.scheduled_time <= now
            )
        ).all()
        
        for notification in pending_notifications:
            notification.delivery_status = 'delivered'
        
        db.session.commit()
        return len(pending_notifications)
    
    @staticmethod
    def check_activity_deadlines():
        today = date.today()
        reminder_days = 3
        
        activities = Activity.query.filter(
            Activity.status == 'published',
            Activity.registration_deadline.isnot(None),
            Activity.registration_deadline <= today + timedelta(days=reminder_days),
            Activity.registration_deadline > today
        ).all()
        
        for activity in activities:
            participations = ActivityParticipation.query.filter_by(
                activity_id=activity.id,
                status='registered'
            ).all()
            
            for participation in participations:
                NotificationService.send_registration_deadline_reminder(
                    alumni_id=participation.alumni_id,
                    activity_id=activity.id,
                    activity_name=activity.name,
                    deadline_date=activity.registration_deadline
                )
        
        return len(activities)
    
    @staticmethod
    def check_upcoming_reservations():
        today = date.today()
        tomorrow = today + timedelta(days=1)
        
        reservations = Reservation.query.filter(
            Reservation.status.in_(['pending', 'confirmed']),
            Reservation.reservation_date == tomorrow
        ).all()
        
        for reservation in reservations:
            NotificationService.send_reservation_reminder(reservation.id, hours_before=24)
        
        return len(reservations)
