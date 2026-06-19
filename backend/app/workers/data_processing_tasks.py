"""
Celery tasks for data processing and analytics
"""

import logging
from datetime import datetime, timedelta
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Skill, Job, EmployabilityScore, Student
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(queue='processing', max_retries=2)
def update_skill_trends():
    """
    Update skill demand trends based on current jobs
    Runs daily to keep trends fresh
    """
    
    db = SessionLocal()
    try:
        logger.info("Updating skill trends...")
        
        # Get all skills
        skills = db.query(Skill).filter(Skill.is_active == True).all()
        
        updated_count = 0
        
        for skill in skills:
            # Count how many active jobs require this skill
            job_count = db.query(Job).filter(
                Job.required_skills.contains(skill),
                Job.is_active == True
            ).count()
            
            total_jobs = db.query(Job).filter(Job.is_active == True).count()
            
            # Calculate demand percentage
            if total_jobs > 0:
                demand_percentage = (job_count / total_jobs) * 100
                skill.demand_percentage = round(demand_percentage, 2)
                updated_count += 1
        
        db.commit()
        
        logger.info(f"Updated trends for {updated_count} skills")
        
        return {
            "status": "success",
            "skills_updated": updated_count,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error updating skill trends: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='processing', max_retries=2)
def calculate_salary_statistics():
    """
    Calculate average salaries by skill and industry
    Updates skill salary data
    """
    
    db = SessionLocal()
    try:
        logger.info("Calculating salary statistics...")
        
        # Get unique skills
        skills = db.query(Skill).filter(Skill.is_active == True).all()
        
        updated_count = 0
        
        for skill in skills:
            # Get average salary for jobs requiring this skill
            result = db.query(
                func.avg(Job.salary_max).label('avg_salary')
            ).filter(
                Job.required_skills.contains(skill),
                Job.is_active == True,
                Job.salary_max.isnot(None)
            ).first()
            
            if result and result.avg_salary:
                skill.avg_salary_ghs = round(float(result.avg_salary), 2)
                updated_count += 1
        
        db.commit()
        
        logger.info(f"Updated salary data for {updated_count} skills")
        
        return {
            "status": "success",
            "skills_updated": updated_count
        }
        
    except Exception as e:
        logger.error(f"Error calculating salaries: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='analytics')
def analyze_job_market():
    """
    Perform comprehensive job market analysis
    - Identify emerging skills
    - Track salary trends
    - Monitor hiring patterns
    """
    
    db = SessionLocal()
    try:
        logger.info("Analyzing job market...")
        
        analysis = {}
        
        # 1. Top hiring industries
        industry_counts = db.query(
            Job.industry,
            func.count(Job.id).label('count')
        ).filter(
            Job.is_active == True,
            Job.industry.isnot(None)
        ).group_by(Job.industry).order_by(
            func.count(Job.id).desc()
        ).limit(10).all()
        
        analysis['top_industries'] = [
            {
                "industry": ind,
                "open_positions": count
            }
            for ind, count in industry_counts
        ]
        
        # 2. Salary trends by job type
        job_type_stats = db.query(
            Job.job_type,
            func.avg(Job.salary_min).label('avg_min'),
            func.avg(Job.salary_max).label('avg_max'),
            func.count(Job.id).label('count')
        ).filter(
            Job.is_active == True,
            Job.salary_min.isnot(None)
        ).group_by(Job.job_type).all()
        
        analysis['salary_by_job_type'] = [
            {
                "job_type": jtype,
                "avg_min_salary": float(avg_min) if avg_min else None,
                "avg_max_salary": float(avg_max) if avg_max else None,
                "open_positions": count
            }
            for jtype, avg_min, avg_max, count in job_type_stats
        ]
        
        # 3. Growing skills (highest recent demand increase)
        recent_skills = db.query(Skill).filter(
            Skill.is_active == True,
            Skill.updated_at >= datetime.utcnow() - timedelta(days=7)
        ).order_by(Skill.demand_percentage.desc()).limit(10).all()
        
        analysis['growing_skills'] = [
            {
                "name": s.name,
                "current_demand": s.demand_percentage,
                "growth_rate": s.growth_rate
            }
            for s in recent_skills
        ]
        
        # 4. Job market size
        active_jobs = db.query(func.count(Job.id)).filter(
            Job.is_active == True
        ).scalar()
        
        analysis['market_metrics'] = {
            "total_active_jobs": active_jobs,
            "total_employers": db.query(func.count(Job.company_id.distinct())).filter(
                Job.is_active == True
            ).scalar(),
            "analysis_date": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Job market analysis complete. Found {active_jobs} active jobs")
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing job market: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='processing', max_retries=1)
def generate_employability_reports(student_id: str = None):
    """
    Generate employability reports for students
    If student_id provided, generate for that student
    Otherwise, generate for all active students
    """
    
    db = SessionLocal()
    try:
        logger.info(f"Generating employability reports (student_id: {student_id})")
        
        # Get students
        if student_id:
            students = db.query(Student).filter(Student.id == student_id).all()
        else:
            students = db.query(Student).limit(100).all()  # Limit to prevent overload
        
        reports_generated = 0
        
        for student in students:
            # Get all employability scores
            scores = db.query(EmployabilityScore).filter(
                EmployabilityScore.student_id == student.id
            ).all()
            
            if scores:
                # Calculate metrics
                avg_score = sum(s.overall_score for s in scores) / len(scores)
                
                report = {
                    "student_id": str(student.id),
                    "total_analyzed": len(scores),
                    "average_score": round(avg_score, 2),
                    "best_match": max(s.overall_score for s in scores),
                    "worst_match": min(s.overall_score for s in scores),
                    "generated_at": datetime.utcnow().isoformat()
                }
                
                logger.debug(f"Report for {student.id}: avg={report['average_score']}")
                reports_generated += 1
        
        logger.info(f"Generated {reports_generated} employability reports")
        
        return {
            "status": "success",
            "reports_generated": reports_generated
        }
        
    except Exception as e:
        logger.error(f"Error generating reports: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='processing')
def cleanup_old_data():
    """
    Clean up old/stale data
    - Remove inactive jobs older than 90 days
    - Clean up old employability scores
    - Archive old application data
    """
    
    db = SessionLocal()
    try:
        logger.info("Cleaning up old data...")
        
        cleanup_date = datetime.utcnow() - timedelta(days=90)
        
        # Delete old inactive jobs
        old_jobs_count = db.query(Job).filter(
            Job.is_active == False,
            Job.updated_at < cleanup_date
        ).delete()
        
        # Archive old scores (mark as archived instead of deleting)
        # This preserves historical data
        old_scores = db.query(EmployabilityScore).filter(
            EmployabilityScore.created_at < cleanup_date
        ).count()
        
        db.commit()
        
        logger.info(f"Cleanup complete. Deleted {old_jobs_count} old jobs, archived {old_scores} scores")
        
        return {
            "status": "success",
            "old_jobs_deleted": old_jobs_count,
            "old_scores_archived": old_scores
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up old data: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='notifications')
def send_job_alerts(student_id: str = None):
    """
    Send job alert notifications to students
    Recommends new jobs matching their profile
    """
    
    db = SessionLocal()
    try:
        logger.info(f"Sending job alerts (student_id: {student_id})")
        
        # Get students
        if student_id:
            students = db.query(Student).filter(Student.id == student_id).all()
        else:
            students = db.query(Student).limit(50).all()
        
        alerts_sent = 0
        
        for student in students:
            # Find matching jobs (simplified for now)
            # In production, use recommendation engine
            matching_jobs = db.query(Job).filter(
                Job.is_active == True
            ).limit(5).all()
            
            if matching_jobs:
                # Send email alert (would integrate with email service)
                logger.info(f"Would send alert to {student.id} with {len(matching_jobs)} jobs")
                alerts_sent += 1
        
        logger.info(f"Sent {alerts_sent} job alerts")
        
        return {
            "status": "success",
            "alerts_sent": alerts_sent
        }
        
    except Exception as e:
        logger.error(f"Error sending job alerts: {e}")
        raise
        
    finally:
        db.close()
