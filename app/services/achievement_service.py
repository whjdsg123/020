from datetime import datetime, date
from difflib import SequenceMatcher
from app import db
from app.models import Achievement, Alumni

class AchievementService:
    
    @staticmethod
    def submit_achievement(alumni_id, title, achievement_type, **kwargs):
        if not title or not achievement_type:
            raise ValueError("成果标题和类型为必填项")
        
        alumni = Alumni.query.get(alumni_id)
        if not alumni:
            raise ValueError(f"校友 {alumni_id} 不存在")
        
        achievement = Achievement(
            alumni_id=alumni_id,
            title=title,
            achievement_type=achievement_type,
            verification_status='pending',
            submit_date=date.today(),
            **kwargs
        )
        db.session.add(achievement)
        db.session.flush()
        
        duplicates = AchievementService.check_duplicate(achievement)
        if duplicates:
            achievement.is_duplicate = True
            achievement.duplicate_check_result = f"发现 {len(duplicates)} 条疑似重复记录: {', '.join([str(d['id']) for d in duplicates])}"
        
        db.session.commit()
        return achievement
    
    @staticmethod
    def check_duplicate(achievement):
        duplicates = []
        
        existing = Achievement.query.filter(
            Achievement.id != achievement.id,
            Achievement.alumni_id == achievement.alumni_id
        ).all()
        
        for item in existing:
            similarity_score = 0
            match_reasons = []
            
            if item.title and achievement.title:
                title_similarity = SequenceMatcher(None, item.title, achievement.title).ratio()
                if title_similarity > 0.8:
                    similarity_score += 0.4
                    match_reasons.append(f"标题相似度 {title_similarity:.2f}")
            
            if item.achievement_type == achievement.achievement_type:
                similarity_score += 0.2
                match_reasons.append("类型相同")
            
            if item.certificate_number and achievement.certificate_number:
                if item.certificate_number == achievement.certificate_number:
                    similarity_score += 0.3
                    match_reasons.append("证书编号相同")
            
            if item.patent_number and achievement.patent_number:
                if item.patent_number == achievement.patent_number:
                    similarity_score += 0.3
                    match_reasons.append("专利号相同")
            
            if item.awarding_organization and achievement.awarding_organization:
                if item.awarding_organization == achievement.awarding_organization:
                    similarity_score += 0.1
                    match_reasons.append("颁发机构相同")
            
            if similarity_score >= 0.5:
                duplicates.append({
                    'id': item.id,
                    'title': item.title,
                    'type': item.achievement_type,
                    'similarity_score': similarity_score,
                    'match_reasons': match_reasons,
                    'status': item.verification_status
                })
        
        return duplicates
    
    @staticmethod
    def get_achievement_by_id(achievement_id):
        return Achievement.query.get(achievement_id)
    
    @staticmethod
    def get_achievements_by_alumni(alumni_id, status=None, page=1, per_page=20):
        query = Achievement.query.filter_by(alumni_id=alumni_id)
        if status:
            query = query.filter_by(verification_status=status)
        query = query.order_by(Achievement.submit_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_pending_achievements(page=1, per_page=20):
        query = Achievement.query.filter_by(
            verification_status='pending'
        ).order_by(Achievement.submit_date.asc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_all_achievements(alumni_id=None, status=None, achievement_type=None, 
                             page=1, per_page=20):
        query = Achievement.query
        
        if alumni_id:
            query = query.filter_by(alumni_id=alumni_id)
        if status:
            query = query.filter_by(verification_status=status)
        if achievement_type:
            query = query.filter_by(achievement_type=achievement_type)
        
        query = query.order_by(Achievement.submit_date.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def verify_achievement(achievement_id, reviewer_name, is_approved, review_comments=None):
        achievement = Achievement.query.get(achievement_id)
        if not achievement:
            raise ValueError(f"成果记录 {achievement_id} 不存在")
        
        if achievement.verification_status != 'pending':
            raise ValueError(f"该成果状态为 {achievement.verification_status}，无法审核")
        
        if is_approved:
            achievement.verification_status = 'approved'
        else:
            achievement.verification_status = 'rejected'
        
        achievement.review_date = date.today()
        achievement.reviewer_name = reviewer_name
        achievement.review_comments = review_comments
        
        db.session.commit()
        return achievement
    
    @staticmethod
    def batch_check_duplicates(achievement_ids=None):
        if achievement_ids is None:
            achievements = Achievement.query.filter_by(
                verification_status='pending',
                is_duplicate=False
            ).all()
        else:
            achievements = Achievement.query.filter(
                Achievement.id.in_(achievement_ids)
            ).all()
        
        results = []
        for achievement in achievements:
            duplicates = AchievementService.check_duplicate(achievement)
            if duplicates:
                achievement.is_duplicate = True
                achievement.duplicate_check_result = f"发现 {len(duplicates)} 条疑似重复记录"
                results.append({
                    'achievement_id': achievement.id,
                    'title': achievement.title,
                    'has_duplicates': True,
                    'duplicate_count': len(duplicates),
                    'duplicates': duplicates
                })
            else:
                results.append({
                    'achievement_id': achievement.id,
                    'title': achievement.title,
                    'has_duplicates': False
                })
        
        db.session.commit()
        return results
    
    @staticmethod
    def update_achievement(achievement_id, **kwargs):
        achievement = Achievement.query.get(achievement_id)
        if not achievement:
            raise ValueError(f"成果记录 {achievement_id} 不存在")
        
        if achievement.verification_status != 'pending':
            raise ValueError(f"该成果已审核，无法修改")
        
        for key, value in kwargs.items():
            if hasattr(achievement, key) and key not in ['id', 'alumni_id', 'verification_status']:
                setattr(achievement, key, value)
        
        achievement.is_duplicate = False
        achievement.duplicate_check_result = None
        
        duplicates = AchievementService.check_duplicate(achievement)
        if duplicates:
            achievement.is_duplicate = True
            achievement.duplicate_check_result = f"发现 {len(duplicates)} 条疑似重复记录"
        
        achievement.updated_at = datetime.utcnow()
        db.session.commit()
        return achievement
    
    @staticmethod
    def get_achievement_types():
        types = db.session.query(
            Achievement.achievement_type,
            db.func.count(Achievement.id).label('count')
        ).group_by(Achievement.achievement_type).all()
        return [{'type': t, 'count': c} for t, c in types]
    
    @staticmethod
    def get_statistics():
        total = Achievement.query.count()
        pending = Achievement.query.filter_by(verification_status='pending').count()
        approved = Achievement.query.filter_by(verification_status='approved').count()
        rejected = Achievement.query.filter_by(verification_status='rejected').count()
        duplicates = Achievement.query.filter_by(is_duplicate=True).count()
        
        by_type = db.session.query(
            Achievement.achievement_type,
            db.func.count(Achievement.id).label('count')
        ).group_by(Achievement.achievement_type).all()
        
        by_year = db.session.query(
            db.func.strftime('%Y', Achievement.submit_date).label('year'),
            db.func.count(Achievement.id).label('count')
        ).group_by(
            db.func.strftime('%Y', Achievement.submit_date)
        ).order_by(
            db.func.strftime('%Y', Achievement.submit_date).desc()
        ).all()
        
        return {
            'total': total,
            'pending': pending,
            'approved': approved,
            'rejected': rejected,
            'duplicates': duplicates,
            'by_type': [{'type': t, 'count': c} for t, c in by_type],
            'by_year': [{'year': y, 'count': c} for y, c in by_year]
        }
    
    @staticmethod
    def get_duplicate_groups():
        potential_duplicates = Achievement.query.filter(
            Achievement.is_duplicate == True
        ).all()
        
        groups = []
        processed_ids = set()
        
        for achievement in potential_duplicates:
            if achievement.id in processed_ids:
                continue
            
            related_duplicates = AchievementService.check_duplicate(achievement)
            group_ids = {achievement.id}
            
            for dup in related_duplicates:
                group_ids.add(dup['id'])
            
            group_achievements = Achievement.query.filter(
                Achievement.id.in_(group_ids)
            ).all()
            
            groups.append({
                'group_size': len(group_achievements),
                'achievements': [
                    {
                        'id': a.id,
                        'title': a.title,
                        'type': a.achievement_type,
                        'alumni_id': a.alumni_id,
                        'status': a.verification_status,
                        'submit_date': a.submit_date.isoformat() if a.submit_date else None
                    }
                    for a in group_achievements
                ]
            })
            
            processed_ids.update(group_ids)
        
        return groups
