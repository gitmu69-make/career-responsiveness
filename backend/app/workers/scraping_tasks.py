"""
Celery tasks for web scraping job postings
Includes JobberMaNgh Ghana jobs portal scraper
"""

import logging
from datetime import datetime
from typing import List, Dict
from celery import shared_task, Task
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Job, Employer, Skill, User, UserType
from app.services.skill_extractor import SkillExtractor
from app.security import get_password_hash
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


class CallbackTask(Task):
    """Task that handles errors and logs"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error(f"Task failed: {task_id}, Error: {exc}")
        super().on_failure(exc, task_id, args, kwargs, einfo)
    
    def on_success(self, result, task_id, args, kwargs):
        logger.info(f"Task succeeded: {task_id}")
        super().on_success(result, task_id, args, kwargs)


@celery_app.task(base=CallbackTask, bind=True, max_retries=3, queue='scraping')
def scrape_all_jobs(self):
    """
    Master task to scrape jobs from all sources
    Runs on a schedule (hourly by default)
    """
    
    db = SessionLocal()
    try:
        logger.info("Starting job scraping for all sources...")
        
        # Import scrapers
        from app.scrapers.generic_job_scraper import GenericJobScraper
        
        results = {
            'total_scraped': 0,
            'total_created': 0,
            'total_updated': 0,
            'sources': {}
        }
        
        # Scrape from each source
        scrapers = [
            ('generic_jobs', GenericJobScraper()),
        ]
        
        for source_name, scraper in scrapers:
            try:
                logger.info(f"Scraping from {source_name}...")
                
                jobs = scraper.scrape()
                logger.info(f"Scraped {len(jobs)} jobs from {source_name}")
                
                # Store jobs in database
                created, updated = _save_jobs_to_db(jobs, source_name, db)
                
                results['sources'][source_name] = {
                    'scraped': len(jobs),
                    'created': created,
                    'updated': updated
                }
                
                results['total_scraped'] += len(jobs)
                results['total_created'] += created
                results['total_updated'] += updated
                
            except Exception as e:
                logger.error(f"Error scraping {source_name}: {e}")
                results['sources'][source_name] = {'error': str(e)}
        
        logger.info(f"Scraping complete. Results: {results}")
        
        return results
        
    except Exception as exc:
        logger.error(f"Master scraping task failed: {exc}")
        # Retry after 5 minutes
        raise self.retry(exc=exc, countdown=300)
        
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3, queue='processing')
def extract_job_skills(self, job_id: str):
    """
    Extract and tag skills from a job description
    Called asynchronously for each new job
    """
    
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.warning(f"Job not found: {job_id}")
            return {"error": "Job not found"}
        
        logger.info(f"Extracting skills for job: {job.title}")
        
        # Extract skills from description
        skill_extractor = SkillExtractor()
        extracted_skills = skill_extractor.extract_skills_from_text(
            job.description or "",
            db,
            max_skills=10
        )
        
        logger.info(f"Extracted {len(extracted_skills)} skills for job {job_id}")
        
        if extracted_skills:
            # Get skill objects
            skills = db.query(Skill).filter(
                Skill.id.in_([s['id'] for s in extracted_skills])
            ).all()
            
            # Attach skills to job (first 5 as required)
            job.required_skills = skills[:5]
            if len(skills) > 5:
                job.preferred_skills = skills[5:10]
        
        db.commit()
        
        return {
            "status": "success",
            "job_id": job_id,
            "skills_extracted": len(extracted_skills)
        }
        
    except Exception as exc:
        logger.error(f"Error extracting skills for job {job_id}: {exc}")
        raise self.retry(exc=exc, countdown=120)
        
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=2, queue='processing')
def enrich_job_data(self, job_id: str):
    """
    Enrich job data with additional information
    - Extract skills
    - Normalize industry/location
    - Calculate demand scores
    """
    
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            return {"error": "Job not found"}
        
        logger.info(f"Enriching job data: {job.title}")
        
        # Extract skills
        extract_job_skills.delay(str(job.id))
        
        # Normalize data
        if job.industry:
            job.industry = job.industry.strip().title()
        if job.location:
            job.location = job.location.strip().title()
        
        db.commit()
        
        return {
            "status": "success",
            "job_id": job_id,
            "enriched": True
        }
        
    except Exception as exc:
        logger.error(f"Error enriching job {job_id}: {exc}")
        raise self.retry(exc=exc, countdown=60)
        
    finally:
        db.close()


@celery_app.task(queue='analytics')
def calculate_job_statistics():
    """
    Calculate job market statistics
    - Most in-demand skills
    - Salary trends
    - Industry trends
    """
    
    db = SessionLocal()
    try:
        logger.info("Calculating job market statistics...")
        
        from sqlalchemy import func
        
        # Get top skills from active jobs
        top_skills = db.query(
            Skill.name,
            func.count(Skill.id).label('count')
        ).join(
            Job.required_skills
        ).filter(
            Job.is_active == True
        ).group_by(Skill.name).order_by(
            func.count(Skill.id).desc()
        ).limit(20).all()
        
        # Get average salaries by industry
        industry_stats = db.query(
            Job.industry,
            func.avg(Job.salary_min).label('avg_min'),
            func.avg(Job.salary_max).label('avg_max'),
            func.count(Job.id).label('count')
        ).filter(
            Job.is_active == True,
            Job.salary_min.isnot(None)
        ).group_by(Job.industry).all()
        
        stats = {
            "timestamp": datetime.utcnow().isoformat(),
            "top_skills": [
                {"name": skill, "count": count} 
                for skill, count in top_skills
            ],
            "industry_stats": [
                {
                    "industry": industry,
                    "avg_salary_min": float(avg_min) if avg_min else None,
                    "avg_salary_max": float(avg_max) if avg_max else None,
                    "job_count": count
                }
                for industry, avg_min, avg_max, count in industry_stats
            ]
        }
        
        logger.info(f"Calculated statistics for {len(stats['industry_stats'])} industries")
        
        return stats
        
    except Exception as e:
        logger.error(f"Error calculating statistics: {e}")
        raise
        
    finally:
        db.close()


@celery_app.task(queue='scraping')
def scrape_linkedin_jobs():
    """
    Scrape jobs from LinkedIn
    Falls back to generic scraper if LinkedIn-specific not available
    """
    
    logger.info("Starting LinkedIn job scrape...")
    
    try:
        # Try LinkedIn-specific scraper
        from app.scrapers.generic_job_scraper import GenericJobScraper
        
        scraper = GenericJobScraper(source='linkedin')
        jobs = scraper.scrape()
        
        logger.info(f"Scraped {len(jobs)} jobs from LinkedIn")
        
        # Save to database
        db = SessionLocal()
        try:
            created, updated = _save_jobs_to_db(jobs, 'linkedin', db)
            return {
                "source": "linkedin",
                "scraped": len(jobs),
                "created": created,
                "updated": updated
            }
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error scraping LinkedIn: {e}")
        raise


@celery_app.task(bind=True, max_retries=3, queue='scraping')
def scrape_jobberman_jobs(self, pages: int = 3, jobs_per_page: int = 20):
    """
    Celery task to scrape jobs from JobberMaNgh Ghana portal
    Runs asynchronously and saves to database
    
    Args:
        pages: Number of pages to scrape (default 3)
        jobs_per_page: Jobs per page (default 20)
    
    Returns:
        Dict with scraping results
    """
    
    try:
        logger.info(f"Starting JobberMaNgh scraping: {pages} pages, {jobs_per_page} jobs/page")
        
        # Import and initialize scraper
        from app.scrapers.jobberman_scraper import JobberManScraper
        
        scraper = JobberManScraper()
        jobs = scraper.scrape_multiple_pages(pages=pages, jobs_per_page=jobs_per_page)
        
        if not jobs:
            logger.warning("No jobs scraped from JobberMaNgh")
            return {
                "status": "no_jobs",
                "jobs_scraped": 0,
                "jobs_saved": 0,
                "source": "jobberman"
            }
        
        # Save to database
        db = SessionLocal()
        try:
            created, updated = _save_jobberman_jobs(jobs, db)
            
            logger.info(f"JobberMaNgh scraping completed: {created} created, {updated} updated")
            
            return {
                "status": "success",
                "jobs_scraped": len(jobs),
                "jobs_created": created,
                "jobs_updated": updated,
                "source": "jobberman"
            }
        finally:
            db.close()
        
    except Exception as exc:
        logger.error(f"Error scraping JobberMaNgh: {exc}", exc_info=True)
        
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)


@celery_app.task
def scrape_jobberman_job_details(job_id: str, source_url: str):
    """
    Celery task to scrape detailed job information from JobberMaNgh
    
    Args:
        job_id: UUID of job in database
        source_url: URL of job posting
    
    Returns:
        Dict with details or error message
    """
    
    try:
        logger.info(f"Scraping details for job {job_id} from {source_url}")
        
        from app.scrapers.jobberman_scraper import JobberManScraper
        
        scraper = JobberManScraper()
        details = scraper.scrape_job_details(source_url)
        
        if details:
            # Update job in database with full details
            db = SessionLocal()
            try:
                job = db.query(Job).filter(Job.id == job_id).first()
                if job:
                    job.description = details.get('full_description', job.description)
                    # Could add requirements, benefits, deadline, etc here
                    db.commit()
                    logger.info(f"Updated job {job_id} with detailed information")
                    return {"status": "success", "job_id": str(job_id)}
            finally:
                db.close()
        
        return {"status": "no_details", "job_id": str(job_id)}
        
    except Exception as exc:
        logger.error(f"Error scraping job details: {exc}")
        return {"status": "error", "job_id": str(job_id), "error": str(exc)}


# ==================== Helper Functions ====================

def _save_jobs_to_db(
    jobs: List[Dict],
    source: str,
    db: Session
) -> tuple:
    """
    Save scraped jobs to database
    
    Returns:
        (created_count, updated_count)
    """
    
    created_count = 0
    updated_count = 0
    
    for job_data in jobs:
        # Check if job already exists (by source URL)
        existing_job = None
        
        if job_data.get('source_url'):
            existing_job = db.query(Job).filter(
                Job.source_url == job_data['source_url']
            ).first()
        
        if existing_job:
            # Update existing job
            for key, value in job_data.items():
                if hasattr(existing_job, key) and key not in ['id', 'created_at']:
                    setattr(existing_job, key, value)
            updated_count += 1
            
        else:
            # Create new job
            try:
                new_job = Job(
                    title=job_data.get('title', 'Unknown'),
                    company_id=job_data.get('company_id'),
                    description=job_data.get('description'),
                    salary_min=job_data.get('salary_min'),
                    salary_max=job_data.get('salary_max'),
                    location=job_data.get('location'),
                    job_type=job_data.get('job_type', 'full-time'),
                    industry=job_data.get('industry'),
                    source=source,
                    source_url=job_data.get('source_url'),
                    is_active=True
                )
                db.add(new_job)
                created_count += 1
                
                # Queue skill extraction
                extract_job_skills.delay(str(new_job.id))
                
            except Exception as e:
                logger.error(f"Error creating job: {e}")
                continue
    
    db.commit()
    logger.info(f"Saved jobs to database: {created_count} created, {updated_count} updated")
    
    return created_count, updated_count


def _save_jobberman_jobs(jobs: List[Dict], db: Session) -> tuple:
    """
    Save JobberMaNgh scraped jobs to database
    
    Args:
        jobs: List of job dictionaries from JobberMaNgh scraper
        db: Database session
    
    Returns:
        (created_count, updated_count)
    """
    
    created_count = 0
    updated_count = 0
    
    try:
        # Get or create default company for JobberMaNgh
        default_company = _get_or_create_jobberman_company(db)
        
        for job_data in jobs:
            try:
                # Check if job already exists (by source_url)
                existing_job = None
                
                if job_data.get('source_url'):
                    existing_job = db.query(Job).filter(
                        Job.source_url == job_data['source_url']
                    ).first()
                
                if existing_job:
                    # Update existing job
                    existing_job.title = job_data.get('title', existing_job.title)
                    existing_job.description = job_data.get('description', existing_job.description)
                    existing_job.location = job_data.get('location', existing_job.location)
                    existing_job.job_type = job_data.get('job_type', existing_job.job_type)
                    existing_job.industry = job_data.get('industry', existing_job.industry)
                    if job_data.get('salary_min'):
                        existing_job.salary_min = job_data['salary_min']
                    if job_data.get('salary_max'):
                        existing_job.salary_max = job_data['salary_max']
                    updated_count += 1
                    
                else:
                    # Create new job
                    new_job = Job(
                        title=job_data.get('title', 'Unknown Job'),
                        company_id=default_company.id,
                        description=job_data.get('description', ''),
                        location=job_data.get('location', 'Ghana'),
                        job_type=job_data.get('job_type', 'full-time'),
                        industry=job_data.get('industry', 'Technology'),
                        salary_min=job_data.get('salary_min'),
                        salary_max=job_data.get('salary_max'),
                        salary_currency='GHS',
                        source='JobberMaNgh',
                        source_url=job_data.get('source_url', ''),
                        is_active=True
                    )
                    db.add(new_job)
                    db.flush()
                    created_count += 1
                    
                    # Queue skill extraction
                    extract_job_skills.delay(str(new_job.id))
                    
            except Exception as e:
                logger.warning(f"Error saving job '{job_data.get('title')}': {e}")
                continue
        
        db.commit()
        logger.info(f"JobberMaNgh jobs saved: {created_count} created, {updated_count} updated")
        
        return created_count, updated_count
        
    except Exception as e:
        logger.error(f"Error in _save_jobberman_jobs: {e}")
        db.rollback()
        return 0, 0


def _get_or_create_jobberman_company(db: Session) -> Employer:
    """
    Get or create default company for JobberMaNgh scraped jobs
    """
    
    JOBBERMAN_EMAIL = "jobs@jobberman.com.gh"
    
    try:
        # Try to find existing JobberMaNgh company
        user = db.query(User).filter(User.email == JOBBERMAN_EMAIL).first()
        
        if user and hasattr(user, 'employer_profile') and user.employer_profile:
            return user.employer_profile
        
        # Create new user if needed
        if not user:
            user = User(
                email=JOBBERMAN_EMAIL,
                hashed_password=get_password_hash("secure-jobberman-password-2024"),
                first_name="JobberMaNgh",
                last_name="Portal",
                user_type=UserType.employer,
                is_active=True
            )
            db.add(user)
            db.flush()
        
        # Create employer profile
        employer = Employer(
            user_id=user.id,
            company_name="JobberMaNgh Ghana",
            industry="Job Portal",
            website="https://jobberman.com.gh"
        )
        db.add(employer)
        db.commit()
        db.refresh(employer)
        
        logger.info("Created JobberMaNgh default company")
        return employer
        
    except Exception as e:
        logger.error(f"Error creating JobberMaNgh company: {e}")
        db.rollback()
        raise

