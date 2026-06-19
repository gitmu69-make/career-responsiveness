"""
Career analysis and intelligence API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
import logging

from app.database import get_db
from app.models import Student, Job, EmployabilityScore, Skill
from app.schemas import PaginatedResponse, EmployabilityScoreResponse
from app.security import get_current_student, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/profile/{job_id}")
async def analyze_student_profile(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Analyze student profile against a specific job
    Returns detailed employability assessment and recommendations
    """
    
    # Get job
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Get or create employability score
    emp_score = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id,
        EmployabilityScore.job_id == job_id
    ).first()
    
    if not emp_score:
        # Calculate score
        emp_score = await _calculate_employability_score(
            current_student, job, db
        )
    
    return {
        "analysis_id": str(emp_score.id),
        "job_id": str(job_id),
        "student_id": str(current_student.id),
        "job_title": job.title,
        "overall_score": emp_score.overall_score,
        "score_breakdown": {
            "required_skills_match": emp_score.matched_skills_count,
            "required_skills_total": len(job.required_skills),
            "preferred_skills_match": 0,  # Could be enhanced
            "education_match": 15,  # Placeholder
            "experience_match": 5   # Placeholder
        },
        "matched_skills": emp_score.gap_analysis.get("matched_skills", []) if emp_score.gap_analysis else [],
        "missing_skills": emp_score.gap_analysis.get("missing_skills", []) if emp_score.gap_analysis else [],
        "recommendations": emp_score.recommendations if emp_score.recommendations else [],
        "analysis_date": emp_score.created_at.isoformat()
    }


@router.get("/employability")
async def get_employability_summary(
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get overall employability score and summary for current student
    Includes average score across all analyzed jobs and top matches
    """
    
    scores = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id
    ).all()
    
    if not scores:
        return {
            "student_id": str(current_student.id),
            "message": "No jobs analyzed yet. Start analyzing jobs to see your employability!",
            "total_analyzed": 0,
            "average_score": 0,
            "top_score": None,
            "lowest_score": None
        }
    
    scores_list = [s.overall_score for s in scores]
    avg_score = sum(scores_list) / len(scores_list)
    
    return {
        "student_id": str(current_student.id),
        "total_jobs_analyzed": len(scores),
        "average_employability_score": round(avg_score, 2),
        "highest_score": max(scores_list),
        "lowest_score": min(scores_list),
        "score_distribution": {
            "excellent": len([s for s in scores_list if s >= 80]),
            "good": len([s for s in scores_list if 60 <= s < 80]),
            "fair": len([s for s in scores_list if 40 <= s < 60]),
            "poor": len([s for s in scores_list if s < 40])
        },
        "strengths": await _get_student_strengths(current_student, db),
        "weaknesses": await _get_student_weaknesses(current_student, db)
    }


@router.get("/skill-gaps/{job_id}")
async def get_skill_gap_analysis(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get detailed skill gap analysis for a specific job
    Shows which skills are missing and learning recommendations
    """
    
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    emp_score = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id,
        EmployabilityScore.job_id == job_id
    ).first()
    
    if not emp_score:
        # Calculate fresh analysis
        emp_score = await _calculate_employability_score(
            current_student, job, db
        )
    
    gap_analysis = emp_score.gap_analysis or {}
    missing_skills = gap_analysis.get("missing_skills", [])
    matched_skills = gap_analysis.get("matched_skills", [])
    
    # Get skill details for missing skills
    skill_details = []
    for skill_name in missing_skills:
        skill = db.query(Skill).filter(
            Skill.name.ilike(skill_name),
            Skill.is_active == True
        ).first()
        
        if skill:
            skill_details.append({
                "name": skill.name,
                "category": skill.category,
                "demand_percentage": skill.demand_percentage,
                "avg_salary_ghs": float(skill.avg_salary_ghs) if skill.avg_salary_ghs else None,
                "learning_resources": skill.learning_resources or {}
            })
    
    return {
        "job_id": str(job_id),
        "job_title": job.title,
        "overall_match_percentage": emp_score.overall_score,
        "gap_analysis": {
            "matched_skills_count": emp_score.matched_skills_count,
            "missing_skills_count": emp_score.missing_skills_count,
            "total_required_skills": len(job.required_skills),
            "match_percentage": round(
                (emp_score.matched_skills_count / len(job.required_skills) * 100) 
                if job.required_skills else 0, 
                2
            )
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "missing_skills_details": skill_details,
        "recommendations": emp_score.recommendations or [],
        "time_to_readiness": _estimate_learning_time(missing_skills),
        "priority_skills": _get_priority_skills(missing_skills, db)
    }


@router.get("/career-path/{job_id}")
async def get_career_path_recommendations(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get personalized career path recommendations for reaching a target job
    """
    
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Get skill gaps
    gap_analysis_response = await get_skill_gap_analysis(job_id, current_student, db)
    missing_skills = gap_analysis_response["missing_skills"]
    
    return {
        "target_job": {
            "id": str(job_id),
            "title": job.title,
            "industry": job.industry,
            "location": job.location,
            "salary_range": {
                "min": float(job.salary_min) if job.salary_min else None,
                "max": float(job.salary_max) if job.salary_max else None,
                "currency": "GHS"
            }
        },
        "current_readiness": {
            "employability_score": gap_analysis_response["overall_match_percentage"],
            "matched_skills": len(gap_analysis_response["matched_skills"]),
            "missing_skills": len(gap_analysis_response["missing_skills"])
        },
        "recommended_learning_path": {
            "phases": _generate_learning_phases(missing_skills, db),
            "estimated_weeks": _estimate_learning_time(missing_skills),
            "difficulty_level": _assess_difficulty(missing_skills),
            "priority_order": _get_priority_skills(missing_skills, db)
        },
        "recommended_certifications": _recommend_certifications(job, db),
        "recommended_projects": _recommend_projects(missing_skills, job),
        "resources": _get_learning_resources(missing_skills, db)
    }


@router.get("/compare-jobs")
async def compare_job_matches(
    job_ids: list[UUID] = Query(..., description="List of job IDs to compare"),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Compare student's employability across multiple jobs
    """
    
    if not job_ids or len(job_ids) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide 1-10 job IDs for comparison"
        )
    
    jobs = db.query(Job).filter(Job.id.in_(job_ids)).all()
    if len(jobs) != len(job_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Some jobs not found"
        )
    
    comparisons = []
    for job in sorted(jobs, key=lambda j: j.title):
        emp_score = db.query(EmployabilityScore).filter(
            EmployabilityScore.student_id == current_student.id,
            EmployabilityScore.job_id == job.id
        ).first()
        
        if not emp_score:
            emp_score = await _calculate_employability_score(
                current_student, job, db
            )
        
        comparisons.append({
            "job_id": str(job.id),
            "job_title": job.title,
            "company": str(job.company_id),
            "industry": job.industry,
            "location": job.location,
            "employability_score": emp_score.overall_score,
            "matched_skills": emp_score.matched_skills_count,
            "missing_skills": emp_score.missing_skills_count,
            "salary_range": {
                "min": float(job.salary_min) if job.salary_min else None,
                "max": float(job.salary_max) if job.salary_max else None
            }
        })
    
    # Sort by employability score
    comparisons.sort(key=lambda x: x["employability_score"], reverse=True)
    
    return {
        "comparison_count": len(comparisons),
        "jobs_compared": comparisons,
        "best_match": comparisons[0] if comparisons else None,
        "average_score": round(sum(c["employability_score"] for c in comparisons) / len(comparisons), 2)
    }


# ==================== Helper Functions ====================

async def _calculate_employability_score(student: Student, job: Job, db: Session) -> EmployabilityScore:
    """Calculate employability score for a student-job pair"""
    
    # Get student skills
    student_skills = set()
    if student.skills_json:
        student_skills = set(student.skills_json.keys())
    
    # Get job skills
    required_skills = set(s.id.hex for s in job.required_skills)
    preferred_skills = set(s.id.hex for s in job.preferred_skills)
    
    # Calculate matches
    matched_required = len(student_skills & required_skills)
    total_required = len(required_skills) if required_skills else 1
    
    # Score calculation (0-100)
    required_score = (matched_required / total_required) * 60 if required_skills else 60
    
    matched_preferred = len(student_skills & preferred_skills)
    total_preferred = len(preferred_skills) if preferred_skills else 1
    preferred_score = (matched_preferred / total_preferred) * 20 if preferred_skills else 0
    
    education_score = 10
    experience_score = 10
    
    overall_score = int(required_score + preferred_score + education_score + experience_score)
    overall_score = min(100, max(0, overall_score))
    
    # Get skill names
    required_skill_names = [s.name for s in job.required_skills]
    matched_skill_names = [
        s.name for s in job.required_skills 
        if s.id.hex in student_skills
    ]
    missing_skill_names = [
        s.name for s in job.required_skills 
        if s.id.hex not in student_skills
    ]
    
    # Create score record
    emp_score = EmployabilityScore(
        student_id=student.id,
        job_id=job.id,
        overall_score=overall_score,
        matched_skills_count=matched_required,
        missing_skills_count=len(missing_skill_names),
        gap_analysis={
            "required_skills": required_skill_names,
            "matched_skills": matched_skill_names,
            "missing_skills": missing_skill_names
        }
    )
    
    db.add(emp_score)
    db.commit()
    db.refresh(emp_score)
    
    return emp_score


async def _get_student_strengths(student: Student, db: Session) -> list:
    """Get student's strongest skills based on analyses"""
    
    scores = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == student.id
    ).all()
    
    skill_counts = {}
    for score in scores:
        if score.gap_analysis and "matched_skills" in score.gap_analysis:
            for skill in score.gap_analysis["matched_skills"]:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
    
    return sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:5]


async def _get_student_weaknesses(student: Student, db: Session) -> list:
    """Get student's weakest areas based on analyses"""
    
    scores = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == student.id
    ).all()
    
    skill_counts = {}
    for score in scores:
        if score.gap_analysis and "missing_skills" in score.gap_analysis:
            for skill in score.gap_analysis["missing_skills"]:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
    
    return sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:5]


def _estimate_learning_time(missing_skills: list) -> int:
    """Estimate weeks needed to learn missing skills"""
    
    # 1-2 weeks per skill + 2 weeks for projects
    return max(1, len(missing_skills)) + 2


def _get_priority_skills(missing_skills: list, db: Session) -> list:
    """Get priority order for learning missing skills"""
    
    skills = db.query(Skill).filter(
        Skill.name.in_(missing_skills),
        Skill.is_active == True
    ).all()
    
    # Sort by demand
    return sorted(
        [{"name": s.name, "demand": s.demand_percentage or 0} for s in skills],
        key=lambda x: x["demand"],
        reverse=True
    )


def _generate_learning_phases(missing_skills: list, db: Session) -> dict:
    """Generate phased learning path"""
    
    return {
        "phase_1_foundations": {
            "duration_weeks": 2,
            "focus": "Core skill fundamentals",
            "skills": missing_skills[:3]
        },
        "phase_2_intermediate": {
            "duration_weeks": 2,
            "focus": "Skill deepening",
            "skills": missing_skills[3:6]
        },
        "phase_3_advanced": {
            "duration_weeks": 2,
            "focus": "Advanced applications",
            "skills": missing_skills[6:]
        },
        "phase_4_projects": {
            "duration_weeks": 2,
            "focus": "Portfolio projects",
            "skills": "All learned skills"
        }
    }


def _assess_difficulty(missing_skills: list) -> str:
    """Assess learning difficulty"""
    
    if len(missing_skills) <= 2:
        return "easy"
    elif len(missing_skills) <= 5:
        return "medium"
    else:
        return "hard"


def _recommend_certifications(job: Job, db: Session) -> list:
    """Recommend relevant certifications"""
    
    from app.models import Certification
    
    certs = db.query(Certification).filter(
        Certification.is_active == True
    ).limit(3).all()
    
    return [
        {
            "name": c.name,
            "provider": c.provider,
            "duration_hours": c.duration_hours,
            "cost_ghs": float(c.cost_ghs) if c.cost_ghs else None
        }
        for c in certs
    ]


def _recommend_projects(missing_skills: list, job: Job) -> list:
    """Recommend portfolio projects"""
    
    return [
        {
            "title": f"Build a {job.industry} Project",
            "description": f"Create a project using {', '.join(missing_skills[:3])}",
            "difficulty": "intermediate",
            "estimated_weeks": 2
        }
    ]


def _get_learning_resources(missing_skills: list, db: Session) -> dict:
    """Get learning resources for missing skills"""
    
    resources = {}
    for skill_name in missing_skills:
        skill = db.query(Skill).filter(
            Skill.name.ilike(skill_name),
            Skill.is_active == True
        ).first()
        
        if skill and skill.learning_resources:
            resources[skill_name] = skill.learning_resources
    
    return resources
