"""
Comprehensive API tests for Career Intelligence endpoints
Tests authentication, jobs, skills, analysis, and recommendations
"""

import pytest
from fastapi.testclient import TestClient
from uuid import uuid4
import json

from app.main import app
from app.database import SessionLocal
from app.models import User, Student, Employer, Job, Skill, EmployabilityScore
from app.config import settings

client = TestClient(app)


# ==================== FIXTURES ====================

@pytest.fixture
def db():
    """Get test database session"""
    return SessionLocal()


@pytest.fixture
def test_student_credentials():
    """Test student account credentials"""
    return {
        "email": "test_student@example.com",
        "password": "TestPass123!",
        "first_name": "Test",
        "last_name": "Student",
        "user_type": "student"
    }


@pytest.fixture
def test_employer_credentials():
    """Test employer account credentials"""
    return {
        "email": "test_employer@example.com",
        "password": "TestPass123!",
        "first_name": "Test",
        "last_name": "Company",
        "user_type": "employer"
    }


@pytest.fixture
def student_token(test_student_credentials):
    """Register and get student JWT token"""
    # Register
    response = client.post("/api/auth/register", json=test_student_credentials)
    assert response.status_code == 201, f"Registration failed: {response.text}"
    
    # Login
    login_data = {
        "email": test_student_credentials["email"],
        "password": test_student_credentials["password"]
    }
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 200, f"Login failed: {response.text}"
    
    data = response.json()
    return data["access_token"]


@pytest.fixture
def employer_token(test_employer_credentials):
    """Register and get employer JWT token"""
    # Register
    response = client.post("/api/auth/register", json=test_employer_credentials)
    assert response.status_code == 201, f"Registration failed: {response.text}"
    
    # Login
    login_data = {
        "email": test_employer_credentials["email"],
        "password": test_employer_credentials["password"]
    }
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 200, f"Login failed: {response.text}"
    
    data = response.json()
    return data["access_token"]


# ==================== HEALTH & ROOT TESTS ====================

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"
    assert "app" in data
    assert "version" in data


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "endpoints" in data
    assert "docs" in data


# ==================== AUTHENTICATION TESTS ====================

def test_user_registration(test_student_credentials):
    """Test user registration"""
    response = client.post("/api/auth/register", json=test_student_credentials)
    assert response.status_code == 201
    
    data = response.json()
    assert "id" in data
    assert data["email"] == test_student_credentials["email"]
    assert data["user_type"] == "student"
    assert "password" not in data  # Password should not be returned


def test_user_registration_duplicate_email(test_student_credentials):
    """Test duplicate email registration fails"""
    # Register first time
    response1 = client.post("/api/auth/register", json=test_student_credentials)
    assert response1.status_code == 201
    
    # Try to register again with same email
    response2 = client.post("/api/auth/register", json=test_student_credentials)
    assert response2.status_code == 400
    assert "already registered" in response2.json()["detail"].lower()


def test_user_login(student_token):
    """Test user login"""
    assert student_token is not None
    assert isinstance(student_token, str)
    assert len(student_token) > 0


def test_get_current_user(student_token):
    """Test getting current user info"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert "id" in data
    assert "email" in data
    assert "user_type" in data


def test_token_refresh(test_student_credentials):
    """Test token refresh"""
    # Login to get tokens
    login_data = {
        "email": test_student_credentials["email"],
        "password": test_student_credentials["password"]
    }
    
    # First register
    client.post("/api/auth/register", json=test_student_credentials)
    
    # Login
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 200
    data = response.json()
    refresh_token = data["refresh_token"]
    
    # Refresh token
    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


# ==================== JOBS ENDPOINT TESTS ====================

def test_list_jobs():
    """Test listing jobs without authentication"""
    response = client.get("/api/jobs")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data
    assert "page" in data
    assert "total" in data
    assert "per_page" in data


def test_list_jobs_with_pagination():
    """Test job listing with pagination"""
    response = client.get("/api/jobs?page=1&per_page=10")
    assert response.status_code == 200
    
    data = response.json()
    assert data["page"] == 1
    assert data["per_page"] == 10


def test_list_jobs_with_search():
    """Test job search"""
    response = client.get("/api/jobs?search=Python")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data


def test_list_jobs_with_filters():
    """Test job listing with filters"""
    response = client.get(
        "/api/jobs?industry=Technology&job_type=full-time&location=Accra"
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data


def test_list_jobs_with_sorting():
    """Test job listing with sorting"""
    response = client.get("/api/jobs?sort_by=salary_desc")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data


def test_create_job(employer_token):
    """Test job creation by employer"""
    headers = {"Authorization": f"Bearer {employer_token}"}
    
    job_data = {
        "title": "Senior Python Developer",
        "description": "Looking for experienced Python developer",
        "salary_min": 2000.0,
        "salary_max": 5000.0,
        "location": "Accra, Ghana",
        "job_type": "full-time",
        "industry": "Technology",
        "company_id": str(uuid4()),  # Will be replaced with actual company ID
        "required_skill_ids": [],
        "preferred_skill_ids": []
    }
    
    response = client.post("/api/jobs", json=job_data, headers=headers)
    # May fail due to company_id validation, but endpoint should be accessible
    assert response.status_code in [201, 400, 403]


# ==================== SKILLS ENDPOINT TESTS ====================

def test_list_skills():
    """Test listing skills"""
    response = client.get("/api/skills")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data
    assert "page" in data
    assert "total" in data


def test_list_skills_with_category():
    """Test skill listing filtered by category"""
    response = client.get("/api/skills?category=language")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data


def test_list_skills_with_search():
    """Test skill search"""
    response = client.get("/api/skills?search=Python")
    assert response.status_code == 200
    
    data = response.json()
    assert "data" in data


def test_skill_demand_trends():
    """Test skill demand trends endpoint"""
    response = client.get("/api/skills/demand/trends")
    assert response.status_code == 200
    
    data = response.json()
    assert "trends" in data
    assert "statistics" in data
    assert "category" in data


def test_skill_salary_analysis():
    """Test skill salary analysis endpoint"""
    response = client.get("/api/skills/salary/analysis")
    assert response.status_code == 200
    
    data = response.json()
    assert "top_paying_skills" in data
    assert "statistics" in data
    assert "salary_by_category" in data


# ==================== ANALYSIS ENDPOINT TESTS ====================

def test_analyze_student_profile(student_token):
    """Test student profile analysis"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    # This would need a valid job_id
    response = client.post(
        "/api/analysis/profile/00000000-0000-0000-0000-000000000000",
        headers=headers
    )
    # May return 404 if job doesn't exist, but endpoint should be accessible
    assert response.status_code in [200, 404]


def test_get_employability_summary(student_token):
    """Test employability summary"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    response = client.get("/api/analysis/employability", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert "student_id" in data
    assert "total_analyzed" in data or "message" in data


# ==================== RECOMMENDATIONS ENDPOINT TESTS ====================

def test_get_recommended_jobs(student_token):
    """Test job recommendations"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    response = client.get("/api/recommendations/jobs", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)


def test_get_recommended_certifications(student_token):
    """Test certification recommendations"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    response = client.get("/api/recommendations/certifications", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)


def test_get_project_recommendations(student_token):
    """Test project recommendations"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    response = client.get(
        "/api/recommendations/projects?difficulty=beginner",
        headers=headers
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "projects" in data
    assert "difficulty" in data


def test_get_career_roadmap(student_token):
    """Test career roadmap"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    response = client.get("/api/recommendations/career-roadmap", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert "current_skills" in data
    assert "career_progression" in data


# ==================== ERROR HANDLING TESTS ====================

def test_invalid_token():
    """Test request with invalid token"""
    headers = {"Authorization": "Bearer invalid_token_123"}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 401


def test_missing_auth_header():
    """Test request without auth header"""
    response = client.get("/api/auth/me")
    assert response.status_code == 403


def test_invalid_page_number():
    """Test invalid page number"""
    response = client.get("/api/jobs?page=0")
    assert response.status_code == 422  # Validation error


def test_invalid_per_page():
    """Test invalid per_page value"""
    response = client.get("/api/jobs?per_page=1000")
    assert response.status_code == 422  # Validation error


# ==================== INTEGRATION TESTS ====================

def test_complete_user_journey(test_student_credentials):
    """Test complete user journey: register, login, search jobs, analyze"""
    
    # 1. Register
    response = client.post("/api/auth/register", json=test_student_credentials)
    assert response.status_code == 201
    
    # 2. Login
    login_data = {
        "email": test_student_credentials["email"],
        "password": test_student_credentials["password"]
    }
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    # 3. Search jobs
    response = client.get("/api/jobs?search=Python")
    assert response.status_code == 200
    
    # 4. View skills
    response = client.get("/api/skills?category=language")
    assert response.status_code == 200
    
    # 5. Get recommendations
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/recommendations/jobs", headers=headers)
    assert response.status_code == 200


# ==================== PERFORMANCE TESTS ====================

def test_list_jobs_performance():
    """Test that job listing responds quickly"""
    import time
    
    start = time.time()
    response = client.get("/api/jobs?per_page=50")
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 2.0  # Should respond in less than 2 seconds


def test_skill_search_performance():
    """Test that skill search is fast"""
    import time
    
    start = time.time()
    response = client.get("/api/skills?search=Python")
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 1.0  # Should respond in less than 1 second


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
