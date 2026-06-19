"""
Recommendation engine for generating learning paths and recommendations
"""

import logging
from typing import List, Dict, Optional
from uuid import UUID
from sqlalchemy.orm import Session

from app.models import Student, Job, LearningPath, Skill, Certification

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Generate personalized learning paths and recommendations for students
    """
    
    def __init__(self):
        self.skill_learning_time = {
            'beginner': 1,      # weeks
            'intermediate': 2,
            'advanced': 3,
            'expert': 4
        }
    
    def generate_learning_path(
        self,
        student: Student,
        target_job: Job,
        missing_skills: List[str],
        db: Session
    ) -> LearningPath:
        """
        Generate personalized learning path to reach target job
        
        Returns:
            LearningPath object with structured recommendations
        """
        
        # Estimate timeline
        base_weeks = sum(self.skill_learning_time.get('intermediate', 2) 
                        for _ in missing_skills)
        project_weeks = 2 if missing_skills else 0
        total_weeks = base_weeks + project_weeks
        
        # Determine difficulty
        difficulty = self._assess_difficulty(len(missing_skills))
        
        # Get learning resources
        resources = self._get_learning_resources(missing_skills, db)
        
        # Recommend certifications
        recommended_certs = self._recommend_certifications(
            missing_skills, target_job, db
        )
        
        # Recommend projects
        projects = self._recommend_projects(missing_skills, target_job)
        
        # Get skill IDs
        skill_ids = []
        for skill_name in missing_skills:
            skill = db.query(Skill).filter(
                Skill.name.ilike(skill_name),
                Skill.is_active == True
            ).first()
            if skill:
                skill_ids.append(skill.id)
        
        # Get cert IDs
        cert_ids = [c.id for c in recommended_certs]
        
        # Create learning path
        learning_path = LearningPath(
            student_id=student.id,
            target_job_id=target_job.id,
            goal=f"Become qualified for {target_job.title}",
            description=f"Learning path to master {len(missing_skills)} key skills for {target_job.title} role",
            status="not_started",
            progress_percentage=0,
            estimated_weeks=total_weeks,
            difficulty_level=difficulty,
            projects=projects,
            certifications=cert_ids,
            courses=[],
            skills_to_acquire=skill_ids
        )
        
        db.add(learning_path)
        db.commit()
        db.refresh(learning_path)
        
        logger.info(
            f"Learning path generated: {learning_path.id} for "
            f"student {student.id} targeting {target_job.title}"
        )
        
        return learning_path
    
    def get_top_recommendations(
        self,
        student: Student,
        db: Session,
        limit: int = 5
    ) -> List[Dict]:
        """
        Get top job recommendations for a student
        """
        
        from app.models import EmployabilityScore, Job
        
        # Get scores, sort by overall_score
        scores = db.query(EmployabilityScore).filter(
            EmployabilityScore.student_id == student.id
        ).order_by(EmployabilityScore.overall_score.desc()).limit(limit).all()
        
        recommendations = []
        
        for score in scores:
            job = db.query(Job).filter(Job.id == score.job_id).first()
            if job:
                recommendations.append({
                    "job_id": str(job.id),
                    "job_title": job.title,
                    "company_id": str(job.company_id),
                    "industry": job.industry,
                    "location": job.location,
                    "employability_score": score.overall_score,
                    "matched_skills": len(score.gap_analysis.get("matched_skills", [])) 
                        if score.gap_analysis else 0,
                    "missing_skills": score.gap_analysis.get("missing_skills", []) 
                        if score.gap_analysis else [],
                    "salary_range": {
                        "min": float(job.salary_min) if job.salary_min else None,
                        "max": float(job.salary_max) if job.salary_max else None,
                        "currency": "GHS"
                    },
                    "match_reason": self._get_match_reason(score, job)
                })
        
        return recommendations
    
    def get_skill_learning_path(
        self,
        skills: List[str],
        db: Session
    ) -> Dict:
        """
        Get learning order and resources for skills
        Prioritizes high-demand skills first
        """
        
        # Get skill details with demand
        skill_details = []
        
        for skill_name in skills:
            skill = db.query(Skill).filter(
                Skill.name.ilike(skill_name),
                Skill.is_active == True
            ).first()
            
            if skill:
                skill_details.append({
                    "name": skill.name,
                    "category": skill.category,
                    "demand": skill.demand_percentage or 0,
                    "salary": float(skill.avg_salary_ghs) if skill.avg_salary_ghs else None,
                    "learning_resources": skill.learning_resources or {}
                })
        
        # Sort by demand (high to low)
        skill_details.sort(key=lambda x: x["demand"], reverse=True)
        
        # Create learning phases
        phases = self._create_learning_phases(skill_details)
        
        return {
            "skills": skill_details,
            "learning_phases": phases,
            "total_weeks": self._estimate_total_time(skill_details),
            "difficulty": self._assess_difficulty(len(skills))
        }
    
    def recommend_next_steps(
        self,
        student: Student,
        job: Job,
        gap_analysis: Dict,
        db: Session
    ) -> List[Dict]:
        """
        Get specific next steps for student to reach job
        """
        
        missing_skills = gap_analysis.get("missing_skills", [])
        
        next_steps = []
        
        # Step 1: Priority skills to learn
        priority_skills = missing_skills[:3]
        next_steps.append({
            "priority": 1,
            "action": "Learn priority skills",
            "description": f"Focus on: {', '.join(priority_skills)}",
            "timeline": "Weeks 1-4",
            "resources": self._get_learning_resources(priority_skills, db)
        })
        
        # Step 2: Build portfolio project
        if len(missing_skills) > 0:
            next_steps.append({
                "priority": 2,
                "action": "Build portfolio project",
                "description": f"Create a {job.industry} project using {priority_skills[0]} (if applicable)",
                "timeline": "Weeks 3-4",
                "resources": {
                    "project_ideas": [
                        f"Build an app using {skill}" for skill in priority_skills[:2]
                    ]
                }
            })
        
        # Step 3: Get relevant certification
        next_steps.append({
            "priority": 3,
            "action": "Pursue relevant certification",
            "description": f"Complete certification in {job.industry if job.industry else 'technology'}",
            "timeline": "Weeks 4-8",
            "resources": self._recommend_certifications(missing_skills, job, db)
        })
        
        # Step 4: Network and practice interviews
        next_steps.append({
            "priority": 4,
            "action": "Network and interview practice",
            "description": f"Connect with professionals in {job.industry}, practice interviews",
            "timeline": "Ongoing",
            "resources": {
                "platforms": ["LinkedIn", "GitHub", "Portfolio Website"],
                "tips": [
                    "Update LinkedIn profile",
                    "Showcase projects on GitHub",
                    "Practice technical interviews"
                ]
            }
        })
        
        return next_steps
    
    # ==================== Helper Methods ====================
    
    def _assess_difficulty(self, num_missing_skills: int) -> str:
        """Assess learning difficulty based on gaps"""
        
        if num_missing_skills <= 2:
            return "easy"
        elif num_missing_skills <= 5:
            return "medium"
        else:
            return "hard"
    
    def _get_learning_resources(
        self,
        skills: List[str],
        db: Session
    ) -> Dict[str, list]:
        """Get curated learning resources for skills"""
        
        resources = {}
        
        for skill_name in skills:
            skill = db.query(Skill).filter(
                Skill.name.ilike(skill_name),
                Skill.is_active == True
            ).first()
            
            if skill and skill.learning_resources:
                resources[skill_name] = skill.learning_resources
            else:
                # Provide generic resources
                resources[skill_name] = [
                    f"Search '{skill_name}' on Udemy",
                    f"Official {skill_name} documentation",
                    f"YouTube tutorials on {skill_name}"
                ]
        
        return resources
    
    def _recommend_certifications(
        self,
        missing_skills: List[str],
        target_job: Job,
        db: Session
    ) -> List[Dict]:
        """Recommend certifications based on skills and job"""
        
        certs = db.query(Certification).filter(
            Certification.is_active == True
        ).limit(3).all()
        
        return [
            {
                "name": c.name,
                "provider": c.provider,
                "duration_hours": c.duration_hours,
                "cost_ghs": float(c.cost_ghs) if c.cost_ghs else None,
                "relevance": "high" if any(skill in c.name for skill in missing_skills) else "medium"
            }
            for c in certs
        ]
    
    def _recommend_projects(
        self,
        missing_skills: List[str],
        target_job: Job
    ) -> Dict[str, list]:
        """Recommend portfolio projects"""
        
        projects = {
            "beginner": [],
            "intermediate": [],
            "advanced": []
        }
        
        # Beginner project
        projects["beginner"] = [{
            "title": f"Build a basic {target_job.industry} tool",
            "description": f"Create a simple tool using {missing_skills[0] if missing_skills else 'your new skill'}",
            "duration_weeks": 1,
            "tech_stack": missing_skills[:2]
        }]
        
        # Intermediate project
        if len(missing_skills) > 0:
            projects["intermediate"] = [{
                "title": f"Full-featured {target_job.industry} application",
                "description": f"Build an application that showcases {', '.join(missing_skills[:3])} skills",
                "duration_weeks": 2,
                "tech_stack": missing_skills[:4]
            }]
        
        # Advanced project
        if len(missing_skills) > 3:
            projects["advanced"] = [{
                "title": f"Production-ready {target_job.industry} system",
                "description": "Build a scalable, deployed system for a real problem",
                "duration_weeks": 3,
                "tech_stack": missing_skills[:5]
            }]
        
        return projects
    
    def _create_learning_phases(self, skills: List[Dict]) -> List[Dict]:
        """Break down skills into learning phases"""
        
        phases = [
            {
                "phase": 1,
                "duration_weeks": 2,
                "focus": "Fundamentals",
                "skills": skills[:2] if len(skills) > 0 else []
            },
            {
                "phase": 2,
                "duration_weeks": 2,
                "focus": "Intermediate",
                "skills": skills[2:4] if len(skills) > 2 else []
            },
            {
                "phase": 3,
                "duration_weeks": 2,
                "focus": "Advanced",
                "skills": skills[4:] if len(skills) > 4 else []
            },
            {
                "phase": 4,
                "duration_weeks": 2,
                "focus": "Projects & Practice",
                "skills": ["Portfolio project", "Interview prep"]
            }
        ]
        
        return [p for p in phases if p["skills"]]
    
    def _estimate_total_time(self, skills: List[Dict]) -> int:
        """Estimate total learning time in weeks"""
        
        # 2 weeks base + 1 week per skill + 2 weeks projects
        return 2 + len(skills) + 2
    
    def _get_match_reason(self, emp_score: EmployabilityScore, job: Job) -> str:
        """Generate human-readable match reason"""
        
        score = emp_score.overall_score
        gap = emp_score.gap_analysis or {}
        matched = len(gap.get("matched_skills", []))
        
        if score >= 80:
            return f"Strong match! You have {matched} of the required skills"
        elif score >= 60:
            return f"Good match! You have {matched} key skills, need to learn a few more"
        elif score >= 40:
            return f"Moderate match. Time to learn new skills to be competitive"
        else:
            return f"Growth opportunity! Consider this a goal to work towards"
