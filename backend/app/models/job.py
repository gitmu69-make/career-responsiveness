"""
Job, Skill, and related models
"""

from sqlalchemy import Column, String, Text, Numeric, DateTime, Boolean, Table, ForeignKey, Enum as SQLEnum, Integer, Float
from sqlalchemy.dialects.postgresql import JSONB, UUID, ARRAY
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin
import enum


class JobType(str, enum.Enum):
    """Employment types"""
    FULL_TIME = "full-time"
    PART_TIME = "part-time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"


class SkillCategory(str, enum.Enum):
    """Skill categories"""
    LANGUAGE = "language"
    FRAMEWORK = "framework"
    TOOL = "tool"
    BACKEND_CLOUD = "backend-cloud"
    DATA_AI = "data-ai"
    SOFT_SKILL = "soft-skill"
    CERTIFICATION = "certification"


# Association table for Job <-> Skill many-to-many
job_required_skills = Table(
    'job_required_skills',
    Base.metadata,
    Column('job_id', UUID(as_uuid=True), ForeignKey('jobs.id'), primary_key=True),
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True)
)

job_preferred_skills = Table(
    'job_preferred_skills',
    Base.metadata,
    Column('job_id', UUID(as_uuid=True), ForeignKey('jobs.id'), primary_key=True),
    Column('skill_id', UUID(as_uuid=True), ForeignKey('skills.id'), primary_key=True)
)


class Job(Base, UUIDMixin, TimestampMixin):
    """Job posting model"""
    __tablename__ = "jobs"

    title = Column(String(255), nullable=False, index=True)
    company_id = Column(UUID(as_uuid=True), ForeignKey("employers.id"), nullable=False, index=True)
    description = Column(Text, nullable=True)
    salary_min = Column(Numeric(10, 2), nullable=True)
    salary_max = Column(Numeric(10, 2), nullable=True)
    salary_currency = Column(String(10), default="GHS", nullable=False)
    location = Column(String(255), nullable=True, index=True)
    job_type = Column(SQLEnum(JobType), nullable=False, default=JobType.FULL_TIME)
    industry = Column(String(100), nullable=True, index=True)
    posted_date = Column(DateTime, nullable=True)
    source = Column(String(100), nullable=True)  # 'linkedin', 'hubtel', 'jumia', etc.
    source_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    view_count = Column(Integer, default=0)
    application_count = Column(Integer, default=0)

    # Relationships
    employer = relationship("Employer", back_populates="jobs")
    required_skills = relationship(
        "Skill",
        secondary=job_required_skills,
        backref="jobs_requiring",
        foreign_keys=[job_required_skills.c.skill_id]
    )
    preferred_skills = relationship(
        "Skill",
        secondary=job_preferred_skills,
        backref="jobs_preferring",
        foreign_keys=[job_preferred_skills.c.skill_id]
    )
    employability_scores = relationship("EmployabilityScore", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Job {self.title} @ {self.company_id}>"


class Skill(Base, UUIDMixin, TimestampMixin):
    """Skill taxonomy"""
    __tablename__ = "skills"

    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(SQLEnum(SkillCategory), nullable=False, index=True)
    description = Column(Text, nullable=True)
    demand_percentage = Column(Float, nullable=True)  # % of jobs requiring this skill
    growth_rate = Column(Float, nullable=True)  # Year-over-year growth %
    avg_salary_ghs = Column(Numeric(10, 2), nullable=True)
    proficiency_levels = Column(JSONB, nullable=True, default=["beginner", "intermediate", "advanced"])
    learning_resources = Column(JSONB, nullable=True, default={})  # URLs to courses, tutorials
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Skill {self.name}>"


class Certification(Base, UUIDMixin, TimestampMixin):
    """Professional certifications"""
    __tablename__ = "certifications"

    name = Column(String(255), nullable=False)
    provider = Column(String(100), nullable=False, index=True)  # 'AWS', 'Google', 'Microsoft'
    description = Column(Text, nullable=True)
    cost_usd = Column(Numeric(10, 2), nullable=True)
    cost_ghs = Column(Numeric(10, 2), nullable=True)
    duration_hours = Column(Integer, nullable=True)
    difficulty = Column(String(50), nullable=True)  # 'beginner', 'intermediate', 'advanced'
    skills_covered = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Array of skill IDs
    job_relevance_score = Column(Float, nullable=True)  # 0-100 score
    url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Certification {self.name}>"


class EmployabilityScore(Base, UUIDMixin, TimestampMixin):
    """Student employability scores against jobs"""
    __tablename__ = "employability_scores"

    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False, index=True)
    job_id = Column(UUID(as_uuid=True), ForeignKey("jobs.id"), nullable=False, index=True)
    overall_score = Column(Integer, nullable=False)  # 0-100
    matched_skills_count = Column(Integer, nullable=False, default=0)
    missing_skills_count = Column(Integer, nullable=False, default=0)
    gap_analysis = Column(JSONB, nullable=True)  # Detailed breakdown
    recommendations = Column(JSONB, nullable=True)  # Actionable steps

    # Relationships
    student = relationship("Student", back_populates="employability_scores")
    job = relationship("Job", back_populates="employability_scores")

    def __repr__(self):
        return f"<EmployabilityScore {self.student_id} vs {self.job_id}: {self.overall_score}%>"
