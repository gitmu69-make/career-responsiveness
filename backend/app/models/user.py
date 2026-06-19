"""
User models - Student, Employer, Admin
"""

from sqlalchemy import Column, String, Boolean, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin
import enum


class UserType(str, enum.Enum):
    """User role types"""
    STUDENT = "student"
    EMPLOYER = "employer"
    EDUCATOR = "educator"
    ADMIN = "admin"


class User(Base, UUIDMixin, TimestampMixin):
    """Base User model"""
    __tablename__ = "users"

    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    user_type = Column(SQLEnum(UserType), nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # Relationships
    student_profile = relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")
    employer_profile = relationship("Employer", back_populates="user", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.email} ({self.user_type})>"


class Student(Base, UUIDMixin, TimestampMixin):
    """Student profile extended from User"""
    __tablename__ = "students"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    university_id = Column(UUID(as_uuid=True), ForeignKey("universities.id"), nullable=True)
    program_id = Column(UUID(as_uuid=True), ForeignKey("programs.id"), nullable=True)
    current_level = Column(String(20), nullable=True)  # e.g., "Level 100", "Level 200"
    gpa = Column(String(10), nullable=True)  # e.g., "3.8"
    expected_graduation = Column(String(50), nullable=True)
    career_goals = Column(Text, nullable=True)
    skills_json = Column(JSONB, nullable=True, default={})
    resume_url = Column(String(500), nullable=True)
    linkedin_profile = Column(String(500), nullable=True)
    github_profile = Column(String(500), nullable=True)

    # Relationships
    user = relationship("User", back_populates="student_profile")
    university = relationship("University", back_populates="students")
    program = relationship("Program", back_populates="students")
    employability_scores = relationship("EmployabilityScore", back_populates="student", cascade="all, delete-orphan")
    learning_paths = relationship("LearningPath", back_populates="student", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Student {self.user_id}>"


class Employer(Base, UUIDMixin, TimestampMixin):
    """Employer/Company profile"""
    __tablename__ = "employers"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    company_name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    location = Column(String(255), nullable=True)
    website = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    logo_url = Column(String(500), nullable=True)

    # Relationships
    user = relationship("User", back_populates="employer_profile")
    jobs = relationship("Job", back_populates="employer")

    def __repr__(self):
        return f"<Employer {self.company_name}>"
