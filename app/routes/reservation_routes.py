from flask import Blueprint, request, jsonify
from datetime import date, datetime, time
from app import db
from app.services.reservation_service import ReservationService, ActivityService

reservation_bp = Blueprint('reservation', __name__, url_prefix='/api/reservations')

@reservation_bp.route('/venues', methods=['GET'])
def list_venues():
    is_active = request.args.get('is_active')
    if is_active is not None:
        is_active = is_active.lower() == 'true'
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ReservationService.get_all_venues(
        is_active=is_active,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'venues': [v.to_dict() for v in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@reservation_bp.route('/venues/available', methods=['GET'])
def list_available_venues():
    reservation_date_str = request.args.get('date')
    start_time_str = request.args.get('start_time')
    end_time_str = request.args.get('end_time')
    alumni_graduation_year = request.args.get('graduation_year', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if not all([reservation_date_str, start_time_str, end_time_str]):
        return jsonify({'error': '缺少日期或时间参数'}), 400
    
    try:
        reservation_date = date.fromisoformat(reservation_date_str)
        start_time = datetime.strptime(start_time_str, '%H:%M').time()
        end_time = datetime.strptime(end_time_str, '%H:%M').time()
    except ValueError as e:
        return jsonify({'error': f'日期或时间格式错误: {str(e)}'}), 400
    
    pagination = ReservationService.get_available_venues(
        reservation_date=reservation_date,
        start_time=start_time,
        end_time=end_time,
        alumni_graduation_year=alumni_graduation_year,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'venues': [v.to_dict() for v in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@reservation_bp.route('/venues/<int:venue_id>', methods=['GET'])
def get_venue(venue_id):
    venue = ReservationService.get_venue_by_id(venue_id)
    if not venue:
        return jsonify({'error': '场地不存在'}), 404
    return jsonify(venue.to_dict())

@reservation_bp.route('/venues', methods=['POST'])
def create_venue():
    data = request.get_json()
    
    required_fields = ['name', 'location']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        venue = ReservationService.create_venue(
            name=data['name'],
            location=data['location'],
            capacity=data.get('capacity'),
            venue_type=data.get('venue_type'),
            priority_level=data.get('priority_level', 'normal'),
            min_graduation_year=data.get('min_graduation_year'),
            max_graduation_year=data.get('max_graduation_year'),
            is_active=data.get('is_active', True),
            amenities=data.get('amenities')
        )
        return jsonify(venue.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@reservation_bp.route('/venues/<int:venue_id>/check-eligibility', methods=['POST'])
def check_venue_eligibility(venue_id):
    data = request.get_json()
    graduation_year = data.get('graduation_year')
    
    if graduation_year is None:
        return jsonify({'error': '缺少毕业年份参数'}), 400
    
    try:
        eligible, message = ReservationService.check_venue_eligibility(
            venue_id,
            alumni_graduation_year=graduation_year
        )
        return jsonify({
            'eligible': eligible,
            'message': message
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/venues/<int:venue_id>/statistics', methods=['GET'])
def get_venue_statistics(venue_id):
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    
    start_date = date.fromisoformat(start_date_str) if start_date_str else None
    end_date = date.fromisoformat(end_date_str) if end_date_str else None
    
    try:
        stats = ReservationService.get_venue_statistics(
            venue_id,
            start_date=start_date,
            end_date=end_date
        )
        return jsonify(stats)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('', methods=['GET'])
def list_reservations():
    venue_id = request.args.get('venue_id', type=int)
    alumni_id = request.args.get('alumni_id', type=int)
    status = request.args.get('status')
    date_str = request.args.get('date')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    reservation_date = date.fromisoformat(date_str) if date_str else None
    
    if venue_id:
        pagination = ReservationService.get_reservations_by_venue(
            venue_id=venue_id,
            date=reservation_date,
            status=status,
            page=page,
            per_page=per_page
        )
    elif alumni_id:
        pagination = ReservationService.get_reservations_by_alumni(
            alumni_id=alumni_id,
            status=status,
            page=page,
            per_page=per_page
        )
    else:
        return jsonify({'error': '请提供venue_id或alumni_id参数'}), 400
    
    return jsonify({
        'reservations': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@reservation_bp.route('/upcoming', methods=['GET'])
def list_upcoming():
    hours_ahead = request.args.get('hours_ahead', 24, type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ReservationService.get_upcoming_reservations(
        hours_ahead=hours_ahead,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'reservations': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@reservation_bp.route('/<int:reservation_id>', methods=['GET'])
def get_reservation(reservation_id):
    reservation = ReservationService.get_reservation_by_id(reservation_id)
    if not reservation:
        return jsonify({'error': '预约记录不存在'}), 404
    return jsonify(reservation.to_dict())

@reservation_bp.route('/qr/<qr_code>', methods=['GET'])
def get_reservation_by_qr(qr_code):
    reservation = ReservationService.get_reservation_by_qr(qr_code)
    if not reservation:
        return jsonify({'error': '无效的二维码'}), 404
    return jsonify(reservation.to_dict())

@reservation_bp.route('', methods=['POST'])
def create_reservation():
    data = request.get_json()
    
    required_fields = ['venue_id', 'organizer_name', 'event_name', 'reservation_date', 'start_time', 'end_time']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        reservation_date = date.fromisoformat(data['reservation_date'])
        
        reservation = ReservationService.create_reservation(
            venue_id=data['venue_id'],
            organizer_name=data['organizer_name'],
            event_name=data['event_name'],
            reservation_date=reservation_date,
            start_time=data['start_time'],
            end_time=data['end_time'],
            alumni_id=data.get('alumni_id'),
            organizer_phone=data.get('organizer_phone'),
            event_type=data.get('event_type'),
            participants_count=data.get('participants_count'),
            purpose=data.get('purpose')
        )
        return jsonify(reservation.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@reservation_bp.route('/<int:reservation_id>/confirm', methods=['POST'])
def confirm_reservation(reservation_id):
    try:
        reservation = ReservationService.confirm_reservation(reservation_id)
        return jsonify(reservation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/<int:reservation_id>/cancel', methods=['POST'])
def cancel_reservation(reservation_id):
    data = request.get_json() or {}
    reason = data.get('reason')
    
    try:
        reservation = ReservationService.cancel_reservation(reservation_id, reason)
        return jsonify(reservation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/<int:reservation_id>/check-in', methods=['POST'])
def check_in(reservation_id):
    try:
        reservation = ReservationService.check_in(reservation_id)
        return jsonify(reservation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/check-in/qr/<qr_code>', methods=['POST'])
def check_in_by_qr(qr_code):
    try:
        reservation = ReservationService.check_in_by_qr(qr_code)
        return jsonify(reservation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/<int:reservation_id>/check-out', methods=['POST'])
def check_out(reservation_id):
    try:
        reservation = ReservationService.check_out(reservation_id)
        return jsonify(reservation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/activities', methods=['GET'])
def list_activities():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ActivityService.get_public_activities(
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'activities': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@reservation_bp.route('/activities/<int:activity_id>', methods=['GET'])
def get_activity(activity_id):
    activity = ActivityService.get_activity_by_id(activity_id)
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    return jsonify(activity.to_dict())

@reservation_bp.route('/activities', methods=['POST'])
def create_activity():
    data = request.get_json()
    
    if 'name' not in data:
        return jsonify({'error': '缺少活动名称'}), 400
    
    try:
        start_date = date.fromisoformat(data['start_date']) if data.get('start_date') else None
        end_date = date.fromisoformat(data['end_date']) if data.get('end_date') else None
        registration_deadline = date.fromisoformat(data['registration_deadline']) if data.get('registration_deadline') else None
        
        activity = ActivityService.create_activity(
            name=data['name'],
            activity_type=data.get('activity_type'),
            description=data.get('description'),
            start_date=start_date,
            end_date=end_date,
            location=data.get('location'),
            max_participants=data.get('max_participants'),
            registration_deadline=registration_deadline,
            is_public=data.get('is_public', True),
            target_graduation_years=data.get('target_graduation_years'),
            status=data.get('status', 'draft'),
            organizer=data.get('organizer'),
            contact_phone=data.get('contact_phone'),
            contact_email=data.get('contact_email')
        )
        return jsonify(activity.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@reservation_bp.route('/activities/<int:activity_id>/register', methods=['POST'])
def register_activity(activity_id):
    data = request.get_json()
    
    if 'alumni_id' not in data:
        return jsonify({'error': '缺少校友ID'}), 400
    
    try:
        participation = ActivityService.register_activity(
            activity_id=activity_id,
            alumni_id=data['alumni_id'],
            guests_count=data.get('guests_count', 0),
            special_requests=data.get('special_requests')
        )
        return jsonify(participation.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@reservation_bp.route('/activities/<int:activity_id>/check-in', methods=['POST'])
def activity_check_in(activity_id):
    data = request.get_json()
    
    if 'alumni_id' not in data:
        return jsonify({'error': '缺少校友ID'}), 400
    
    try:
        participation = ActivityService.activity_check_in(
            activity_id=activity_id,
            alumni_id=data['alumni_id']
        )
        return jsonify(participation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@reservation_bp.route('/activities/<int:activity_id>/participants', methods=['GET'])
def get_activity_participants(activity_id):
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ActivityService.get_activity_participants(
        activity_id=activity_id,
        status=status,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'participants': [p.to_dict() for p in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })
