"""
Job management API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import or_, and_
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
import logging

from app.database import get_db
from app.models import Job, Skill, Employer, EmployabilityScore, User, UserType
from app.schemas import (
    JobCreate, JobUpdate, JobResponse, JobDetailResponse, 
    PaginatedResponse, SkillResponse, ErrorResponse
)
from app.security import get_current_user, get_current_employer, get_current_student

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("", response_model=PaginatedResponse)
async def list_jobs(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    industry: Optional[str] = Query(None, description="Filter by industry"),
    location: Optional[str] = Query(None, description="Filter by location"),
    job_type: Optional[str] = Query(None, description="Filter by job type (full-time, part-time, contract, internship)"),
    min_salary: Optional[float] = Query(None, description="Minimum salary in GHS"),
    max_salary: Optional[float] = Query(None, description="Maximum salary in GHS"),
    sort_by: str = Query("newest", regex="^(newest|oldest|salary_asc|salary_desc|views|applications)$"),
    db: Session = Depends(get_db)
):
    """
    List all active jobs with advanced filtering and search
    
    Query parameters:
    - page: Page number (1-indexed)
    - per_page: Items per page (1-100, default 20)
    - search: Search term for title/description
    - industry: Filter by industry
    - location: Filter by location
    - job_type: Filter by job type
    - min_salary/max_salary: Salary range in GHS
    - sort_by: Sort by newest, oldest, salary_asc, salary_desc, views, or applications
    """
    
    # Start with active jobs
    query = db.query(Job).filter(Job.is_active == True)
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Job.title.ilike(search_term),
                Job.description.ilike(search_term)
            )
        )
    
    # Apply industry filter
    if industry:
        query = query.filter(Job.industry.ilike(f"%{industry}%"))
    
    # Apply location filter
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    
    # Apply job type filter
    if job_type:
        query = query.filter(Job.job_type == job_type)
    
    # Apply salary range filters
    if min_salary is not None:
        query = query.filter(
            or_(
                Job.salary_min >= min_salary,
                Job.salary_max >= min_salary
            )
        )
    
    if max_salary is not None:
        query = query.filter(
            or_(
                Job.salary_max <= max_salary,
                Job.salary_min <= max_salary
            )
        )
    
    # Apply sorting
    if sort_by == "oldest":
        query = query.order_by(Job.created_at.asc())
    elif sort_by == "salary_asc":
        query = query.order_by(Job.salary_min.asc())
    elif sort_by == "salary_desc":
        query = query.order_by(Job.salary_max.desc())
    elif sort_by == "views":
        query = query.order_by(Job.view_count.desc())
    elif sort_by == "applications":
        query = query.order_by(Job.application_count.desc())
    else:  # newest (default)
        query = query.order_by(Job.created_at.desc())
    
    # Get total count
    total = query.count()
    
    # Paginate
    skip = (page - 1) * per_page
    jobs = query.offset(skip).limit(per_page).all()
    
    # Calculate pages
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [JobResponse.from_orm(job) for job in jobs]
    }


@router.get("/{job_id}", response_model=JobDetailResponse)
async def get_job_detail(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed job information including required and preferred skills
    Increments view count on each view
    """
    
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Increment view count
    job.view_count += 1
    db.commit()
    
    # Build response with skills
    response_data = JobDetailResponse(
        id=job.id,
        title=job.title,
        description=job.description,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        location=job.location,
        job_type=job.job_type,
        industry=job.industry,
        company_id=job.company_id,
        source=job.source,
        source_url=job.source_url,
        is_active=job.is_active,
        view_count=job.view_count,
        application_count=job.application_count,
        created_at=job.created_at,
        updated_at=job.updated_at,
        required_skills=[SkillResponse.from_orm(s) for s in job.required_skills],
        preferred_skills=[SkillResponse.from_orm(s) for s in job.preferred_skills]
    )
    
    return response_data


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    current_employer: Employer = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """
    Create a new job posting (employers only)
    
    Required:
    - title: Job title
    - company_id: Must match current employer's ID
    - description: Job description
    
    Optional:
    - salary_min/salary_max: Salary range in GHS
    - location: Job location
    - job_type: full-time, part-time, contract, or internship
    - industry: Industry classification
    - required_skill_ids: List of required skill UUIDs
    - preferred_skill_ids: List of preferred skill UUIDs
    """
    
    # Verify employer owns the company
    if job_data.company_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create jobs for your own company"
        )
    
    # Create new job
    new_job = Job(
        title=job_data.title,
        company_id=job_data.company_id,
        description=job_data.description,
        salary_min=job_data.salary_min,
        salary_max=job_data.salary_max,
        location=job_data.location,
        job_type=job_data.job_type,
        industry=job_data.industry
    )
    
    # Attach required skills
    if job_data.required_skill_ids:
        required_skills = db.query(Skill).filter(
            Skill.id.in_(job_data.required_skill_ids),
            Skill.is_active == True
        ).all()
        new_job.required_skills = required_skills
    
    # Attach preferred skills
    if job_data.preferred_skill_ids:
        preferred_skills = db.query(Skill).filter(
            Skill.id.in_(job_data.preferred_skill_ids),
            Skill.is_active == True
        ).all()
        new_job.preferred_skills = preferred_skills
    
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    
    logger.info(f"New job created: {new_job.id} - {new_job.title}")
    
    return JobResponse.from_orm(new_job)


@router.put("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: UUID,
    job_data: JobUpdate,
    current_employer: Employer = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """
    Update a job posting (employers can only update their own jobs)
    """
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verify employer owns the job
    if job.company_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own job postings"
        )
    
    # Update fields
    update_data = job_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(job, field, value)
    
    db.commit()
    db.refresh(job)
    
    logger.info(f"Job updated: {job.id}")
    
    return JobResponse.from_orm(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: UUID,
    current_employer: Employer = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """
    Delete a job posting (soft delete - marks as inactive)
    """
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verify employer owns the job
    if job.company_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own job postings"
        )
    
    # Soft delete
    job.is_active = False
    db.commit()
    
    logger.info(f"Job deleted: {job.id}")
    
    return None


@router.get("/{job_id}/apply", status_code=status.HTTP_200_OK)
async def apply_for_job(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Record job application for a student
    This increments application count and prepares for analysis
    """
    
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Increment application count
    job.application_count += 1
    
    # Check if employability score already exists
    existing_score = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id,
        EmployabilityScore.job_id == job_id
    ).first()
    
    if existing_score:
        return {
            "message": "Already applied for this job",
            "job_id": str(job_id),
            "student_id": str(current_student.id),
            "employability_score": existing_score.overall_score
        }
    
    db.commit()
    
    logger.info(f"Student {current_student.id} applied for job {job_id}")
    
    return {
        "message": "Application recorded successfully",
        "job_id": str(job_id),
        "student_id": str(current_student.id),
        "application_count": job.application_count
    }


@router.get("/trending/top", response_model=List[JobResponse])
async def get_trending_jobs(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get trending jobs based on view count and recent applications
    """
    
    jobs = db.query(Job)\
        .filter(Job.is_active == True)\
        .order_by(Job.view_count.desc())\
        .limit(limit)\
        .all()
    
    return [JobResponse.from_orm(job) for job in jobs]


@router.get("/company/{company_id}", response_model=PaginatedResponse)
async def get_company_jobs(
    company_id: UUID,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all jobs posted by a specific company
    """
    
    # Verify company exists
    employer = db.query(Employer).filter(Employer.id == company_id).first()
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found"
        )
    
    query = db.query(Job).filter(
        Job.company_id == company_id,
        Job.is_active == True
    ).order_by(Job.created_at.desc())
    
    total = query.count()
    skip = (page - 1) * per_page
    jobs = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [JobResponse.from_orm(job) for job in jobs]
    }
