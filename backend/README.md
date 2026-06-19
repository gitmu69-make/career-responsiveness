# ADVMLabs Career Intelligence - Backend API

## Phase 1: Foundation Setup

This is the **Phase 1 implementation** of the ADVMLabs Career Intelligence API backend, featuring:

- ✅ FastAPI framework with modern async support
- ✅ PostgreSQL database with SQLAlchemy ORM
- ✅ Redis caching layer
- ✅ JWT-based authentication (register, login, refresh, logout)
- ✅ Comprehensive data models (User, Student, Employer, Job, Skill, etc.)
- ✅ Pydantic schemas for request/response validation
- ✅ Docker & Docker Compose setup for local development
- ✅ Database seeding with demo data
- ✅ Structured project layout for scalability

---

## 🚀 Quick Start Guide

### Prerequisites

- Docker & Docker Compose (recommended)
- OR: Python 3.10+, PostgreSQL 14+, Redis 7+

### Option 1: Using Docker (Recommended)

```bash
# Navigate to project root
cd career-intelligence-main

# Copy environment file
cp backend/.env.example backend/.env

# Start services (PostgreSQL, Redis, FastAPI)
docker-compose up -d

# Check logs
docker-compose logs -f backend

# API will be available at: http://localhost:8000
# Docs will be at: http://localhost:8000/api/docs
```

### Option 2: Manual Setup (Local Development)

#### 1. Create virtual environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 2. Install dependencies
```bash
pip install -r requirements.txt
```

#### 3. Setup PostgreSQL
```bash
# Create database and user
createdb career_intelligence
createuser advml_user
psql -U advml_user -d career_intelligence
# Inside psql: ALTER USER advml_user WITH PASSWORD 'advml_password';
```

#### 4. Setup Redis
```bash
# Install and start Redis
redis-server  # Or use Docker: docker run -d -p 6379:6379 redis:7-alpine
```

#### 5. Configure environment
```bash
cp .env.example .env
# Edit .env with your settings
```

#### 6. Initialize database and run
```bash
# Seed database with demo data
python seed_data.py

# Start FastAPI server
uvicorn app.main:app --reload
```

---

## 📚 API Documentation

### Health Check
```bash
curl http://localhost:8000/health
```

### Authentication Endpoints

#### Register
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "student"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Use Token
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/auth/me
```

#### Refresh Token
```bash
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "YOUR_REFRESH_TOKEN"}'
```

---

## 🗂️ Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── auth.py              # Authentication endpoints
│   │   ├── jobs.py              # Job endpoints (coming soon)
│   │   ├── skills.py            # Skill endpoints (coming soon)
│   │   ├── analysis.py          # Analysis endpoints (coming soon)
│   │   └── __init__.py
│   │
│   ├── models/
│   │   ├── base.py              # Base model mixins
│   │   ├── user.py              # User, Student, Employer models
│   │   ├── job.py               # Job, Skill, Certification models
│   │   ├── education.py         # University, Program, Course models
│   │   └── __init__.py
│   │
│   ├── schemas/
│   │   └── __init__.py          # Pydantic validation schemas
│   │
│   ├── services/
│   │   ├── skill_extractor.py   # Skill extraction service (coming soon)
│   │   └── __init__.py
│   │
│   ├── scrapers/
│   │   ├── base_scraper.py      # Base scraper class (coming soon)
│   │   └── __init__.py
│   │
│   ├── workers/
│   │   └── __init__.py          # Celery tasks (coming soon)
│   │
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Configuration & settings
│   ├── database.py              # Database setup & session
│   ├── security.py              # JWT & password utilities
│   └── __init__.py
│
├── migrations/                  # Alembic database migrations
│   └── versions/                # Migration scripts
│
├── tests/
│   ├── test_auth.py            # Auth endpoint tests
│   └── conftest.py             # Pytest configuration
│
├── Dockerfile                   # Docker image for backend
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── seed_data.py                 # Database seeding script
└── README.md                    # This file
```

---

## 🔐 Authentication Flow

### JWT Token Structure

**Access Token** (short-lived, 30 minutes):
```
Header: {"alg": "HS256", "typ": "JWT"}
Payload: {"sub": "user_id", "exp": 1234567890, "type": "access"}
```

**Refresh Token** (long-lived, 7 days):
```
Header: {"alg": "HS256", "typ": "JWT"}
Payload: {"sub": "user_id", "exp": 1234567890, "type": "refresh"}
```

### User Types
- `student` - University students seeking career guidance
- `employer` - Company HR/recruiters posting jobs
- `educator` - University staff tracking workforce trends
- `admin` - Platform administrators

---

## 🗄️ Database Schema

### Core Tables

**users**
- id (UUID, PK)
- email (unique, indexed)
- password_hash
- user_type (student, employer, educator, admin)
- is_active, is_verified
- created_at, updated_at

**students**
- id (UUID, PK)
- user_id (FK to users)
- university_id (FK to universities)
- program_id (FK to programs)
- career_goals, skills_json, resume_url
- linkedin_profile, github_profile

**employers**
- id (UUID, PK)
- user_id (FK to users)
- company_name, industry, location
- website, logo_url

**jobs**
- id (UUID, PK)
- title, company_id (FK to employers)
- description, salary_min, salary_max
- location, job_type, industry
- source, source_url, is_active
- posted_date, view_count, application_count

**skills**
- id (UUID, PK)
- name (unique, indexed)
- category (language, framework, tool, etc.)
- demand_percentage, growth_rate
- avg_salary_ghs

**universities, programs, courses**
- University → Program → Course hierarchy
- Tracks curriculum, prerequisites, skills taught

**certifications**
- name, provider (AWS, Google, etc.)
- cost_usd, cost_ghs, duration_hours
- skills_covered, job_relevance_score

**employability_scores**
- student_id (FK), job_id (FK)
- overall_score, matched_skills_count
- missing_skills_count, gap_analysis

**learning_paths**
- student_id (FK), target_job_id (FK)
- goal, status, progress_percentage
- projects, certifications, courses, skills_to_acquire

---

## 📊 Data Types & Relationships

### Job ↔ Skill (Many-to-Many)
```
job_required_skills (association table)
job_preferred_skills (association table)
```

### Student ↔ Job (Employability Scoring)
```
One student can have scores against many jobs
One job can be scored by many students
Tracked in: employability_scores table
```

### Student ↔ Learning Paths (1 to Many)
```
One student can have multiple learning paths
Each path targets a specific job or goal
```

---

## 🛠️ Common Tasks

### Seed Database with Demo Data
```bash
python seed_data.py
```

This populates:
- 3 Universities (KNUST, UG, Ashesi)
- 2 Programs (CS, IT)
- 18 Skills (React, Python, AWS, etc.)
- 4 Certifications
- 1 Test Student (kofi@example.com)
- 4 Employer Companies
- 4 Sample Jobs

### Generate New Secret Key
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy output to `SECRET_KEY` in `.env`

### Run Tests
```bash
pytest tests/ -v --cov=app
```

### Format Code
```bash
black app/
isort app/
```

### Check Code Quality
```bash
flake8 app/
```

---

## 📝 Next Steps (Phase 2)

The following components will be implemented in Phase 2:

1. **Job Endpoints** (`app/api/jobs.py`)
   - GET /api/jobs - List jobs with filtering
   - GET /api/jobs/{id} - Job details
   - POST /api/jobs - Create job (employers only)
   - PUT /api/jobs/{id} - Update job
   - DELETE /api/jobs/{id} - Delete job

2. **Skill Endpoints** (`app/api/skills.py`)
   - GET /api/skills - List all skills
   - GET /api/skills/demand-trends - Skill trends
   - GET /api/skills/salary-analysis - Salary by skill

3. **Student Endpoints** (`app/api/students.py`)
   - GET /api/students/me - Current student profile
   - PUT /api/students/me - Update profile
   - POST /api/students/upload-resume - CV upload

4. **Analysis Endpoints** (`app/api/analysis.py`)
   - POST /api/analysis/profile - Analyze student vs job
   - GET /api/analysis/employability - Employability score
   - GET /api/analysis/skill-gaps - Detailed gaps

5. **AI Services**
   - Skill extraction from job descriptions
   - Employability scoring algorithm
   - Learning path recommendation engine

6. **Web Scrapers**
   - LinkedIn jobs scraper
   - Generic job board scraper
   - University curriculum scraper

7. **Celery Workers**
   - Background job scraping
   - Skill extraction pipeline
   - Notification tasks

---

## 🐛 Troubleshooting

### Connection to database failed
```
Check PostgreSQL is running:
docker-compose ps
# OR
psql -U advml_user -d career_intelligence
```

### Redis connection error
```
Check Redis is running:
redis-cli ping
# Should return: PONG
```

### JWT token invalid
```
1. Check SECRET_KEY is set in .env
2. Ensure token hasn't expired (30 min for access token)
3. Use refresh token to get new access token
```

### Port already in use
```
# If port 8000 is in use:
lsof -i :8000  # Find process
kill -9 PID    # Kill process

# OR use different port:
uvicorn app.main:app --port 8001
```

---

## 📖 Additional Resources

- FastAPI Docs: https://fastapi.tiangolo.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Pydantic: https://docs.pydantic.dev/
- PostgreSQL: https://www.postgresql.org/docs/
- Redis: https://redis.io/docs/

---

## 📞 Support & Contribution

For issues, suggestions, or contributions:
1. Check existing documentation
2. Review error logs: `docker-compose logs backend`
3. File issue with error details

---

**Backend Setup Complete! ✅**

Next: [Phase 2 - Data Pipeline](../RESTRUCTURING_PLAN.md#phase-2-data-intelligence)
