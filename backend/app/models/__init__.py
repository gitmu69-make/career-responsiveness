"""
Models package - import all models here for easy access
"""

from app.models.base import UUIDMixin, TimestampMixin
from app.models.user import User, Student, Employer, UserType
from app.models.job import Job, Skill, Certification, EmployabilityScore, JobType, SkillCategory
from app.models.education import University, Program, Course, LearningPath

__all__ = [
    # Base mixins
    "UUIDMixin",
    "TimestampMixin",
    # User models
    "User",
    "Student",
    "Employer",
    "UserType",
    # Job models
    "Job",
    "Skill",
    "Certification",
    "EmployabilityScore",
    "JobType",
    "SkillCategory",
    # Education models
    "University",
    "Program",
    "Course",
    "LearningPath",
]
