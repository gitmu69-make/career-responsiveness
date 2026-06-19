# Quick Start Guide - Career Intelligence Phase 2

## 🚀 FASTEST WAY TO TEST

### Option 1: Test with Running Services (Recommended)

```bash
# 1. Check what's running
docker compose ps

# 2. If backend not running, try building with fresh pip cache
docker compose up backend -d --build

# 3. Wait 30 seconds for startup, then test
curl http://localhost:8000/health

# 4. In new terminal, test frontend
npm install
npm run dev
# Browse to http://localhost:3000/auth
```

### Option 2: Quick API Tests (No Frontend Needed)

```bash
# Test health
curl http://localhost:8000/health

# Test auth register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email":"test@example.com",
    "password":"Test123!",
    "first_name":"Test",
    "last_name":"User",
    "user_type":"student"
  }'

# Test list jobs (no auth needed)
curl http://localhost:8000/api/jobs

# Test skills
curl http://localhost:8000/api/skills
```

### Option 3: Run Pytest Suite

```bash
# Run all 40+ API tests
docker-compose exec backend pytest tests/test_api.py -v --tb=short

# Run just one test
docker-compose exec backend pytest tests/test_api.py::test_health_check -v

# Run with coverage
docker-compose exec backend pytest tests/test_api.py --cov=app
```

## 📊 WHAT TO VERIFY

- [ ] Redis running on :6379
- [ ] PostgreSQL running on :5432
- [ ] Backend responding on :8000/health
- [ ] Swagger API docs at :8000/api/docs
- [ ] Frontend loads at :3000
- [ ] Can login at :3000/auth
- [ ] Dashboards load data from backend

## 🎯 PHASE 2 COMPLETION STATUS

| Component | Status | Files | Size |
|-----------|--------|-------|------|
| Backend API | ✅ Complete | 15 | ~50KB |
| JobberMaNgh Scraper | ✅ Complete | 1 | 368 lines |
| API Tests (40+ cases) | ✅ Complete | 1 | 463 lines |
| Celery Integration | ✅ Complete | 1 | 200+ lines |
| Frontend API Client | ✅ Complete | 1 | 7.7KB |
| Frontend Hooks | ✅ Complete | 1 | 5.1KB |
| Student Dashboard | ✅ Complete | 1 | 9.9KB |
| Employer Dashboard | ✅ Complete | 1 | 9.5KB |
| Auth Page | ✅ Complete | 1 | 8.8KB |
| **Total** | **✅ 8/16 items** | **23 files** | **~90KB** |

## 🐛 TROUBLESHOOTING

### Docker build takes too long
```bash
# Use --no-cache to skip cache issues
docker compose build --no-cache backend

# Or use existing images without rebuild
docker compose up -d --no-build
```

### Backend not starting
```bash
# Check logs
docker compose logs backend -f --tail=50

# Check database connection
docker compose logs postgres -f --tail=20

# Verify network
docker network inspect career-intelligence-main_career-intelligence-network
```

### Frontend can't reach backend
```bash
# Check .env.local
cat .env.local  # Should have NEXT_PUBLIC_API_URL=http://localhost:8000/api

# Verify backend is responding
curl http://localhost:8000/api/jobs

# Check browser console for CORS errors
# Frontend should be able to call http://localhost:8000 from localhost:3000
```

### Port already in use
```bash
# Find what's using the port
lsof -i :8000      # Backend
lsof -i :3000      # Frontend
lsof -i :5432      # Postgres
lsof -i :6379      # Redis

# Kill process using port (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

## 📝 NEXT PHASE WORK

**Remaining Phase 2 Tasks** (5 items):
1. Students endpoint GET/PUT (1-2 hours)
2. Email notifications (2 hours)
3. Company career page scraper (4 hours)
4. University curriculum scraper (4 hours)
5. Scheduled scraping setup (2 hours)

**Phase 3 (Future)**:
- Advanced analytics dashboard
- ML-based job recommendations
- Video interview platform
- Mobile app (React Native)

---

**Quick Start Command** (Copy & Paste):
```bash
docker compose ps && echo "Services ready!" || docker compose up -d && sleep 30 && docker compose ps
```

**Test Frontend** (Copy & Paste):
```bash
npm install && npm run dev
```

**Open in Browser**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/docs
- Redis: redis-cli -p 6379
