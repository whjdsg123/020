from flask import Blueprint, request, jsonify
from datetime import date, datetime
from app import db
from app.services.notification_service import NotificationService, TodoService, NotificationScheduler

notification_bp = Blueprint('notification', __name__, url_prefix='/api/notifications')

@notification_bp.route('', methods=['GET'])
def list_notifications():
    alumni_id = request.args.get('alumni_id', type=int)
    is_read = request.args.get('is_read')
    if is_read is not None:
        is_read = is_read.lower() == 'true'
    notification_type = request.args.get('notification_type')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = NotificationService.get_notifications(
        alumni_id=alumni_id,
        is_read=is_read,
        notification_type=notification_type,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'notifications': [n.to_dict() for n in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@notification_bp.route('/types', methods=['GET'])
def get_notification_types():
    return jsonify({
        'types': NotificationService.NOTIFICATION_TYPES
    })

@notification_bp.route('/unread-count', methods=['GET'])
def get_unread_count():
    alumni_id = request.args.get('alumni_id', type=int)
    if not alumni_id:
        return jsonify({'error': '缺少校友ID参数'}), 400
    
    count = NotificationService.get_unread_count(alumni_id)
    return jsonify({'alumni_id': alumni_id, 'unread_count': count})

@notification_bp.route('/<int:notification_id>', methods=['GET'])
def get_notification(notification_id):
    from app.models import Notification
    notification = Notification.query.get(notification_id)
    if not notification:
        return jsonify({'error': '通知不存在'}), 404
    return jsonify(notification.to_dict())

@notification_bp.route('/<int:notification_id>/read', methods=['POST'])
def mark_as_read(notification_id):
    try:
        notification = NotificationService.mark_as_read(notification_id)
        return jsonify(notification.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@notification_bp.route('/mark-all-read', methods=['POST'])
def mark_all_as_read():
    data = request.get_json() or {}
    alumni_id = data.get('alumni_id')
    
    if not alumni_id:
        return jsonify({'error': '缺少校友ID'}), 400
    
    count = NotificationService.mark_all_as_read(alumni_id)
    return jsonify({'marked_count': count})

@notification_bp.route('/send-donation-thanks', methods=['POST'])
def send_donation_thanks():
    data = request.get_json()
    
    required_fields = ['alumni_id', 'donation_id', 'amount']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        notification = NotificationService.send_donation_thanks(
            alumni_id=data['alumni_id'],
            donation_id=data['donation_id'],
            amount=data['amount'],
            project_name=data.get('project_name')
        )
        return jsonify(notification.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/send-alumni-day', methods=['POST'])
def send_alumni_day():
    data = request.get_json()
    
    required_fields = ['alumni_id', 'activity_id', 'activity_name', 'activity_date', 'location']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        notification = NotificationService.send_alumni_day_notification(
            alumni_id=data['alumni_id'],
            activity_id=data['activity_id'],
            activity_name=data['activity_name'],
            activity_date=data['activity_date'],
            location=data['location']
        )
        return jsonify(notification.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/send-registration-reminder', methods=['POST'])
def send_registration_reminder():
    data = request.get_json()
    
    required_fields = ['alumni_id', 'activity_id', 'activity_name', 'deadline_date']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        notification = NotificationService.send_registration_deadline_reminder(
            alumni_id=data['alumni_id'],
            activity_id=data['activity_id'],
            activity_name=data['activity_name'],
            deadline_date=data['deadline_date']
        )
        return jsonify(notification.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/send-reservation-reminder', methods=['POST'])
def send_reservation_reminder():
    data = request.get_json()
    
    if 'reservation_id' not in data:
        return jsonify({'error': '缺少预约ID'}), 400
    
    try:
        notification = NotificationService.send_reservation_reminder(
            reservation_id=data['reservation_id'],
            hours_before=data.get('hours_before', 24)
        )
        return jsonify(notification.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/batch-send-by-year', methods=['POST'])
def batch_send_by_year():
    data = request.get_json()
    
    required_fields = ['graduation_year', 'notification_type', 'title', 'content']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        count = NotificationService.batch_send_to_graduation_year(
            graduation_year=data['graduation_year'],
            notification_type=data['notification_type'],
            title=data['title'],
            content=data['content'],
            reference_id=data.get('reference_id'),
            reference_type=data.get('reference_type')
        )
        return jsonify({'sent_count': count}), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/todos', methods=['GET'])
def list_todos():
    user_id = request.args.get('user_id', type=int)
    status = request.args.get('status')
    priority = request.args.get('priority')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if not user_id:
        return jsonify({'error': '缺少用户ID参数'}), 400
    
    pagination = TodoService.get_todos(
        user_id=user_id,
        status=status,
        priority=priority,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'todos': [t.to_dict() for t in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@notification_bp.route('/todos/overdue', methods=['GET'])
def get_overdue_todos():
    user_id = request.args.get('user_id', type=int)
    
    if not user_id:
        return jsonify({'error': '缺少用户ID参数'}), 400
    
    todos = TodoService.get_overdue_todos(user_id)
    return jsonify({'overdue_todos': [t.to_dict() for t in todos]})

@notification_bp.route('/todos/upcoming', methods=['GET'])
def get_upcoming_todos():
    user_id = request.args.get('user_id', type=int)
    days_ahead = request.args.get('days_ahead', 7, type=int)
    
    if not user_id:
        return jsonify({'error': '缺少用户ID参数'}), 400
    
    todos = TodoService.get_upcoming_todos(user_id, days_ahead=days_ahead)
    return jsonify({'upcoming_todos': [t.to_dict() for t in todos]})

@notification_bp.route('/todos', methods=['POST'])
def create_todo():
    data = request.get_json()
    
    required_fields = ['user_id', 'title']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        due_date = None
        if data.get('due_date'):
            due_date = datetime.fromisoformat(data['due_date'])
        
        todo = TodoService.create_todo(
            user_id=data['user_id'],
            title=data['title'],
            description=data.get('description'),
            priority=data.get('priority', 'normal'),
            due_date=due_date,
            reference_id=data.get('reference_id'),
            reference_type=data.get('reference_type')
        )
        return jsonify(todo.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/todos/<int:todo_id>', methods=['GET'])
def get_todo(todo_id):
    from app.models import Todo
    todo = Todo.query.get(todo_id)
    if not todo:
        return jsonify({'error': '待办事项不存在'}), 404
    return jsonify(todo.to_dict())

@notification_bp.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json() or {}
    
    try:
        todo = TodoService.update_todo(todo_id, **data)
        return jsonify(todo.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@notification_bp.route('/todos/<int:todo_id>/complete', methods=['POST'])
def complete_todo(todo_id):
    try:
        todo = TodoService.complete_todo(todo_id)
        return jsonify(todo.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@notification_bp.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    try:
        result = TodoService.delete_todo(todo_id)
        return jsonify({'success': result})
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@notification_bp.route('/todos/create-achievement-review', methods=['POST'])
def create_achievement_review_todo():
    data = request.get_json()
    
    required_fields = ['achievement_id', 'reviewer_user_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        todo = TodoService.create_achievement_review_todo(
            achievement_id=data['achievement_id'],
            reviewer_user_id=data['reviewer_user_id']
        )
        return jsonify(todo.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/todos/create-fund-review', methods=['POST'])
def create_fund_review_todo():
    data = request.get_json()
    
    required_fields = ['application_id', 'reviewer_user_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        todo = TodoService.create_fund_review_todo(
            application_id=data['application_id'],
            reviewer_user_id=data['reviewer_user_id']
        )
        return jsonify(todo.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@notification_bp.route('/scheduler/send-reminders', methods=['POST'])
def trigger_send_reminders():
    count = NotificationScheduler.check_and_send_reminders()
    return jsonify({'processed': count})

@notification_bp.route('/scheduler/check-activity-deadlines', methods=['POST'])
def trigger_check_activity_deadlines():
    count = NotificationScheduler.check_activity_deadlines()
    return jsonify({'activities_processed': count})

@notification_bp.route('/scheduler/check-reservations', methods=['POST'])
def trigger_check_reservations():
    count = NotificationScheduler.check_upcoming_reservations()
    return jsonify({'reservations_processed': count})

@notification_bp.route('/scheduler/run-all', methods=['POST'])
def run_all_schedulers():
    reminders = NotificationScheduler.check_and_send_reminders()
    activities = NotificationScheduler.check_activity_deadlines()
    reservations = NotificationScheduler.check_upcoming_reservations()
    
    return jsonify({
        'reminders_processed': reminders,
        'activities_processed': activities,
        'reservations_processed': reservations,
        'total_processed': reminders + activities + reservations
    })
