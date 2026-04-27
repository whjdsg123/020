from flask import Blueprint, request, jsonify
from datetime import date, datetime
from app import db
from app.services.achievement_service import AchievementService

achievement_bp = Blueprint('achievement', __name__, url_prefix='/api/achievements')

@achievement_bp.route('', methods=['GET'])
def list_achievements():
    alumni_id = request.args.get('alumni_id', type=int)
    status = request.args.get('status')
    achievement_type = request.args.get('achievement_type')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = AchievementService.get_all_achievements(
        alumni_id=alumni_id,
        status=status,
        achievement_type=achievement_type,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'achievements': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@achievement_bp.route('/pending', methods=['GET'])
def list_pending():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = AchievementService.get_pending_achievements(
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'achievements': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@achievement_bp.route('/<int:achievement_id>', methods=['GET'])
def get_achievement(achievement_id):
    achievement = AchievementService.get_achievement_by_id(achievement_id)
    if not achievement:
        return jsonify({'error': '成果记录不存在'}), 404
    return jsonify(achievement.to_dict())

@achievement_bp.route('', methods=['POST'])
def submit_achievement():
    data = request.get_json()
    
    required_fields = ['alumni_id', 'title', 'achievement_type']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        award_date = None
        if data.get('award_date'):
            award_date = date.fromisoformat(data['award_date'])
        
        achievement = AchievementService.submit_achievement(
            alumni_id=data['alumni_id'],
            title=data['title'],
            achievement_type=data['achievement_type'],
            description=data.get('description'),
            award_date=award_date,
            awarding_organization=data.get('awarding_organization'),
            certificate_number=data.get('certificate_number'),
            patent_number=data.get('patent_number')
        )
        return jsonify(achievement.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@achievement_bp.route('/<int:achievement_id>', methods=['PUT'])
def update_achievement(achievement_id):
    data = request.get_json()
    
    try:
        achievement = AchievementService.update_achievement(
            achievement_id,
            **data
        )
        return jsonify(achievement.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@achievement_bp.route('/<int:achievement_id>/verify', methods=['POST'])
def verify_achievement(achievement_id):
    data = request.get_json() or {}
    
    is_approved = data.get('is_approved', False)
    reviewer_name = data.get('reviewer_name')
    review_comments = data.get('review_comments')
    
    if not reviewer_name:
        return jsonify({'error': '缺少审核人姓名'}), 400
    
    try:
        achievement = AchievementService.verify_achievement(
            achievement_id,
            reviewer_name=reviewer_name,
            is_approved=is_approved,
            review_comments=review_comments
        )
        return jsonify(achievement.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@achievement_bp.route('/check-duplicates', methods=['POST'])
def batch_check_duplicates():
    data = request.get_json() or {}
    achievement_ids = data.get('achievement_ids')
    
    try:
        results = AchievementService.batch_check_duplicates(achievement_ids)
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@achievement_bp.route('/types', methods=['GET'])
def get_types():
    types = AchievementService.get_achievement_types()
    return jsonify({'types': types})

@achievement_bp.route('/statistics', methods=['GET'])
def get_statistics():
    stats = AchievementService.get_statistics()
    return jsonify(stats)

@achievement_bp.route('/duplicate-groups', methods=['GET'])
def get_duplicate_groups():
    groups = AchievementService.get_duplicate_groups()
    return jsonify({'groups': groups})

@achievement_bp.route('/alumni/<int:alumni_id>', methods=['GET'])
def get_alumni_achievements(alumni_id):
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = AchievementService.get_achievements_by_alumni(
        alumni_id=alumni_id,
        status=status,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'achievements': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })
