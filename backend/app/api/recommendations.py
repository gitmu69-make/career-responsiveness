"""
Job and learning recommendations API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
import logging

from app.database import get_db
from app.models import Student, Job, LearningPath, EmployabilityScore, Skill, Certification
from app.schemas import PaginatedResponse, LearningPathResponse
from app.security import get_current_student, get_current_user
from app.services import RecommendationEngine, EmployabilityScorer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])

# Initialize services
recommendation_engine = RecommendationEngine()
employability_scorer = EmployabilityScorer()


@router.get("/jobs", response_model=List[dict])
async def get_recommended_jobs(
    limit: int = Query(10, ge=1, le=50),
    min_score: int = Query(50, ge=0, le=100),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get personalized job recommendations for current student
    
    Based on:
    - Student's existing skills
    - Previous job analyses
    - Employability scores
    - Career goals
    
    Query parameters:
    - limit: Number of recommendations (1-50, default 10)
    - min_score: Minimum employability score to include (0-100, default 50)
    """
    
    # Get top recommendations
    recommendations = recommendation_engine.get_top_recommendations(
        current_student,
        db,
        limit=limit
    )
    
    # Filter by minimum score
    filtered = [r for r in recommendations if r['employability_score'] >= min_score]
    
    return filtered[:limit]


@router.get("/learning-path/{job_id}", response_model=dict)
async def get_learning_path(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get personalized learning path to reach a target job
    
    Returns:
    - Phased learning plan
    - Skills to acquire
    - Recommended certifications
    - Portfolio projects
    - Timeline
    """
    
    # Get job
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Check if student already has a learning path for this job
    existing_path = db.query(LearningPath).filter(
        LearningPath.student_id == current_student.id,
        LearningPath.target_job_id == job_id
    ).first()
    
    if existing_path:
        return LearningPathResponse.from_orm(existing_path)
    
    # Calculate employability score to get skill gaps
    emp_score = employability_scorer.score_student_vs_job(
        current_student, job, db
    )
    
    gap_analysis = emp_score.gap_analysis or {}
    missing_skills = gap_analysis.get("missing_skills", [])
    
    # Generate learning path
    learning_path = recommendation_engine.generate_learning_path(
        current_student,
        job,
        missing_skills,
        db
    )
    
    return LearningPathResponse.from_orm(learning_path)


@router.get("/certifications", response_model=List[dict])
async def get_recommended_certifications(
    limit: int = Query(5, ge=1, le=20),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get recommended certifications for current student
    
    Based on:
    - Most common missing skills
    - High-demand certifications
    - Career goals
    """
    
    # Get all employability scores for student
    scores = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id
    ).all()
    
    if not scores:
        return []
    
    # Collect missing skills from all analyzed jobs
    all_missing_skills = set()
    for score in scores:
        gap = score.gap_analysis or {}
        all_missing_skills.update(gap.get("missing_skills", []))
    
    # Find certifications that cover these skills
    relevant_certs = []
    
    certifications = db.query(Certification).filter(
        Certification.is_active == True
    ).all()
    
    for cert in certifications:
        # Simple matching: check if cert name contains skill keywords
        cert_lower = cert.name.lower()
        
        matching_skills = [
            skill for skill in all_missing_skills
            if skill.lower() in cert_lower
        ]
        
        if matching_skills:
            relevant_certs.append({
                "name": cert.name,
                "provider": cert.provider,
                "description": cert.description,
                "cost_ghs": float(cert.cost_ghs) if cert.cost_ghs else None,
                "duration_hours": cert.duration_hours,
                "difficulty": cert.difficulty,
                "url": cert.url,
                "matching_skills": matching_skills,
                "job_relevance": cert.job_relevance_score or 0
            })
    
    # Sort by job relevance
    relevant_certs.sort(key=lambda x: x['job_relevance'], reverse=True)
    
    return relevant_certs[:limit]


@router.get("/projects", response_model=dict)
async def get_project_recommendations(
    job_id: Optional[UUID] = None,
    skill_names: Optional[List[str]] = Query(None),
    difficulty: str = Query("intermediate", regex="^(beginner|intermediate|advanced)$"),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get portfolio project recommendations
    
    Query parameters:
    - job_id: Target job for projects (optional)
    - skill_names: Specific skills to practice (optional)
    - difficulty: beginner, intermediate, or advanced
    """
    
    projects = {
        "difficulty": difficulty,
        "projects": [],
        "total_projects": 0
    }
    
    # Determine skills to build with
    skills_to_use = []
    
    if job_id:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            skills_to_use = [s.name for s in job.required_skills[:3]]
    
    if skill_names:
        skills_to_use = skill_names
    
    # Generate project ideas
    project_templates = {
        "beginner": [
            {
                "title": "Simple Data Visualization Tool",
                "description": "Create a tool to visualize job market data with charts and graphs",
                "tech_stack": ["Python", "Pandas", "Matplotlib"],
                "duration_weeks": 1,
                "skills_practiced": ["Python", "Data Analysis"],
                "github_template": "https://github.com/example/viz-tool"
            },
            {
                "title": "Job Search Scraper",
                "description": "Build a CLI tool to search and save job listings",
                "tech_stack": ["Python", "BeautifulSoup", "SQLite"],
                "duration_weeks": 1,
                "skills_practiced": ["Python", "Web Scraping", "SQL"],
                "github_template": "https://github.com/example/job-scraper"
            }
        ],
        "intermediate": [
            {
                "title": "Job Matching Web Application",
                "description": "Build a web app that matches users to jobs and shows compatibility scores",
                "tech_stack": ["React", "FastAPI", "PostgreSQL"],
                "duration_weeks": 2,
                "skills_practiced": ["Full Stack", "API Design", "Database Design"],
                "github_template": "https://github.com/example/job-matcher"
            },
            {
                "title": "Career Intelligence Dashboard",
                "description": "Create a dashboard showing job market trends, salary data, and skill demand",
                "tech_stack": ["React", "Node.js", "MongoDB"],
                "duration_weeks": 2,
                "skills_practiced": ["Frontend", "Backend", "Data Visualization"],
                "github_template": "https://github.com/example/career-dashboard"
            }
        ],
        "advanced": [
            {
                "title": "AI-Powered Recommendation Engine",
                "description": "Build ML model to recommend jobs and learning paths",
                "tech_stack": ["Python", "scikit-learn", "FastAPI"],
                "duration_weeks": 3,
                "skills_practiced": ["Machine Learning", "Data Science", "API Design"],
                "github_template": "https://github.com/example/ml-recommender"
            },
            {
                "title": "Distributed Job Scraping System",
                "description": "Create a scalable scraping system with Celery workers",
                "tech_stack": ["Python", "Celery", "Redis", "PostgreSQL"],
                "duration_weeks": 3,
                "skills_practiced": ["Distributed Systems", "Async Processing", "DevOps"],
                "github_template": "https://github.com/example/scraper-system"
            }
        ]
    }
    
    # Get templates for difficulty level
    templates = project_templates.get(difficulty, [])
    
    # Customize with actual skills if provided
    for template in templates:
        project = template.copy()
        
        if skills_to_use:
            project['tech_stack'] = skills_to_use + template['tech_stack'][len(skills_to_use):]
            project['skills_practiced'] = skills_to_use + template['skills_practiced'][len(skills_to_use):]
        
        projects["projects"].append(project)
    
    projects["total_projects"] = len(projects["projects"])
    
    return projects


@router.post("/update-path/{path_id}", response_model=dict)
async def update_learning_path(
    path_id: UUID,
    progress_percentage: int = Query(..., ge=0, le=100),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Update progress on a learning path
    """
    
    path = db.query(LearningPath).filter(
        LearningPath.id == path_id,
        LearningPath.student_id == current_student.id
    ).first()
    
    if not path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learning path not found"
        )
    
    # Update progress
    path.progress_percentage = progress_percentage
    
    # Update status
    if progress_percentage == 0:
        path.status = "not_started"
    elif progress_percentage == 100:
        path.status = "completed"
    else:
        path.status = "in_progress"
    
    db.commit()
    db.refresh(path)
    
    logger.info(f"Updated learning path {path_id} to {progress_percentage}% progress")
    
    return {
        "message": "Learning path updated",
        "path_id": str(path_id),
        "progress_percentage": progress_percentage,
        "status": path.status
    }


@router.get("/skill-learning-path", response_model=dict)
async def get_skill_learning_order(
    skill_names: List[str] = Query(..., description="Skills to learn"),
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get optimal learning order for skills
    
    Returns skills prioritized by:
    - Market demand (high demand first)
    - Learning difficulty (easier first)
    - Skill prerequisites
    """
    
    if not skill_names or len(skill_names) > 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide 1-20 skill names"
        )
    
    # Get skill learning path
    learning_path = recommendation_engine.get_skill_learning_path(skill_names, db)
    
    return learning_path


@router.get("/next-steps/{job_id}", response_model=List[dict])
async def get_next_steps(
    job_id: UUID,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get specific, actionable next steps to reach a job
    
    Returns prioritized action items with timelines
    """
    
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Get employability score
    emp_score = employability_scorer.score_student_vs_job(
        current_student, job, db
    )
    
    gap_analysis = emp_score.gap_analysis or {}
    
    # Get next steps
    next_steps = recommendation_engine.recommend_next_steps(
        current_student,
        job,
        gap_analysis,
        db
    )
    
    return next_steps


@router.get("/career-roadmap", response_model=dict)
async def get_career_roadmap(
    target_job_title: Optional[str] = None,
    current_student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Get personalized career roadmap
    
    Shows progression from current skills to career goals
    Includes milestones and recommended steps
    """
    
    # Get all analyzed jobs
    scores = db.query(EmployabilityScore).filter(
        EmployabilityScore.student_id == current_student.id
    ).order_by(EmployabilityScore.overall_score.desc()).all()
    
    roadmap = {
        "current_skills": [],
        "career_progression": [],
        "milestones": [],
        "estimated_timeline_months": 0
    }
    
    if not scores:
        roadmap["message"] = "Start analyzing jobs to build your career roadmap!"
        return roadmap
    
    # Extract current skills
    if current_student.skills_json:
        roadmap["current_skills"] = list(current_student.skills_json.keys())
    
    # Create progression plan
    for i, score in enumerate(scores[:5]):  # Top 5 jobs
        job = db.query(Job).filter(Job.id == score.job_id).first()
        if job:
            gap = score.gap_analysis or {}
            roadmap["career_progression"].append({
                "step": i + 1,
                "job_title": job.title,
                "employability_score": score.overall_score,
                "missing_skills": gap.get("missing_skills", []),
                "estimated_weeks": len(gap.get("missing_skills", [])) + 2
            })
    
    # Add milestones
    roadmap["milestones"] = [
        {
            "month": 1,
            "milestone": "Learn first skill & build project",
            "outcome": "Improve employability by 20%"
        },
        {
            "month": 2,
            "milestone": "Complete certification or 2 projects",
            "outcome": "Improve employability by another 20%"
        },
        {
            "month": 3,
            "milestone": "Build portfolio with 3+ projects",
            "outcome": "Ready for interviews"
        }
    ]
    
    # Calculate total timeline
    total_weeks = sum(s['estimated_weeks'] for s in roadmap['career_progression'] if 'estimated_weeks' in s)
    roadmap["estimated_timeline_months"] = max(1, (total_weeks // 4))
    
    return roadmap
