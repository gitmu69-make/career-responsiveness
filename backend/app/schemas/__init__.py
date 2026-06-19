"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.models import UserType, JobType, SkillCategory


# ==================== User Schemas ====================

class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserRegister(UserBase):
    """User registration request"""
    password: str = Field(..., min_length=8)
    user_type: UserType


class UserLogin(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class UserResponse(UserBase):
    """User response schema"""
    id: UUID
    user_type: UserType
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Authentication token response"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int


class TokenRefresh(BaseModel):
    """Token refresh request"""
    refresh_token: str


# ==================== Student Schemas ====================

class StudentBase(BaseModel):
    """Base student schema"""
    university_id: Optional[UUID] = None
    program_id: Optional[UUID] = None
    current_level: Optional[str] = None
    gpa: Optional[str] = None
    expected_graduation: Optional[str] = None
    career_goals: Optional[str] = None


class StudentCreate(StudentBase):
    """Create student request"""
    pass


class StudentUpdate(BaseModel):
    """Update student request"""
    current_level: Optional[str] = None
    gpa: Optional[str] = None
    expected_graduation: Optional[str] = None
    career_goals: Optional[str] = None
    linkedin_profile: Optional[str] = None
    github_profile: Optional[str] = None


class StudentResponse(StudentBase):
    """Student response schema"""
    id: UUID
    user_id: UUID
    skills_json: Optional[dict] = None
    resume_url: Optional[str] = None
    linkedin_profile: Optional[str] = None
    github_profile: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Skill Schemas ====================

class SkillBase(BaseModel):
    """Base skill schema"""
    name: str
    category: SkillCategory
    description: Optional[str] = None


class SkillCreate(SkillBase):
    """Create skill request"""
    demand_percentage: Optional[float] = None
    growth_rate: Optional[float] = None
    avg_salary_ghs: Optional[float] = None


class SkillUpdate(BaseModel):
    """Update skill request"""
    demand_percentage: Optional[float] = None
    growth_rate: Optional[float] = None
    avg_salary_ghs: Optional[float] = None
    description: Optional[str] = None


class SkillResponse(SkillBase):
    """Skill response schema"""
    id: UUID
    demand_percentage: Optional[float] = None
    growth_rate: Optional[float] = None
    avg_salary_ghs: Optional[float] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Job Schemas ====================

class JobBase(BaseModel):
    """Base job schema"""
    title: str
    description: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    location: Optional[str] = None
    job_type: JobType = JobType.FULL_TIME
    industry: Optional[str] = None


class JobCreate(JobBase):
    """Create job request"""
    company_id: UUID
    required_skill_ids: Optional[List[UUID]] = []
    preferred_skill_ids: Optional[List[UUID]] = []


class JobUpdate(BaseModel):
    """Update job request"""
    title: Optional[str] = None
    description: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    location: Optional[str] = None
    job_type: Optional[JobType] = None
    industry: Optional[str] = None
    is_active: Optional[bool] = None


class JobResponse(JobBase):
    """Job response schema"""
    id: UUID
    company_id: UUID
    salary_currency: str = "GHS"
    source: Optional[str] = None
    source_url: Optional[str] = None
    is_active: bool
    view_count: int
    application_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class JobDetailResponse(JobResponse):
    """Detailed job response with skills"""
    required_skills: Optional[List[SkillResponse]] = []
    preferred_skills: Optional[List[SkillResponse]] = []

    class Config:
        from_attributes = True


# ==================== Certification Schemas ====================

class CertificationBase(BaseModel):
    """Base certification schema"""
    name: str
    provider: str
    description: Optional[str] = None


class CertificationCreate(CertificationBase):
    """Create certification request"""
    cost_usd: Optional[float] = None
    cost_ghs: Optional[float] = None
    duration_hours: Optional[int] = None
    difficulty: Optional[str] = None
    url: Optional[str] = None


class CertificationResponse(CertificationBase):
    """Certification response schema"""
    id: UUID
    cost_usd: Optional[float] = None
    cost_ghs: Optional[float] = None
    duration_hours: Optional[int] = None
    difficulty: Optional[str] = None
    job_relevance_score: Optional[float] = None
    url: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== University Schemas ====================

class UniversityBase(BaseModel):
    """Base university schema"""
    name: str
    location: Optional[str] = None
    country: str = "Ghana"


class UniversityCreate(UniversityBase):
    """Create university request"""
    website: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None


class UniversityResponse(UniversityBase):
    """University response schema"""
    id: UUID
    website: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Course Schemas ====================

class CourseBase(BaseModel):
    """Base course schema"""
    code: str
    title: str
    level: int
    credits: Optional[int] = None


class CourseCreate(CourseBase):
    """Create course request"""
    program_id: UUID
    semester: Optional[int] = None
    description: Optional[str] = None
    lab_hours: Optional[int] = None
    lecture_hours: Optional[int] = None


class CourseResponse(CourseBase):
    """Course response schema"""
    id: UUID
    program_id: UUID
    semester: Optional[int] = None
    description: Optional[str] = None
    lab_hours: Optional[int] = None
    lecture_hours: Optional[int] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Employability Score Schemas ====================

class EmployabilityScoreBase(BaseModel):
    """Base employability score schema"""
    student_id: UUID
    job_id: UUID


class EmployabilityScoreResponse(EmployabilityScoreBase):
    """Employability score response"""
    id: UUID
    overall_score: int
    matched_skills_count: int
    missing_skills_count: int
    gap_analysis: Optional[dict] = None
    recommendations: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Learning Path Schemas ====================

class LearningPathBase(BaseModel):
    """Base learning path schema"""
    student_id: UUID
    goal: str
    description: Optional[str] = None


class LearningPathCreate(LearningPathBase):
    """Create learning path request"""
    target_job_id: Optional[UUID] = None
    estimated_weeks: Optional[int] = None
    difficulty_level: Optional[str] = None


class LearningPathUpdate(BaseModel):
    """Update learning path request"""
    status: Optional[str] = None
    progress_percentage: Optional[int] = None
    goal: Optional[str] = None


class LearningPathResponse(LearningPathBase):
    """Learning path response"""
    id: UUID
    target_job_id: Optional[UUID] = None
    status: str
    progress_percentage: int
    estimated_weeks: Optional[int] = None
    difficulty_level: Optional[str] = None
    projects: Optional[dict] = None
    certifications: Optional[List[UUID]] = []
    courses: Optional[List[UUID]] = []
    skills_to_acquire: Optional[List[UUID]] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Pagination Schemas ====================

class PaginationParams(BaseModel):
    """Common pagination parameters"""
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.per_page

    @property
    def limit(self) -> int:
        return self.per_page


class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    total: int
    page: int
    per_page: int
    pages: int
    data: List


# ==================== Error Schemas ====================

class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
    status_code: int
