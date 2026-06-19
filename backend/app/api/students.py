"""
Student profile and management API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
import logging

from app.database import get_db
from app.models import Student, User, UserType, EmployabilityScore, Job
from app.schemas import StudentResponse, StudentUpdate, StudentCreate, PaginatedResponse, EmployabilityScoreResponse
from app.security import get_current_user, get_current_student

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("/me", response_model=StudentResponse)
async def get_current_student_profile(
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get current authenticated student's profile
    """
    
    return StudentResponse.from_orm(current_student)


@router.put("/me", response_model=StudentResponse)
async def update_current_student_profile(
    student_data: StudentUpdate,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Update current student's profile
    
    Updatable fields:
    - current_level: Current academic level
    - gpa: Current GPA
    - expected_graduation: Expected graduation date
    - career_goals: Career goals and aspirations
    - linkedin_profile: LinkedIn profile URL
    - github_profile: GitHub profile URL
    """
    
    # Update fields
    update_data = student_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(current_student, field, value)
    
    db.commit()
    db.refresh(current_student)
    
    logger.info(f"Student profile updated: {current_student.id}")
    
    return StudentResponse.from_orm(current_student)


@router.get("/{student_id}", response_model=StudentResponse)
async def get_student_profile(
    student_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get another student's profile (employers can view student profiles)
    """
    
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Only the student or admin can view full profile
    if current_user.user_type not in [UserType.STUDENT, UserType.ADMIN] and current_user.id != student.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this profile"
        )
    
    return StudentResponse.from_orm(student)


@router.post("/me/skills", response_model=StudentResponse)
async def add_student_skills(
    skill_ids: List[UUID],
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Add skills to current student's profile
    """
    
    from app.models import Skill
    
    # Fetch and validate skills
    skills = db.query(Skill).filter(
        Skill.id.in_(skill_ids),
        Skill.is_active == True
    ).all()
    
    if len(skills) != len(skill_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Some skills not found or inactive"
        )
    
    # Store skills in JSON
    if not current_student.skills_json:
        current_student.skills_json = {}
    
    for skill in skills:
        current_student.skills_json[skill.id.hex] = {
            "name": skill.name,
            "category": skill.category,
            "proficiency": "intermediate"
        }
    
    db.commit()
    db.refresh(current_student)
    
    logger.info(f"Added {len(skills)} skills to student {current_student.id}")
    
    return StudentResponse.from_orm(current_student)


@router.get("/me/employability-scores", response_model=PaginatedResponse)
async def get_student_employability_scores(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    sort_by: str = Query("score_desc", regex="^(score_asc|score_desc|newest|oldest)$"),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get employability scores for current student against all jobs they've been analyzed for
    """
    
    query = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id
    )
    
    # Apply sorting
    if sort_by == "score_asc":
        query = query.order_by(EmployabilityScore.overall_score.asc())
    elif sort_by == "newest":
        query = query.order_by(EmployabilityScore.created_at.desc())
    elif sort_by == "oldest":
        query = query.order_by(EmployabilityScore.created_at.asc())
    else:  # score_desc (default)
        query = query.order_by(EmployabilityScore.overall_score.desc())
    
    total = query.count()
    skip = (page - 1) * per_page
    scores = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [EmployabilityScoreResponse.from_orm(score) for score in scores]
    }


@router.get("/me/applications", response_model=PaginatedResponse)
async def get_student_applications(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get list of jobs the student has applied for
    """
    
    # Get employability scores which track applications
    query = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id
    ).order_by(EmployabilityScore.created_at.desc())
    
    total = query.count()
    skip = (page - 1) * per_page
    scores = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    # Build response with job details
    applications = []
    for score in scores:
        job = db.query(Job).filter(Job.id == score.job_id).first()
        if job:
            applications.append({
                "job_id": str(job.id),
                "job_title": job.title,
                "company_id": str(job.company_id),
                "employability_score": score.overall_score,
                "applied_at": score.created_at.isoformat()
            })
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": applications
    }


@router.post("/me/upload-resume", response_model=dict)
async def upload_student_resume(
    file: UploadFile = File(...),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Upload student's resume/CV
    
    Accepts: PDF, DOC, DOCX files up to 10MB
    """
    
    # Validate file type
    allowed_types = {
        "application/pdf": ".pdf",
        "application/msword": ".doc",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx"
    }
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Accept: PDF, DOC, DOCX"
        )
    
    # Validate file size (10MB)
    file_size = await file.seek(0, 2)
    if file_size > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large. Maximum 10MB"
        )
    
    # In production, upload to cloud storage (S3, GCS, etc.)
    # For now, just store the filename
    file_extension = allowed_types.get(file.content_type, "")
    resume_filename = f"resume_{current_student.id}{file_extension}"
    
    # Store URL/path
    current_student.resume_url = f"/uploads/{resume_filename}"
    db.commit()
    db.refresh(current_student)
    
    logger.info(f"Resume uploaded for student {current_student.id}: {resume_filename}")
    
    return {
        "message": "Resume uploaded successfully",
        "filename": resume_filename,
        "resume_url": current_student.resume_url,
        "student_id": str(current_student.id)
    }


@router.get("/me/best-matches", response_model=list)
async def get_student_best_job_matches(
    limit: int = Query(10, ge=1, le=50),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get best job matches for the current student based on employability scores
    """
    
    # Get top scoring jobs
    scores = db.query(EmployabilityScore)\
        .filter(EmployabilityScore.student_id == current_student.id)\
        .order_by(EmployabilityScore.overall_score.desc())\
        .limit(limit)\
        .all()
    
    matches = []
    for score in scores:
        job = db.query(Job).filter(Job.id == score.job_id).first()
        if job:
            matches.append({
                "job_id": str(job.id),
                "job_title": job.title,
                "company_id": str(job.company_id),
                "industry": job.industry,
                "location": job.location,
                "employability_score": score.overall_score,
                "matched_skills": score.gap_analysis.get("matched_skills", []) if score.gap_analysis else [],
                "missing_skills": score.gap_analysis.get("missing_skills", []) if score.gap_analysis else [],
                "salary_min": float(job.salary_min) if job.salary_min else None,
                "salary_max": float(job.salary_max) if job.salary_max else None
            })
    
    return matches


@router.get("/search/by-program/{program_id}", response_model=PaginatedResponse)
async def get_students_by_program(
    program_id: UUID,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all students in a specific academic program
    """
    
    query = db.query(Student).filter(Student.program_id == program_id)
    
    total = query.count()
    skip = (page - 1) * per_page
    students = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [StudentResponse.from_orm(student) for student in students]
    }


@router.get("/search/by-university/{university_id}", response_model=PaginatedResponse)
async def get_students_by_university(
    university_id: UUID,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all students from a specific university
    """
    
    from app.models import University
    
    # Verify university exists
    university = db.query(University).filter(University.id == university_id).first()
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found"
        )
    
    query = db.query(Student).filter(Student.university_id == university_id)
    
    total = query.count()
    skip = (page - 1) * per_page
    students = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [StudentResponse.from_orm(student) for student in students]
    }


@router.get("/stats/overview", response_model=dict)
async def get_students_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get overview statistics about students (admin only)
    """
    
    if current_user.user_type != UserType.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    total_students = db.query(Student).count()
    
    from app.models import University
    universities = db.query(University).count()
    
    from app.models import Program
    programs = db.query(Program).count()
    
    # Get average employability score
    avg_score_result = db.query(
        db.func.avg(EmployabilityScore.overall_score)
    ).scalar()
    avg_score = float(avg_score_result) if avg_score_result else 0
    
    return {
        "total_students": total_students,
        "total_universities": universities,
        "total_programs": programs,
        "average_employability_score": round(avg_score, 2),
        "stats": {
            "students_with_profiles": total_students,
            "students_analyzed": db.query(EmployabilityScore.student_id).distinct().count(),
            "total_applications": db.query(EmployabilityScore).count()
        }
    }
