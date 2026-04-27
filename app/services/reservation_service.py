from datetime import datetime, date, time, timedelta
import uuid
from app import db
from app.models import Venue, Reservation, Alumni, Activity, ActivityParticipation

class ReservationService:
    
    @staticmethod
    def create_venue(name, location, capacity=None, venue_type=None, 
                     priority_level='normal', min_graduation_year=None, 
                     max_graduation_year=None, is_active=True, **kwargs):
        venue = Venue(
            name=name,
            location=location,
            capacity=capacity,
            venue_type=venue_type,
            priority_level=priority_level,
            min_graduation_year=min_graduation_year,
            max_graduation_year=max_graduation_year,
            is_active=is_active,
            **kwargs
        )
        db.session.add(venue)
        db.session.commit()
        return venue
    
    @staticmethod
    def get_venue_by_id(venue_id):
        return Venue.query.get(venue_id)
    
    @staticmethod
    def get_available_venues(reservation_date, start_time, end_time, 
                             alumni_graduation_year=None, page=1, per_page=20):
        query = Venue.query.filter_by(is_active=True)
        
        if alumni_graduation_year is not None:
            query = query.filter(
                db.or_(
                    db.and_(
                        Venue.min_graduation_year.is_(None),
                        Venue.max_graduation_year.is_(None)
                    ),
                    db.and_(
                        Venue.min_graduation_year <= alumni_graduation_year,
                        Venue.max_graduation_year >= alumni_graduation_year
                    ),
                    db.and_(
                        Venue.min_graduation_year.is_(None),
                        Venue.max_graduation_year >= alumni_graduation_year
                    ),
                    db.and_(
                        Venue.min_graduation_year <= alumni_graduation_year,
                        Venue.max_graduation_year.is_(None)
                    )
                )
            )
        
        conflicting_reservations = Reservation.query.filter(
            Reservation.reservation_date == reservation_date,
            Reservation.status.in_(['pending', 'confirmed', 'checked_in']),
            db.or_(
                db.and_(
                    Reservation.start_time <= start_time,
                    Reservation.end_time > start_time
                ),
                db.and_(
                    Reservation.start_time < end_time,
                    Reservation.end_time >= end_time
                ),
                db.and_(
                    Reservation.start_time >= start_time,
                    Reservation.end_time <= end_time
                )
            )
        ).all()
        
        conflicting_venue_ids = {r.venue_id for r in conflicting_reservations}
        
        if conflicting_venue_ids:
            query = query.filter(Venue.id.notin_(conflicting_venue_ids))
        
        query = query.order_by(
            db.case(
                (Venue.priority_level == 'high', 1),
                (Venue.priority_level == 'normal', 2),
                (Venue.priority_level == 'low', 3),
                else_=4
            ),
            Venue.name
        )
        
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_all_venues(is_active=None, page=1, per_page=20):
        query = Venue.query
        if is_active is not None:
            query = query.filter_by(is_active=is_active)
        query = query.order_by(Venue.name)
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def check_venue_eligibility(venue_id, alumni_graduation_year):
        venue = Venue.query.get(venue_id)
        if not venue:
            raise ValueError(f"场地 {venue_id} 不存在")
        
        if not venue.is_active:
            return False, "该场地当前不可用"
        
        if venue.min_graduation_year is not None and venue.max_graduation_year is not None:
            if not (venue.min_graduation_year <= alumni_graduation_year <= venue.max_graduation_year):
                return False, f"该场地仅对 {venue.min_graduation_year}-{venue.max_graduation_year} 届校友开放"
        elif venue.min_graduation_year is not None:
            if alumni_graduation_year < venue.min_graduation_year:
                return False, f"该场地仅对 {venue.min_graduation_year} 年及以后毕业的校友开放"
        elif venue.max_graduation_year is not None:
            if alumni_graduation_year > venue.max_graduation_year:
                return False, f"该场地仅对 {venue.max_graduation_year} 年及以前毕业的校友开放"
        
        return True, "符合预约条件"
    
    @staticmethod
    def create_reservation(venue_id, organizer_name, event_name, reservation_date, 
                           start_time, end_time, alumni_id=None, **kwargs):
        venue = Venue.query.get(venue_id)
        if not venue:
            raise ValueError(f"场地 {venue_id} 不存在")
        
        if not venue.is_active:
            raise ValueError(f"场地 {venue.name} 当前不可用")
        
        if alumni_id:
            alumni = Alumni.query.get(alumni_id)
            if alumni:
                eligible, message = ReservationService.check_venue_eligibility(
                    venue_id, alumni.graduation_year
                )
                if not eligible:
                    raise ValueError(message)
        
        if isinstance(start_time, str):
            start_time = datetime.strptime(start_time, '%H:%M').time()
        if isinstance(end_time, str):
            end_time = datetime.strptime(end_time, '%H:%M').time()
        
        if start_time >= end_time:
            raise ValueError("结束时间必须晚于开始时间")
        
        conflict = Reservation.query.filter(
            Reservation.venue_id == venue_id,
            Reservation.reservation_date == reservation_date,
            Reservation.status.in_(['pending', 'confirmed', 'checked_in']),
            db.or_(
                db.and_(
                    Reservation.start_time <= start_time,
                    Reservation.end_time > start_time
                ),
                db.and_(
                    Reservation.start_time < end_time,
                    Reservation.end_time >= end_time
                ),
                db.and_(
                    Reservation.start_time >= start_time,
                    Reservation.end_time <= end_time
                )
            )
        ).first()
        
        if conflict:
            raise ValueError(
                f"该场地在 {reservation_date} {start_time}-{end_time} 已有预约冲突"
            )
        
        qr_code = ReservationService._generate_qr_code()
        
        reservation = Reservation(
            venue_id=venue_id,
            alumni_id=alumni_id,
            organizer_name=organizer_name,
            event_name=event_name,
            reservation_date=reservation_date,
            start_time=start_time,
            end_time=end_time,
            status='pending',
            qr_code=qr_code,
            **kwargs
        )
        db.session.add(reservation)
        db.session.commit()
        return reservation
    
    @staticmethod
    def _generate_qr_code():
        return f"RES-{uuid.uuid4().hex[:16].upper()}"
    
    @staticmethod
    def get_reservation_by_id(reservation_id):
        return Reservation.query.get(reservation_id)
    
    @staticmethod
    def get_reservation_by_qr(qr_code):
        return Reservation.query.filter_by(qr_code=qr_code).first()
    
    @staticmethod
    def confirm_reservation(reservation_id):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ValueError(f"预约记录 {reservation_id} 不存在")
        
        if reservation.status != 'pending':
            raise ValueError(f"该预约状态为 {reservation.status}，无法确认")
        
        reservation.status = 'confirmed'
        reservation.updated_at = datetime.utcnow()
        db.session.commit()
        return reservation
    
    @staticmethod
    def cancel_reservation(reservation_id, reason=None):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ValueError(f"预约记录 {reservation_id} 不存在")
        
        if reservation.status in ['checked_in', 'completed']:
            raise ValueError(f"该预约已签到或完成，无法取消")
        
        reservation.status = 'cancelled'
        if reason:
            reservation.notes = (reservation.notes or '') + f"\n取消原因: {reason}"
        reservation.updated_at = datetime.utcnow()
        db.session.commit()
        return reservation
    
    @staticmethod
    def check_in(reservation_id, check_in_time=None):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ValueError(f"预约记录 {reservation_id} 不存在")
        
        if reservation.status not in ['confirmed', 'pending']:
            raise ValueError(f"该预约状态为 {reservation.status}，无法签到")
        
        if check_in_time is None:
            check_in_time = datetime.utcnow()
        
        reservation.check_in_time = check_in_time
        reservation.status = 'checked_in'
        reservation.updated_at = datetime.utcnow()
        db.session.commit()
        return reservation
    
    @staticmethod
    def check_in_by_qr(qr_code):
        reservation = ReservationService.get_reservation_by_qr(qr_code)
        if not reservation:
            raise ValueError(f"无效的二维码: {qr_code}")
        
        return ReservationService.check_in(reservation.id)
    
    @staticmethod
    def check_out(reservation_id, check_out_time=None):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ValueError(f"预约记录 {reservation_id} 不存在")
        
        if reservation.status != 'checked_in':
            raise ValueError(f"该预约状态为 {reservation.status}，无法签出")
        
        if check_out_time is None:
            check_out_time = datetime.utcnow()
        
        reservation.check_out_time = check_out_time
        
        if reservation.check_in_time:
            duration = check_out_time - reservation.check_in_time
            reservation.actual_duration_minutes = int(duration.total_seconds() / 60)
        
        reservation.status = 'completed'
        reservation.updated_at = datetime.utcnow()
        db.session.commit()
        return reservation
    
    @staticmethod
    def get_reservations_by_venue(venue_id, date=None, status=None, page=1, per_page=20):
        query = Reservation.query.filter_by(venue_id=venue_id)
        
        if date:
            query = query.filter_by(reservation_date=date)
        if status:
            query = query.filter_by(status=status)
        
        query = query.order_by(Reservation.reservation_date.desc(), Reservation.start_time)
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_reservations_by_alumni(alumni_id, status=None, page=1, per_page=20):
        query = Reservation.query.filter_by(alumni_id=alumni_id)
        
        if status:
            query = query.filter_by(status=status)
        
        query = query.order_by(Reservation.reservation_date.desc(), Reservation.start_time)
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_upcoming_reservations(hours_ahead=24, page=1, per_page=20):
        now = datetime.utcnow()
        cutoff = now + timedelta(hours=hours_ahead)
        today = date.today()
        
        query = Reservation.query.filter(
            Reservation.status.in_(['pending', 'confirmed']),
            Reservation.reservation_date >= today,
            Reservation.reservation_date <= cutoff.date()
        ).order_by(Reservation.reservation_date, Reservation.start_time)
        
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_venue_statistics(venue_id, start_date=None, end_date=None):
        venue = Venue.query.get(venue_id)
        if not venue:
            raise ValueError(f"场地 {venue_id} 不存在")
        
        query = Reservation.query.filter_by(venue_id=venue_id)
        
        if start_date:
            query = query.filter(Reservation.reservation_date >= start_date)
        if end_date:
            query = query.filter(Reservation.reservation_date <= end_date)
        
        total_reservations = query.count()
        
        completed = query.filter_by(status='completed').all()
        total_duration = sum(r.actual_duration_minutes or 0 for r in completed)
        
        by_status = db.session.query(
            Reservation.status,
            db.func.count(Reservation.id).label('count')
        ).filter(
            Reservation.venue_id == venue_id
        ).group_by(Reservation.status).all()
        
        return {
            'venue_id': venue.id,
            'venue_name': venue.name,
            'total_reservations': total_reservations,
            'total_usage_minutes': total_duration,
            'by_status': [{'status': s, 'count': c} for s, c in by_status]
        }


class ActivityService:
    
    @staticmethod
    def create_activity(name, **kwargs):
        activity = Activity(
            name=name,
            status='draft',
            **kwargs
        )
        db.session.add(activity)
        db.session.commit()
        return activity
    
    @staticmethod
    def get_activity_by_id(activity_id):
        return Activity.query.get(activity_id)
    
    @staticmethod
    def get_public_activities(page=1, per_page=20):
        query = Activity.query.filter_by(
            is_public=True,
            status='published'
        ).order_by(Activity.start_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def register_activity(activity_id, alumni_id, guests_count=0, special_requests=None):
        activity = Activity.query.get(activity_id)
        if not activity:
            raise ValueError(f"活动 {activity_id} 不存在")
        
        if activity.status != 'published':
            raise ValueError(f"活动 {activity.name} 未开放报名")
        
        today = date.today()
        if activity.registration_deadline and today > activity.registration_deadline:
            raise ValueError(f"活动报名已截止 (截止日期: {activity.registration_deadline})")
        
        existing = ActivityParticipation.query.filter_by(
            activity_id=activity_id,
            alumni_id=alumni_id
        ).first()
        if existing:
            raise ValueError("您已报名该活动")
        
        alumni = Alumni.query.get(alumni_id)
        if alumni and activity.target_graduation_years:
            target_years = [int(y.strip()) for y in activity.target_graduation_years.split(',')]
            if alumni.graduation_year not in target_years:
                raise ValueError(f"该活动仅对 {activity.target_graduation_years} 届校友开放")
        
        if activity.max_participants:
            current_count = ActivityParticipation.query.filter_by(
                activity_id=activity_id,
                status='registered'
            ).count()
            if current_count >= activity.max_participants:
                raise ValueError("活动报名人数已满")
        
        participation = ActivityParticipation(
            activity_id=activity_id,
            alumni_id=alumni_id,
            guests_count=guests_count,
            special_requests=special_requests,
            status='registered',
            registration_date=today
        )
        db.session.add(participation)
        db.session.commit()
        return participation
    
    @staticmethod
    def activity_check_in(activity_id, alumni_id):
        participation = ActivityParticipation.query.filter_by(
            activity_id=activity_id,
            alumni_id=alumni_id
        ).first()
        
        if not participation:
            raise ValueError("未找到该校友的报名记录")
        
        if participation.status != 'registered':
            raise ValueError(f"报名状态为 {participation.status}，无法签到")
        
        participation.check_in_time = datetime.utcnow()
        participation.status = 'checked_in'
        db.session.commit()
        return participation
    
    @staticmethod
    def get_activity_participants(activity_id, status=None, page=1, per_page=20):
        query = ActivityParticipation.query.filter_by(activity_id=activity_id)
        
        if status:
            query = query.filter_by(status=status)
        
        query = query.order_by(ActivityParticipation.registration_date)
        return query.paginate(page=page, per_page=per_page, error_out=False)
