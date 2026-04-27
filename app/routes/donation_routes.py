from flask import Blueprint, request, jsonify
from datetime import date, datetime
from app import db
from app.services.donation_service import DonationService

donation_bp = Blueprint('donation', __name__, url_prefix='/api/donations')

@donation_bp.route('/projects', methods=['GET'])
def list_projects():
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = DonationService.get_all_projects(
        status=status,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'projects': [p.to_dict() for p in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@donation_bp.route('/projects/<int:project_id>', methods=['GET'])
def get_project(project_id):
    project = DonationService.get_project_by_id(project_id)
    if not project:
        return jsonify({'error': '捐赠项目不存在'}), 404
    return jsonify(project.to_dict())

@donation_bp.route('/projects', methods=['POST'])
def create_project():
    data = request.get_json()
    
    required_fields = ['name', 'description', 'total_budget']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        start_date = None
        if data.get('start_date'):
            start_date = date.fromisoformat(data['start_date'])
        
        end_date = None
        if data.get('end_date'):
            end_date = date.fromisoformat(data['end_date'])
        
        project = DonationService.create_project(
            name=data['name'],
            description=data['description'],
            total_budget=data['total_budget'],
            start_date=start_date,
            end_date=end_date
        )
        return jsonify(project.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/projects/<int:project_id>', methods=['PUT'])
def update_project(project_id):
    data = request.get_json()
    
    try:
        project = DonationService.update_project(project_id, **data)
        return jsonify(project.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@donation_bp.route('/projects/<int:project_id>/statistics', methods=['GET'])
def get_project_statistics(project_id):
    try:
        stats = DonationService.get_project_statistics(project_id)
        return jsonify(stats)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@donation_bp.route('/projects/<int:project_id>/donations', methods=['GET'])
def get_project_donations(project_id):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = DonationService.get_donations_by_project(
        project_id=project_id,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'donations': [d.to_dict() for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@donation_bp.route('', methods=['POST'])
def create_donation():
    data = request.get_json()
    
    required_fields = ['alumni_id', 'amount']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        donation = DonationService.create_donation(
            alumni_id=data['alumni_id'],
            amount=data['amount'],
            project_id=data.get('project_id'),
            currency=data.get('currency', 'CNY'),
            donation_type=data.get('donation_type', 'cash'),
            payment_method=data.get('payment_method'),
            donor_name=data.get('donor_name'),
            is_anonymous=data.get('is_anonymous', False),
            message=data.get('message')
        )
        return jsonify(donation.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/<int:donation_id>/confirm', methods=['POST'])
def confirm_donation(donation_id):
    data = request.get_json() or {}
    
    try:
        donation = DonationService.confirm_donation(
            donation_id,
            payment_reference=data.get('payment_reference'),
            receipt_number=data.get('receipt_number')
        )
        return jsonify(donation.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@donation_bp.route('/alumni/<int:alumni_id>', methods=['GET'])
def get_alumni_donations(alumni_id):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = DonationService.get_donations_by_alumni(
        alumni_id=alumni_id,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'donations': [d.to_dict() for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@donation_bp.route('/applications', methods=['POST'])
def create_application():
    data = request.get_json()
    
    required_fields = ['project_id', 'applicant_name', 'purpose', 'requested_amount']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'缺少必填字段: {field}'}), 400
    
    try:
        application = DonationService.create_fund_application(
            project_id=data['project_id'],
            applicant_name=data['applicant_name'],
            purpose=data['purpose'],
            requested_amount=data['requested_amount'],
            applicant_department=data.get('applicant_department')
        )
        return jsonify(application.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/applications/<int:application_id>', methods=['GET'])
def get_application(application_id):
    application = DonationService.get_application_by_id(application_id)
    if not application:
        return jsonify({'error': '资助申请不存在'}), 404
    return jsonify(application.to_dict())

@donation_bp.route('/applications/<int:application_id>/freeze', methods=['POST'])
def freeze_application(application_id):
    try:
        application = DonationService.freeze_budget_for_application(application_id)
        return jsonify(application.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/applications/<int:application_id>/approve', methods=['POST'])
def approve_application(application_id):
    data = request.get_json() or {}
    
    try:
        application = DonationService.approve_application(
            application_id,
            approved_amount=data.get('approved_amount'),
            reviewer_name=data.get('reviewer_name'),
            review_comments=data.get('review_comments')
        )
        return jsonify(application.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/applications/<int:application_id>/reject', methods=['POST'])
def reject_application(application_id):
    data = request.get_json() or {}
    
    try:
        application = DonationService.reject_application(
            application_id,
            reviewer_name=data.get('reviewer_name'),
            review_comments=data.get('review_comments')
        )
        return jsonify(application.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/applications/<int:application_id>/disburse', methods=['POST'])
def disburse_application(application_id):
    data = request.get_json() or {}
    
    try:
        disbursement_date = None
        if data.get('disbursement_date'):
            disbursement_date = date.fromisoformat(data['disbursement_date'])
        
        application = DonationService.disburse_funds(
            application_id,
            disbursement_date=disbursement_date,
            disbursement_reference=data.get('disbursement_reference')
        )
        return jsonify(application.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@donation_bp.route('/projects/<int:project_id>/applications', methods=['GET'])
def get_project_applications(project_id):
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = DonationService.get_applications_by_project(
        project_id=project_id,
        status=status,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'applications': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })
