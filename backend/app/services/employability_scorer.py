"""
Employability scoring service
Calculates how well a student matches a job opportunity
"""

import logging
from typing import Optional, Dict, Tuple
from uuid import UUID
from sqlalchemy.orm import Session

from app.models import Student, Job, EmployabilityScore, Skill

logger = logging.getLogger(__name__)


class EmployabilityScorer:
    """
    Score student employability against jobs
    
    Scoring formula (0-100):
    - Required skills match (60%): How many required skills student has
    - Preferred skills match (20%): How many nice-to-have skills
    - Education level (10%): Student's academic level vs job requirements
    - Experience (10%): Relevant experience/projects
    """
    
    def __init__(self):
        self.weights = {
            'required_skills': 0.60,
            'preferred_skills': 0.20,
            'education': 0.10,
            'experience': 0.10
        }
    
    def score_student_vs_job(
        self,
        student: Student,
        job: Job,
        db: Session
    ) -> EmployabilityScore:
        """
        Calculate comprehensive employability score
        
        Returns:
            EmployabilityScore object with detailed breakdown
        """
        
        # Get student skills
        student_skill_ids = self._get_student_skill_ids(student)
        student_skill_names = self._get_student_skill_names(student, db)
        
        # Get job skills
        required_skill_ids = set(s.id for s in job.required_skills)
        preferred_skill_ids = set(s.id for s in job.preferred_skills)
        
        # Calculate skill matches
        required_matched = student_skill_ids & required_skill_ids
        preferred_matched = student_skill_ids & preferred_skill_ids
        
        # Score each component
        required_score = self._score_required_skills(
            len(required_matched),
            len(required_skill_ids)
        )
        
        preferred_score = self._score_preferred_skills(
            len(preferred_matched),
            len(preferred_skill_ids)
        )
        
        education_score = self._score_education(student, job)
        experience_score = self._score_experience(student)
        
        # Calculate overall score
        overall_score = int(
            required_score * self.weights['required_skills'] +
            preferred_score * self.weights['preferred_skills'] +
            education_score * self.weights['education'] +
            experience_score * self.weights['experience']
        )
        
        overall_score = min(100, max(0, overall_score))  # Clamp 0-100
        
        # Get skill names for gap analysis
        required_skill_names = set(s.name for s in job.required_skills)
        matched_skill_names = [s.name for s in job.required_skills if s.id in required_matched]
        missing_skill_names = [s.name for s in job.required_skills if s.id not in required_matched]
        
        # Build gap analysis
        gap_analysis = {
            'required_skills': list(required_skill_names),
            'matched_skills': matched_skill_names,
            'missing_skills': missing_skill_names,
            'matched_count': len(matched_skill_names),
            'missing_count': len(missing_skill_names),
            'preferred_matched': len(preferred_matched),
            'preferred_total': len(preferred_skill_ids),
            'education_score': education_score,
            'experience_score': experience_score
        }
        
        # Build recommendations
        recommendations = self._generate_recommendations(
            missing_skill_names,
            student,
            job,
            db
        )
        
        # Check if score already exists
        existing_score = db.query(EmployabilityScore).filter(
            EmployabilityScore.student_id == student.id,
            EmployabilityScore.job_id == job.id
        ).first()
        
        if existing_score:
            # Update existing score
            existing_score.overall_score = overall_score
            existing_score.matched_skills_count = len(matched_skill_names)
            existing_score.missing_skills_count = len(missing_skill_names)
            existing_score.gap_analysis = gap_analysis
            existing_score.recommendations = recommendations
            db.commit()
            db.refresh(existing_score)
            return existing_score
        
        # Create new score
        emp_score = EmployabilityScore(
            student_id=student.id,
            job_id=job.id,
            overall_score=overall_score,
            matched_skills_count=len(matched_skill_names),
            missing_skills_count=len(missing_skill_names),
            gap_analysis=gap_analysis,
            recommendations=recommendations
        )
        
        db.add(emp_score)
        db.commit()
        db.refresh(emp_score)
        
        logger.info(
            f"Employability score calculated: "
            f"Student {student.id} vs Job {job.id}: {overall_score}%"
        )
        
        return emp_score
    
    def score_batch_jobs(
        self,
        student: Student,
        jobs: list,
        db: Session
    ) -> Dict[UUID, int]:
        """
        Score a student against multiple jobs efficiently
        
        Returns:
            Dict mapping job_id to employability score
        """
        
        results = {}
        
        for job in jobs:
            score = self.score_student_vs_job(student, job, db)
            results[job.id] = score.overall_score
        
        return results
    
    def _get_student_skill_ids(self, student: Student) -> set:
        """Extract student's skill IDs"""
        
        if not student.skills_json:
            return set()
        
        # skills_json format: {"uuid": {"name": "...", "category": "..."}, ...}
        try:
            return set(UUID(skill_id) for skill_id in student.skills_json.keys())
        except (ValueError, TypeError):
            logger.warning(f"Invalid skills data for student {student.id}")
            return set()
    
    def _get_student_skill_names(self, student: Student, db: Session) -> set:
        """Extract student's skill names"""
        
        if not student.skills_json:
            return set()
        
        # Get actual skill objects
        skill_ids = self._get_student_skill_ids(student)
        
        if not skill_ids:
            return set()
        
        skills = db.query(Skill).filter(Skill.id.in_(skill_ids)).all()
        return set(s.name for s in skills)
    
    def _score_required_skills(
        self,
        matched_count: int,
        total_count: int
    ) -> float:
        """
        Score required skills match
        
        100% if all matched, scales down proportionally
        """
        
        if total_count == 0:
            return 100.0  # No required skills = good fit
        
        percentage = (matched_count / total_count) * 100
        
        # Apply curve: penalize gaps more heavily
        if percentage >= 80:
            return 100
        elif percentage >= 60:
            return 80
        elif percentage >= 40:
            return 50
        elif percentage >= 20:
            return 25
        else:
            return max(0, percentage / 2)  # Very low match
    
    def _score_preferred_skills(
        self,
        matched_count: int,
        total_count: int
    ) -> float:
        """
        Score preferred skills match
        
        Less critical than required skills
        """
        
        if total_count == 0:
            return 100.0
        
        return (matched_count / total_count) * 100
    
    def _score_education(self, student: Student, job: Job) -> float:
        """
        Score education level match
        
        Checks if student's academic level meets job requirements
        """
        
        # If no educational background, neutral score
        if not student.current_level:
            return 50.0
        
        # Parse student level (e.g., "Level 200", "Year 2", etc.)
        try:
            student_level = int(''.join(filter(str.isdigit, student.current_level)))
        except (ValueError, AttributeError):
            return 50.0
        
        # Most jobs expect graduates (Level 400+)
        # Internships/entry-level accept lower levels
        if job.job_type == "internship":
            return 100 if student_level >= 100 else 50
        
        # Full-time jobs typically require graduation
        return 100 if student_level >= 300 else 50
    
    def _score_experience(self, student: Student) -> float:
        """
        Score relevant experience
        
        Checks resume, projects, portfolio, etc.
        """
        
        experience_score = 50.0  # Baseline for student
        
        # Bonus if has resume
        if student.resume_url:
            experience_score += 20
        
        # Bonus for portfolio links
        if student.github_profile:
            experience_score += 15
        if student.linkedin_profile:
            experience_score += 15
        
        return min(100, experience_score)
    
    def _generate_recommendations(
        self,
        missing_skills: list,
        student: Student,
        job: Job,
        db: Session
    ) -> Dict:
        """
        Generate actionable recommendations for student
        """
        
        from app.models import Certification
        
        recommendations = {
            "priority_skills": missing_skills[:3],  # Top 3 to focus on
            "suggested_certifications": [],
            "suggested_projects": [],
            "timeline_weeks": len(missing_skills) + 2  # Est. time to readiness
        }
        
        # Find relevant certifications
        if missing_skills:
            certs = db.query(Certification).filter(
                Certification.is_active == True
            ).limit(2).all()
            
            recommendations["suggested_certifications"] = [
                {
                    "name": c.name,
                    "provider": c.provider,
                    "duration_hours": c.duration_hours
                }
                for c in certs
            ]
        
        # Suggest project ideas based on missing skills
        if missing_skills:
            recommendations["suggested_projects"] = [
                {
                    "title": f"Build a {job.industry} project",
                    "description": f"Create a portfolio project using {', '.join(missing_skills[:2])}",
                    "difficulty": "intermediate"
                }
            ]
        
        return recommendations
    
    def get_score_breakdown(
        self,
        emp_score: EmployabilityScore
    ) -> Dict:
        """Get human-readable score breakdown"""
        
        gap = emp_score.gap_analysis or {}
        
        return {
            "overall_score": f"{emp_score.overall_score}%",
            "match_percentage": f"{(emp_score.matched_skills_count / (emp_score.matched_skills_count + emp_score.missing_skills_count) * 100):.1f}%" 
                if (emp_score.matched_skills_count + emp_score.missing_skills_count) > 0 
                else "N/A",
            "matched_skills": emp_score.matched_skills_count,
            "missing_skills": emp_score.missing_skills_count,
            "required_skills": gap.get('required_skills', []),
            "matched_skill_names": gap.get('matched_skills', []),
            "missing_skill_names": gap.get('missing_skills', []),
            "recommendations": emp_score.recommendations or []
        }
