from flask import Blueprint, request, jsonify
from app import db
from app.models import Alumni
from app.services.alumni_service import AlumniService

alumni_bp = Blueprint('alumni', __name__, url_prefix='/api/alumni')

@alumni_bp.route('', methods=['GET'])
def list_alumni():
    name = request.args.get('name')
    department = request.args.get('department')
    graduation_year = request.args.get('graduation_year', type=int)
    major = request.args.get('major')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = AlumniService.search_alumni(
        name=name,
        department=department,
        graduation_year=graduation_year,
        major=major,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'alumni': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@alumni_bp.route('/<int:alumni_id>', methods=['GET'])
def get_alumni(alumni_id):
    alumni = AlumniService.get_alumni_by_id(alumni_id)
    if not alumni:
        return jsonify({'error': '校友不存在'}), 404
    return jsonify(alumni.to_dict())

@alumni_bp.route('', methods=['POST'])
def create_alumni():
    data = request.get_json()
    
    required_fields = ['user_id', 'student_id', 'name', 'department', 'enrollment_year', 'graduation_year']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        alumni = AlumniService.create_alumni(
            user_id=data['user_id'],
            student_id=data['student_id'],
            name=data['name'],
            department=data['department'],
            enrollment_year=data['enrollment_year'],
            graduation_year=data['graduation_year'],
            gender=data.get('gender'),
            birth_date=data.get('birth_date'),
            phone=data.get('phone'),
            email_verified=data.get('email_verified'),
            current_address=data.get('current_address'),
            permanent_address=data.get('permanent_address'),
            major=data.get('major'),
            class_name=data.get('class_name'),
            degree=data.get('degree'),
            current_company=data.get('current_company'),
            current_position=data.get('current_position'),
            industry=data.get('industry'),
            work_city=data.get('work_city')
        )
        return jsonify(alumni.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@alumni_bp.route('/<int:alumni_id>', methods=['PUT'])
def update_alumni(alumni_id):
    data = request.get_json()
    
    try:
        alumni = AlumniService.update_alumni(alumni_id, **data)
        return jsonify(alumni.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@alumni_bp.route('/<int:alumni_id>/contact', methods=['PUT'])
def update_contact(alumni_id):
    data = request.get_json()
    
    try:
        alumni = AlumniService.update_contact_info(
            alumni_id,
            phone=data.get('phone'),
            email_verified=data.get('email_verified'),
            current_address=data.get('current_address')
        )
        return jsonify(alumni.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@alumni_bp.route('/statistics', methods=['GET'])
def get_statistics():
    stats = AlumniService.get_alumni_statistics()
    return jsonify(stats)

@alumni_bp.route('/graduation-years', methods=['GET'])
def get_graduation_years():
    years = AlumniService.get_graduation_years()
    return jsonify({'years': years})

@alumni_bp.route('/departments', methods=['GET'])
def get_departments():
    departments = AlumniService.get_departments()
    return jsonify({'departments': departments})

@alumni_bp.route('/student/<student_id>', methods=['GET'])
def get_by_student_id(student_id):
    alumni = AlumniService.get_alumni_by_student_id(student_id)
    if not alumni:
        return jsonify({'error': '校友不存在'}), 404
    return jsonify(alumni.to_dict())
