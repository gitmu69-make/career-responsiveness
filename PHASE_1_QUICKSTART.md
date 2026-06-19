# ADVMLabs Career Intelligence - Phase 1 Quick Start

## ⚡ Get Running in 2 Minutes

### Prerequisites
- Docker & Docker Compose installed
- OR Python 3.10+, PostgreSQL, Redis

### Step 1: Navigate to Project
```bash
cd c:\Users\mujahid\Desktop\career-intelligence-main
```

### Step 2: Start Services
```bash
docker-compose up -d
```

**What starts:**
- PostgreSQL (database) on port 5432
- Redis (cache) on port 6379
- FastAPI backend on port 8000
- Celery worker (background jobs)

### Step 3: Access API
- **Swagger Docs**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/health
- **Base API**: http://localhost:8000

---

## 🔐 Test Authentication

### 1. Register New User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "first_name": "Test",
    "last_name": "User",
    "user_type": "student"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 3. Use Token
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/auth/me
```

---

## 📊 Database Access

### Via Docker
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U advml_user -d career_intelligence

# Common queries:
\dt                    # List tables
SELECT * FROM users;   # View users
\q                     # Exit
```

### Via Redis
```bash
# Connect to Redis
docker-compose exec redis redis-cli

# Common commands:
PING                   # Check connection (returns PONG)
KEYS *                 # List all keys
GET key_name           # Get value
EXIT                   # Exit
```

---

## 🗂️ Project Layout

```
career-intelligence-main/
├── backend/                    ← Backend API
│   ├── app/
│   │   ├── models/            ← Database models
│   │   ├── api/               ← Endpoints
│   │   ├── schemas/           ← Request/response validation
│   │   ├── main.py            ← FastAPI app
│   │   └── security.py        ← Auth utilities
│   ├── seed_data.py           ← Demo data
│   ├── requirements.txt        ← Dependencies
│   └── Dockerfile
│
├── frontend/                   ← Next.js React UI (existing)
│   ├── app/
│   ├── package.json
│   └── ...
│
└── docker-compose.yml         ← Container orchestration
```

---

## 📝 Database Models

### Created 14 Tables
- `users` - All user accounts
- `students` - Student profiles
- `employers` - Company profiles
- `jobs` - Job postings
- `skills` - Skill taxonomy
- `certifications` - Professional certs
- `universities` - Educational institutions
- `programs` - Degree programs
- `courses` - University courses
- `learning_paths` - Personalized roadmaps
- `employability_scores` - Job-student matching
- + Association tables for many-to-many relationships

---

## 🔄 Common Commands

### Start Everything
```bash
docker-compose up -d
```

### Stop Everything
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f backend      # FastAPI logs
docker-compose logs -f postgres     # Database logs
docker-compose logs -f redis        # Cache logs
```

### Restart Backend
```bash
docker-compose restart backend
```

### Seed Database
```bash
docker-compose exec backend python seed_data.py
```

### Run Tests
```bash
docker-compose exec backend pytest tests/ -v
```

### Connect to Database
```bash
docker-compose exec postgres psql -U advml_user -d career_intelligence
```

### Clear Everything & Restart
```bash
docker-compose down -v           # Remove volumes (delete data)
docker-compose up -d             # Start fresh
docker-compose exec backend python seed_data.py  # Reseed
```

---

## 🎯 What's Available Now

✅ User registration & login  
✅ JWT token authentication  
✅ Student & employer accounts  
✅ Job database schema  
✅ Skill taxonomy  
✅ API documentation  
✅ Database models  
✅ Docker containerization  

❌ Job listing endpoints (Phase 2)  
❌ Skill extraction AI (Phase 2)  
❌ Web scrapers (Phase 2)  
❌ Employability scoring (Phase 2)  
❌ Learning paths (Phase 2)  

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Stop all Docker containers
docker-compose down

# List processes on port 8000
netstat -ano | findstr :8000

# Or use different port (edit docker-compose.yml)
```

### Database Connection Error
```bash
# Check PostgreSQL is running
docker-compose ps

# Check logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### JWT Token Invalid
```bash
# Generate new token by logging in again
# Access tokens expire in 30 minutes
# Use refresh token to get new access token without re-login
```

### Can't Connect to http://localhost:8000
```bash
# Verify backend is running
docker-compose ps backend

# Check logs
docker-compose logs backend

# Restart
docker-compose restart backend
```

---

## 📚 Next Steps

1. **Explore the API** - Go to http://localhost:8000/api/docs
2. **Test Endpoints** - Try register & login
3. **Understand Models** - Review `/backend/app/models/`
4. **Read Documentation** - See `/backend/README.md`
5. **Prepare for Phase 2** - Review `/backend/app/scrapers/`

---

## 🔑 Environment Variables

Located in `backend/.env`:

```env
DATABASE_URL=postgresql://advml_user:advml_password@localhost:5432/career_intelligence
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-super-secret-key-here
GEMINI_API_KEY=your-gemini-key-here
DEBUG=False
ENVIRONMENT=development
LOG_LEVEL=INFO
```

**To change**: Edit `backend/.env` and restart containers

---

## 📞 Need Help?

1. Check backend logs: `docker-compose logs backend`
2. Review `/backend/README.md` for detailed setup
3. Check `/backend/app/main.py` for app configuration
4. Review `/backend/app/api/auth.py` for auth flow
5. See `/backend/seed_data.py` for database structure

---

**You're all set! 🚀**

The backend is ready. Next phase will add job scrapers, AI analysis, and advanced features.

Last updated: 2026-06-10
