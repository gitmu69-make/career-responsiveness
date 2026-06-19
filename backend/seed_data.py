"""
Database seed data - Populate database with initial data
"""

import json
from sqlalchemy.orm import Session
from app.database import SessionLocal, Base, engine
from app.models import (
    User, Student, Employer, Job, Skill, Certification, University, 
    Program, Course, UserType, SkillCategory, JobType
)
from app.security import PasswordHasher
import logging

logger = logging.getLogger(__name__)


def seed_database():
    """Populate database with initial data"""
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if data already exists
        if db.query(User).first():
            logger.info("Database already seeded")
            return
        
        logger.info("Seeding database...")
        
        # ===== SEED UNIVERSITIES =====
        universities = [
            University(
                name="KNUST (Kwame Nkrumah University of Science and Technology)",
                location="Kumasi",
                country="Ghana",
                website="https://www.knust.edu.gh",
                description="Leading technical university in Ghana"
            ),
            University(
                name="University of Ghana, Legon",
                location="Accra",
                country="Ghana",
                website="https://www.ug.edu.gh",
                description="Premier research university in Ghana"
            ),
            University(
                name="Ashesi University",
                location="Berekuso",
                country="Ghana",
                website="https://www.ashesi.edu.gh",
                description="Private research university"
            ),
        ]
        db.add_all(universities)
        db.flush()
        logger.info(f"✓ Created {len(universities)} universities")
        
        # ===== SEED PROGRAMS =====
        programs = [
            Program(
                university_id=universities[0].id,
                name="BSc Computer Science",
                degree_type="BSc",
                field_of_study="Computer Science",
                duration_years=4,
                description="Comprehensive computer science degree"
            ),
            Program(
                university_id=universities[1].id,
                name="BSc Information Technology",
                degree_type="BSc",
                field_of_study="Information Technology",
                duration_years=4,
                description="Information technology focused degree"
            ),
        ]
        db.add_all(programs)
        db.flush()
        logger.info(f"✓ Created {len(programs)} programs")
        
        # ===== SEED SKILLS =====
        skills_data = [
            ("React", SkillCategory.FRAMEWORK, 85, 14.5, 8500),
            ("TypeScript", SkillCategory.LANGUAGE, 72, 18.2, 9000),
            ("Node.js", SkillCategory.BACKEND_CLOUD, 68, 11.3, 8200),
            ("Next.js", SkillCategory.FRAMEWORK, 65, 24.1, 10000),
            ("Python", SkillCategory.LANGUAGE, 62, 15.4, 8000),
            ("PostgreSQL", SkillCategory.BACKEND_CLOUD, 78, 5.6, 7800),
            ("Docker", SkillCategory.TOOL, 38, 21.0, 9800),
            ("AWS", SkillCategory.BACKEND_CLOUD, 45, 28.5, 12000),
            ("Git", SkillCategory.TOOL, 92, 3.1, 6500),
            ("REST APIs", SkillCategory.BACKEND_CLOUD, 88, 8.4, 8000),
            ("Flutter", SkillCategory.FRAMEWORK, 58, 19.8, 7500),
            ("Tailwind CSS", SkillCategory.FRAMEWORK, 72, 20.0, 8000),
            ("JavaScript", SkillCategory.LANGUAGE, 95, 5.0, 7500),
            ("Java", SkillCategory.LANGUAGE, 65, 2.3, 8500),
            ("SQL", SkillCategory.BACKEND_CLOUD, 88, 4.2, 7500),
            ("Problem Solving", SkillCategory.SOFT_SKILL, 100, 0.0, 5000),
            ("Communication", SkillCategory.SOFT_SKILL, 95, 0.0, 4500),
            ("Team Collaboration", SkillCategory.SOFT_SKILL, 90, 0.0, 4500),
        ]
        
        skills = []
        for name, category, demand, growth, salary in skills_data:
            skill = Skill(
                name=name,
                category=category,
                demand_percentage=demand,
                growth_rate=growth,
                avg_salary_ghs=salary
            )
            skills.append(skill)
        
        db.add_all(skills)
        db.flush()
        logger.info(f"✓ Created {len(skills)} skills")
        
        # ===== SEED CERTIFICATIONS =====
        certifications = [
            Certification(
                name="AWS Certified Solutions Architect",
                provider="AWS",
                cost_usd=150,
                duration_hours=40,
                difficulty="intermediate",
                job_relevance_score=95,
                url="https://aws.amazon.com/certification/"
            ),
            Certification(
                name="Google Cloud Associate Cloud Engineer",
                provider="Google",
                cost_usd=200,
                duration_hours=50,
                difficulty="intermediate",
                job_relevance_score=90,
                url="https://cloud.google.com/certification"
            ),
            Certification(
                name="Scrum Master (CSM)",
                provider="Scrum Alliance",
                cost_usd=385,
                duration_hours=16,
                difficulty="beginner",
                job_relevance_score=85,
                url="https://www.scrumallianceorg"
            ),
            Certification(
                name="Google Data Analytics Professional Certificate",
                provider="Google",
                cost_usd=39,
                duration_hours=200,
                difficulty="beginner",
                job_relevance_score=80,
                url="https://www.coursera.org/professional-certificates/google-data-analytics"
            ),
        ]
        db.add_all(certifications)
        db.flush()
        logger.info(f"✓ Created {len(certifications)} certifications")
        
        # ===== SEED DEMO USERS & EMPLOYERS =====
        
        # Create test student user
        student_user = User(
            email="kofi@example.com",
            password_hash=PasswordHasher.hash_password("password123"),
            first_name="Kofi",
            last_name="Owusu",
            user_type=UserType.STUDENT,
            is_active=True,
            is_verified=True
        )
        db.add(student_user)
        db.flush()
        
        # Create student profile
        student_profile = Student(
            user_id=student_user.id,
            university_id=universities[0].id,
            program_id=programs[0].id,
            current_level="Level 300",
            gpa="3.8",
            expected_graduation="2025-06-30",
            career_goals="Full-Stack Developer at a fintech company"
        )
        db.add(student_profile)
        db.flush()
        logger.info("✓ Created test student user")
        
        # Create employer users and companies
        employers_data = [
            ("hubtel@example.com", "Hubtel Ghana"),
            ("zeepay@example.com", "Zeepay Ghana"),
            ("jumia@example.com", "Jumia Ghana"),
            ("mtn@example.com", "MTN Ghana"),
        ]
        
        employers_list = []
        for email, company_name in employers_data:
            emp_user = User(
                email=email,
                password_hash=PasswordHasher.hash_password("password123"),
                first_name=company_name.split()[0],
                last_name="HR",
                user_type=UserType.EMPLOYER,
                is_active=True,
                is_verified=True
            )
            db.add(emp_user)
            db.flush()
            
            employer = Employer(
                user_id=emp_user.id,
                company_name=company_name,
                location="Accra",
                industry="Technology"
            )
            db.add(employer)
            employers_list.append(employer)
        
        db.flush()
        logger.info(f"✓ Created {len(employers_list)} employer accounts")
        
        # ===== SEED JOBS =====
        jobs_data = [
            {
                "title": "Junior Full-Stack Developer",
                "company": employers_list[0],  # Hubtel
                "description": "Join Hubtel's engineering team...",
                "salary_min": 7500,
                "salary_max": 12000,
                "location": "Accra",
                "job_type": JobType.FULL_TIME,
                "industry": "Fintech",
                "required_skill_names": ["React", "Next.js", "TypeScript", "Node.js", "PostgreSQL"],
                "preferred_skill_names": ["Docker", "AWS"]
            },
            {
                "title": "Mobile App Developer (Flutter)",
                "company": employers_list[1],  # Zeepay
                "description": "Help build mobile payment solutions...",
                "salary_min": 6000,
                "salary_max": 10000,
                "location": "Accra",
                "job_type": JobType.FULL_TIME,
                "industry": "Fintech",
                "required_skill_names": ["Flutter", "Dart", "REST APIs", "Git"],
                "preferred_skill_names": ["Firebase", "Problem Solving"]
            },
            {
                "title": "Data Analyst",
                "company": employers_list[2],  # Jumia
                "description": "Analyze e-commerce data...",
                "salary_min": 5000,
                "salary_max": 8000,
                "location": "Accra",
                "job_type": JobType.FULL_TIME,
                "industry": "E-Commerce",
                "required_skill_names": ["Python", "SQL", "PostgreSQL"],
                "preferred_skill_names": ["Problem Solving", "Communication"]
            },
            {
                "title": "Cloud Infrastructure Engineer",
                "company": employers_list[3],  # MTN
                "description": "Manage cloud infrastructure...",
                "salary_min": 9000,
                "salary_max": 14000,
                "location": "Accra",
                "job_type": JobType.FULL_TIME,
                "industry": "Telecom",
                "required_skill_names": ["AWS", "Docker", "Linux", "Python"],
                "preferred_skill_names": ["Kubernetes", "Problem Solving"]
            },
        ]
        
        jobs = []
        for job_data in jobs_data:
            required_skill_names = job_data.pop("required_skill_names")
            preferred_skill_names = job_data.pop("preferred_skill_names")
            
            job = Job(**job_data)
            
            # Add skills
            for skill in skills:
                if skill.name in required_skill_names:
                    job.required_skills.append(skill)
                elif skill.name in preferred_skill_names:
                    job.preferred_skills.append(skill)
            
            jobs.append(job)
        
        db.add_all(jobs)
        db.flush()
        logger.info(f"✓ Created {len(jobs)} job postings")
        
        # Commit all changes
        db.commit()
        logger.info("✅ Database seeding completed successfully!")
        
    except Exception as e:
        logger.error(f"Error seeding database: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import logging as log_module
    log_module.basicConfig(level=log_module.INFO)
    seed_database()
