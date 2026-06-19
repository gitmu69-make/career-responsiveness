"""
University, Program, Course models
"""

from sqlalchemy import Column, String, Text, Integer, ForeignKey, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class University(Base, UUIDMixin, TimestampMixin):
    """University/Institution"""
    __tablename__ = "universities"

    name = Column(String(255), nullable=False, unique=True, index=True)
    location = Column(String(255), nullable=True)
    country = Column(String(100), default="Ghana", nullable=False)
    website = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    logo_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    programs = relationship("Program", back_populates="university", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="university")

    def __repr__(self):
        return f"<University {self.name}>"


class Program(Base, UUIDMixin, TimestampMixin):
    """Degree program (e.g., BSc Computer Science)"""
    __tablename__ = "programs"

    university_id = Column(UUID(as_uuid=True), ForeignKey("universities.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)  # e.g., "BSc Computer Science"
    degree_type = Column(String(50), nullable=True)  # 'BSc', 'MSc', 'Diploma'
    field_of_study = Column(String(100), nullable=True)
    duration_years = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    total_credits = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    university = relationship("University", back_populates="programs")
    courses = relationship("Course", back_populates="program", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="program")

    def __repr__(self):
        return f"<Program {self.name}>"


class Course(Base, UUIDMixin, TimestampMixin):
    """University course"""
    __tablename__ = "courses"

    program_id = Column(UUID(as_uuid=True), ForeignKey("programs.id"), nullable=False, index=True)
    code = Column(String(20), nullable=False)  # e.g., "CS 151"
    title = Column(String(255), nullable=False, index=True)
    level = Column(Integer, nullable=False)  # 100, 200, 300, 400
    semester = Column(Integer, nullable=True)  # 1 or 2
    credits = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    prerequisites = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Course IDs that must be completed first
    skills_taught = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Skill IDs taught in this course
    lab_hours = Column(Integer, nullable=True)
    lecture_hours = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    learning_outcomes = Column(JSONB, nullable=True)  # JSON list of learning outcomes

    # Relationships
    program = relationship("Program", back_populates="courses")

    def __repr__(self):
        return f"<Course {self.code}: {self.title}>"


class LearningPath(Base, UUIDMixin, TimestampMixin):
    """Personalized learning roadmap for student"""
    __tablename__ = "learning_paths"

    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False, index=True)
    target_job_id = Column(UUID(as_uuid=True), ForeignKey("jobs.id"), nullable=True)
    goal = Column(String(255), nullable=False)  # e.g., "Become a Full-Stack Developer"
    description = Column(Text, nullable=True)
    estimated_weeks = Column(Integer, nullable=True)
    difficulty_level = Column(String(50), nullable=True)  # 'beginner', 'intermediate', 'advanced'
    status = Column(String(50), default='active', nullable=False)  # 'active', 'completed', 'paused'
    progress_percentage = Column(Integer, default=0)
    
    # Structured learning plan as JSON
    projects = Column(JSONB, nullable=True)  # List of projects to build
    certifications = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Cert IDs to pursue
    courses = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Course IDs to take
    skills_to_acquire = Column(ARRAY(UUID(as_uuid=True)), nullable=True)  # Skill IDs to learn
    recommended_resources = Column(JSONB, nullable=True)  # URLs, books, courses
    milestones = Column(JSONB, nullable=True)  # Key milestones with dates

    # Relationships
    student = relationship("Student", back_populates="learning_paths")

    def __repr__(self):
        return f"<LearningPath {self.student_id}: {self.goal}>"
