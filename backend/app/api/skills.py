"""
Skill management API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
import logging

from app.database import get_db
from app.models import Skill, Job, SkillCategory
from app.schemas import SkillResponse, SkillCreate, SkillUpdate, PaginatedResponse
from app.security import get_current_user, get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/skills", tags=["skills"])


@router.get("", response_model=PaginatedResponse)
async def list_skills(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sort_by: str = Query("name", regex="^(name|demand|salary|growth)$"),
    db: Session = Depends(get_db)
):
    """
    List all active skills with filtering and search
    
    Query parameters:
    - search: Search skill name or description
    - category: Filter by skill category (language, framework, tool, backend-cloud, data-ai, soft-skill, certification)
    - sort_by: Sort by name, demand, salary, or growth
    """
    
    query = db.query(Skill).filter(Skill.is_active == True)
    
    # Apply search
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            Skill.name.ilike(search_term) | 
            Skill.description.ilike(search_term)
        )
    
    # Apply category filter
    if category:
        query = query.filter(Skill.category == category)
    
    # Apply sorting
    if sort_by == "demand":
        query = query.order_by(Skill.demand_percentage.desc())
    elif sort_by == "salary":
        query = query.order_by(Skill.avg_salary_ghs.desc())
    elif sort_by == "growth":
        query = query.order_by(Skill.growth_rate.desc())
    else:  # name (default)
        query = query.order_by(Skill.name.asc())
    
    # Get total
    total = query.count()
    
    # Paginate
    skip = (page - 1) * per_page
    skills = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [SkillResponse.from_orm(skill) for skill in skills]
    }


@router.get("/{skill_id}", response_model=SkillResponse)
async def get_skill(
    skill_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific skill
    """
    
    skill = db.query(Skill).filter(
        Skill.id == skill_id,
        Skill.is_active == True
    ).first()
    
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
    
    return SkillResponse.from_orm(skill)


@router.post("", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    skill_data: SkillCreate,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Create a new skill (admin only)
    """
    
    # Check if skill already exists
    existing = db.query(Skill).filter(
        Skill.name.ilike(skill_data.name)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already exists"
        )
    
    new_skill = Skill(
        name=skill_data.name,
        category=skill_data.category,
        description=skill_data.description,
        demand_percentage=skill_data.demand_percentage,
        growth_rate=skill_data.growth_rate,
        avg_salary_ghs=skill_data.avg_salary_ghs
    )
    
    db.add(new_skill)
    db.commit()
    db.refresh(new_skill)
    
    logger.info(f"New skill created: {new_skill.id} - {new_skill.name}")
    
    return SkillResponse.from_orm(new_skill)


@router.put("/{skill_id}", response_model=SkillResponse)
async def update_skill(
    skill_id: UUID,
    skill_data: SkillUpdate,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update skill information (admin only)
    """
    
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
    
    # Update fields
    update_data = skill_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(skill, field, value)
    
    db.commit()
    db.refresh(skill)
    
    logger.info(f"Skill updated: {skill.id}")
    
    return SkillResponse.from_orm(skill)


@router.get("/demand/trends", response_model=dict)
async def get_demand_trends(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get skill demand trends showing most in-demand skills
    
    Returns:
    - skills: List of skills sorted by demand percentage
    - average_demand: Average demand across all skills
    - highest_demand: Skill with highest demand
    - lowest_demand: Skill with lowest demand
    """
    
    query = db.query(Skill).filter(Skill.is_active == True)
    
    if category:
        query = query.filter(Skill.category == category)
    
    skills = query.order_by(Skill.demand_percentage.desc()).limit(limit).all()
    
    if not skills:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No skills found"
        )
    
    # Calculate statistics
    all_skills = db.query(Skill).filter(Skill.is_active == True)
    if category:
        all_skills = all_skills.filter(Skill.category == category)
    all_skills = all_skills.all()
    
    demands = [s.demand_percentage for s in all_skills if s.demand_percentage]
    
    return {
        "trends": [
            {
                "name": s.name,
                "category": s.category,
                "demand_percentage": s.demand_percentage,
                "growth_rate": s.growth_rate,
                "avg_salary_ghs": float(s.avg_salary_ghs) if s.avg_salary_ghs else None
            }
            for s in skills
        ],
        "statistics": {
            "total_skills": len(all_skills),
            "average_demand": sum(demands) / len(demands) if demands else 0,
            "highest_demand": max(demands) if demands else 0,
            "lowest_demand": min(demands) if demands else 0
        },
        "category": category or "all"
    }


@router.get("/salary/analysis", response_model=dict)
async def get_salary_analysis(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get salary analysis by skill showing average salaries
    
    Returns:
    - top_paying: Skills with highest average salary
    - average_salary: Average salary across all skills
    - salary_by_category: Average salary grouped by category
    """
    
    query = db.query(Skill).filter(
        Skill.is_active == True,
        Skill.avg_salary_ghs.isnot(None)
    )
    
    if category:
        query = query.filter(Skill.category == category)
    
    skills = query.order_by(Skill.avg_salary_ghs.desc()).limit(limit).all()
    
    if not skills:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No salary data available"
        )
    
    # Get salary by category
    all_categories = db.query(Skill.category, func.avg(Skill.avg_salary_ghs))\
        .filter(Skill.is_active == True, Skill.avg_salary_ghs.isnot(None))\
        .group_by(Skill.category)\
        .all()
    
    category_salaries = {
        cat: float(avg_sal) if avg_sal else 0 
        for cat, avg_sal in all_categories
    }
    
    salaries = [float(s.avg_salary_ghs) for s in skills if s.avg_salary_ghs]
    
    return {
        "top_paying_skills": [
            {
                "name": s.name,
                "category": s.category,
                "avg_salary_ghs": float(s.avg_salary_ghs)
            }
            for s in skills
        ],
        "statistics": {
            "average_salary_ghs": sum(salaries) / len(salaries) if salaries else 0,
            "highest_salary_ghs": max(salaries) if salaries else 0,
            "lowest_salary_ghs": min(salaries) if salaries else 0
        },
        "salary_by_category": category_salaries,
        "currency": "GHS"
    }


@router.get("/category/list", response_model=dict)
async def list_skill_categories():
    """
    List all available skill categories
    """
    
    categories = [cat.value for cat in SkillCategory]
    
    return {
        "categories": categories,
        "count": len(categories)
    }


@router.get("/category/{category_name}", response_model=PaginatedResponse)
async def get_skills_by_category(
    category_name: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all skills in a specific category
    """
    
    # Validate category
    try:
        category = SkillCategory(category_name)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid category. Must be one of: {[c.value for c in SkillCategory]}"
        )
    
    query = db.query(Skill).filter(
        Skill.category == category,
        Skill.is_active == True
    ).order_by(Skill.name.asc())
    
    total = query.count()
    skip = (page - 1) * per_page
    skills = query.offset(skip).limit(per_page).all()
    
    pages = (total + per_page - 1) // per_page
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "data": [SkillResponse.from_orm(skill) for skill in skills]
    }


@router.get("/search/by-job/{job_id}", response_model=dict)
async def get_skills_for_job(
    job_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get all required and preferred skills for a job
    """
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return {
        "job_id": str(job_id),
        "job_title": job.title,
        "required_skills": [SkillResponse.from_orm(s) for s in job.required_skills],
        "preferred_skills": [SkillResponse.from_orm(s) for s in job.preferred_skills],
        "total_required": len(job.required_skills),
        "total_preferred": len(job.preferred_skills)
    }
