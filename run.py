from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from config import Config

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    migrate.init_app(app, db)
    
    from app.routes.alumni_routes import alumni_bp
    from app.routes.donation_routes import donation_bp
    from app.routes.achievement_routes import achievement_bp
    from app.routes.reservation_routes import reservation_bp
    from app.routes.notification_routes import notification_bp
    
    app.register_blueprint(alumni_bp)
    app.register_blueprint(donation_bp)
    app.register_blueprint(achievement_bp)
    app.register_blueprint(reservation_bp)
    app.register_blueprint(notification_bp)
    
    @app.route('/')
    def index():
        return {'message': '校友管理系统 API', 'status': 'running'}
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}
    
    @app.errorhandler(404)
    def not_found_error(error):
        return {'error': '资源不存在'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': '服务器内部错误'}, 500
    
    return app

from app import models
