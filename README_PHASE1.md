# ADVMLabs Career Intelligence System

**A comprehensive AI-powered workforce alignment and career intelligence platform for West African students**

---

## 🎯 Mission

Help students understand:

- What skills employers actually need
- What to learn next (personalized roadmaps)
- Which projects to build
- Which certifications matter
- How employable they are (intelligence scoring)

---

## 📊 Project Status: Phase 1 Complete ✅

| Phase       | Component             | Status      | Timeline  |
| ----------- | --------------------- | ----------- | --------- |
| **1** | Backend Foundation    | ✅ COMPLETE | 1-2 weeks |
| **2** | Data Intelligence     | 📋 PLANNED  | 2-3 weeks |
| **3** | Frontend Enhancements | 📋 PLANNED  | 1-2 weeks |
| **4** | Data Collection       | 📋 PLANNED  | 1-2 weeks |

**Current**: Ready to test Phase 1 backend
**Next**: Phase 2 - Data Intelligence Pipeline

---

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
cd career-intelligence-main
docker-compose up -d
```

✅ Services start automatically:

- FastAPI backend (http://localhost:8000)
- PostgreSQL database
- Redis cache
- API docs (http://localhost:8000/api/docs)

### Option 2: Manual Setup

See `backend/README.md` for detailed instructions

---

## 📖 Documentation

### 🔧 Setup & Installation

- **Backend Setup**: See `/backend/README.md`
- **Quick Start**: See `/PHASE_1_QUICKSTART.md`
- **Architecture**: See `/RESTRUCTURING_PLAN.md`

### 📚 Analysis & Planning

- **Gap Analysis**: See `.copilot/session-state/.../missingADVMLabs_Career_Intelligence_Analysis.md`
- **Restructuring**: See `.copilot/session-state/.../RESTRUCTURING_PLAN.md`
- **Phase 1 Status**: See `.copilot/session-state/.../PHASE_1_COMPLETE.md`

### 🗺️ Technology Stack

**Frontend** (Existing)

```
Next.js 15.4.9
React 19.2.1
TypeScript 5.9.3
Tailwind CSS 4.1.11
```

**Backend** (New - Phase 1)

```
FastAPI 0.104.1
SQLAlchemy 2.0.23
PostgreSQL 15
Redis 7
Python 3.10+
```

**AI/ML** (Phase 2)

```
ChromaDB 0.4.14
Sentence Transformers 2.2.2
Pandas 2.1.3
NumPy 1.24.3
```

**Web Scraping** (Phase 2)

```
BeautifulSoup 4.12.2
Requests 2.31.0
Selenium (planned)
```

**Background Jobs** (Phase 2)

```
Celery 5.3.4
Redis (as broker)
```

---

## 📁 Project Structure

```
career-intelligence-main/
│
├── backend/                          ← NEW: FastAPI Backend
│   ├── app/
│   │   ├── api/                      # Endpoints (auth, jobs, skills, etc.)
│   │   ├── models/                   # SQLAlchemy ORM models
│   │   ├── schemas/                  # Pydantic validation schemas
│   │   ├── services/                 # Business logic (Phase 2)
│   │   ├── scrapers/                 # Web scrapers (Phase 2)
│   │   ├── workers/                  # Celery tasks (Phase 2)
│   │   ├── main.py                   # FastAPI entry point
│   │   ├── config.py                 # Settings/environment
│   │   ├── database.py               # Database setup
│   │   ├── security.py               # JWT & auth utilities
│   │   └── __init__.py
│   ├── migrations/                   # Alembic migrations
│   ├── tests/                        # Unit tests
│   ├── Dockerfile                    # Container image
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Configuration template
│   ├── seed_data.py                  # Database seeding
│   └── README.md                     # Backend documentation
│
├── frontend/                         # EXISTING: Next.js React UI
│   ├── app/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── lib/
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.ts
│   └── README.md
│
├── data/                             # Seed data & fixtures
│   └── fixtures/
│
├── docs/                             # Documentation (planned)
│
├── docker-compose.yml                # Container orchestration
├── PHASE_1_QUICKSTART.md             # Quick start guide
└── README.md                         # This file
```

---

## ✨ Phase 1: What's Included

### ✅ Backend Foundation

- FastAPI framework with async support
- PostgreSQL database with 14+ tables
- Redis caching layer
- JWT authentication (register, login, refresh, logout)
- 30+ Pydantic validation schemas
- Comprehensive ORM models
- Docker containerization
- Environment configuration
- Database seeding with demo data
- Structured logging
- Error handling
- CORS & security middleware

### ✅ Database Models (14 Tables)

```
Users
├── Student (extends User)
├── Employer (extends User)
│
Jobs & Skills
├── Job (job postings)
├── Skill (skill taxonomy)
├── Certification (professional certificates)
├── EmployabilityScore (matching scores)
│
Education
├── University
├── Program
├── Course
└── LearningPath (personalized roadmaps)
```

### ✅ Authentication System

- Register: Create account with role
- Login: Email + password → JWT tokens
- Refresh: Extend session without re-login
- Logout: Invalidate token
- Access Control: Role-based permissions
- Security: Bcrypt hashing, JWT signing

### ✅ API Endpoints (Phase 1)

```
POST   /api/auth/register         # Create new account
POST   /api/auth/login            # Login & get tokens
POST   /api/auth/refresh          # Refresh access token
POST   /api/auth/logout           # Logout
GET    /api/auth/me               # Get current user

Additional endpoints coming in Phase 2:
POST   /api/jobs                  # List/search jobs
POST   /api/skills                # View skills data
POST   /api/analysis              # Analyze profile
POST   /api/recommendations       # Get learning paths
```

### ✅ Documentation

- Swagger UI: `/api/docs`
- ReDoc: `/api/redoc`
- OpenAPI schema: `/api/openapi.json`
- Backend README: `/backend/README.md`
- Quick start: `/PHASE_1_QUICKSTART.md`

---

## 🔄 Development Workflow

### Local Development

```bash
# 1. Start services
docker-compose up -d

# 2. Access API documentation
open http://localhost:8000/api/docs

# 3. Test endpoints using Swagger UI

# 4. Check database
docker-compose exec postgres psql -U advml_user -d career_intelligence

# 5. View logs
docker-compose logs -f backend
```

### Database Access

```bash
# Via Docker
docker-compose exec postgres psql -U advml_user -d career_intelligence

# Via direct connection (if installed locally)
psql -h localhost -U advml_user -d career_intelligence
```

### Running Tests

```bash
docker-compose exec backend pytest tests/ -v
```

---

## 📊 Database Schema Overview

### Core Tables

- **users** - All user accounts (students, employers, educators, admins)
- **students** - Student profiles with university/program
- **employers** - Company profiles
- **jobs** - Job postings with skills requirements
- **skills** - Skill taxonomy with demand data
- **certifications** - Professional certifications
- **universities** - Educational institutions
- **programs** - Degree programs
- **courses** - University courses with prerequisites
- **employability_scores** - Job-student matching scores
- **learning_paths** - Personalized learning roadmaps

### Association Tables

- **job_required_skills** - Jobs to required skills (M-N)
- **job_preferred_skills** - Jobs to preferred skills (M-N)

---

## 🔑 Demo Credentials

Test account created during seeding:

```
Email: kofi@example.com
Password: password123
User Type: Student
University: KNUST
Program: BSc Computer Science
Level: 300
```

---

## 🛠️ Common Tasks

### Seed Database

```bash
docker-compose exec backend python seed_data.py
```

### Restart Backend

```bash
docker-compose restart backend
```

### View Logs

```bash
docker-compose logs -f backend
```

### Clear Everything & Reset

```bash
docker-compose down -v
docker-compose up -d
docker-compose exec backend python seed_data.py
```

### Format Code

```bash
docker-compose exec backend black app/
docker-compose exec backend isort app/
```

---

## 📚 Next: Phase 2 - Data Intelligence

Planned for next phase:

### 1. Job Endpoints

- GET /api/jobs - List with filtering
- GET /api/jobs/{id} - Detail view
- POST /api/jobs - Create (employers)

### 2. Skill Endpoints

- GET /api/skills - All skills
- GET /api/skills/demand-trends - Trends
- GET /api/skills/salary-analysis - Salary data

### 3. Analysis Endpoints

- POST /api/analysis/profile - Score student vs job
- GET /api/analysis/employability - Get score breakdown
- GET /api/analysis/skill-gaps - Detailed gaps

### 4. AI Services

- Skill extraction from job descriptions
- Employability scoring algorithm
- Learning path recommendations

### 5. Web Scrapers

- LinkedIn jobs scraper
- Company career pages
- University curriculum scraper
- Skill demand aggregation

### 6. Celery Workers

- Scheduled job scraping
- Skill extraction pipeline
- Email notifications
- Trend calculations

---

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check logs
docker-compose logs backend

# Restart with rebuild
docker-compose down
docker-compose up -d --build backend
```

### Database connection error

```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Port already in use

```bash
# Stop all containers
docker-compose down

# Or use different port (edit docker-compose.yml)
```

### Can't connect to http://localhost:8000

```bash
# Wait for backend to start (may take 10-15 seconds)
sleep 30

# Check health
curl http://localhost:8000/health

# View logs
docker-compose logs backend
```

---

## 📞 Support

### Documentation

- Backend setup: `/backend/README.md`
- Quick start: `/PHASE_1_QUICKSTART.md`
- Architecture: `/RESTRUCTURING_PLAN.md`
- Analysis: `/missingADVMLabs_Career_Intelligence_Analysis.md`

### Debugging

1. Check logs: `docker-compose logs`
2. Review error messages
3. Check `.env` configuration
4. Verify database connection
5. Restart services: `docker-compose restart`

---

## 📝 Key Features

### What's Working (Phase 1)

✅ User registration & authentication
✅ JWT token management
✅ Student & employer accounts
✅ Database models & relationships
✅ API documentation & Swagger UI
✅ Docker containerization
✅ Environment configuration
✅ Database seeding
✅ Error handling & logging
✅ Security & CORS

### What's Coming (Phase 2+)

📋 Job scraping pipeline
📋 Skill extraction AI
📋 Employability scoring
📋 Learning path recommendations
📋 Admin dashboards
📋 Analytics & reporting
📋 Celery background tasks
📋 Email notifications

---

## 🎓 Learning Resources

This project demonstrates:

- FastAPI best practices
- SQLAlchemy ORM patterns
- JWT authentication
- Docker containerization
- Async/await patterns
- Database relationships
- API design principles
- Error handling
- Logging & monitoring
- Code organization

---

## 📄 License

ADVMLabs Career Intelligence System
Developed for West African Tech Students

---

## 🙏 Acknowledgments

**Built with:**

- FastAPI - Modern Python web framework
- SQLAlchemy - Python SQL toolkit
- PostgreSQL - Reliable database
- Redis - In-memory data store
- Docker - Container orchestration
- Next.js - Frontend framework

---

## 📋 Checklist Before Moving to Phase 2

- [ ] Backend starts without errors
- [ ] Database seeds successfully
- [ ] Swagger docs load at `/api/docs`
- [ ] Registration endpoint works
- [ ] Login generates valid JWT tokens
- [ ] Authenticated requests work
- [ ] Database tables created correctly
- [ ] Demo data populated
- [ ] All 14+ models working
- [ ] Error handling functional
- [ ] Logging configured
- [ ] CORS middleware active
- [ ] Health check responds
- [ ] Docker environment setup complete

---

## 🚀 Getting Started Now

### 1. Start Services

```bash
cd career-intelligence-main
docker-compose up -d
```

### 2. View API Docs

```
http://localhost:8000/api/docs
```

### 3. Test Register

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","first_name":"Test","last_name":"User","user_type":"student"}'
```

### 4. Test Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### 5. Access Database

```bash
docker-compose exec postgres psql -U advml_user -d career_intelligence
```

---

**🎉 Phase 1 Complete! Ready to scale with Phase 2.**

For detailed backend documentation, see: `/backend/README.md`
For quick start guide, see: `/PHASE_1_QUICKSTART.md`
