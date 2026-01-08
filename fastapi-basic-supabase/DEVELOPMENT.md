# Development Guide

This guide covers local development setup, testing, and deployment for the FastAPI + Supabase project.

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
# Make the startup script executable and run it
chmod +x start_dev.sh
./start_dev.sh
```

### Option 2: Using Make
```bash
# Initial setup
make setup

# Start development
make dev
```

### Option 3: Manual Setup
```bash
# 1. Environment setup
cp .env.example .env

# 2. Install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Start Supabase services
docker-compose up -d supabase-db supabase-kong supabase-auth supabase-rest supabase-realtime supabase-storage supabase-imgproxy supabase-inbucket redis

# 4. Initialize database
python scripts/init_db.py --with-data

# 5. Start application
uvicorn app.main:app --reload &
dramatiq app.workers.tasks &
```

## 🏗️ Architecture Overview

### Local Supabase Stack
- **PostgreSQL Database**: Port 54322
- **Kong API Gateway**: Port 54321 (main API endpoint)
- **GoTrue Auth**: User authentication and management
- **PostgREST**: Auto-generated REST API
- **Realtime**: WebSocket connections for live updates
- **Storage**: File storage service
- **Inbucket**: Email testing (Port 54324)

### Application Stack
- **FastAPI**: Main application server (Port 8000)
- **Dramatiq**: Background task processor
- **Redis**: Caching and task queue (Port 6379)

## 🔧 Development Workflow

### 1. Making Changes

**Backend Changes:**
- FastAPI automatically reloads on file changes
- Database schema changes require migrations
- New background tasks are automatically picked up

**Database Changes:**
```bash
# Generate migration
python scripts/run_migrations.py generate "Description of changes"

# Apply migration
python scripts/run_migrations.py upgrade
```

### 2. Testing

**Run all tests:**
```bash
make test
# or
pytest
```

**Run specific tests:**
```bash
pytest tests/test_auth.py
pytest tests/test_auth.py::test_register_user
```

**Test with coverage:**
```bash
pytest --cov=app --cov-report=html
```

### 3. API Testing

**REST API:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**GraphQL:**
- Playground: http://localhost:8000/graphql

**Example API calls:**
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","username":"testuser"}'

# Get posts
curl http://localhost:8000/api/v1/posts/
```

## 🗄️ Database Management

### Supabase Local Database

**Connection Details:**
- Host: localhost
- Port: 54322
- Database: postgres
- Username: postgres
- Password: postgres

**Connect with psql:**
```bash
psql -h localhost -p 54322 -U postgres -d postgres
```

**Useful SQL queries:**
```sql
-- View all users
SELECT * FROM users;

-- View all posts with authors
SELECT p.title, p.status, u.email as author 
FROM posts p 
JOIN users u ON p.author_id = u.id;

-- Check RLS policies
SELECT * FROM pg_policies;
```

### Database Operations

**Reset database:**
```bash
make db-reset
```

**Initialize with sample data:**
```bash
make db-init
```

**Run migrations:**
```bash
make db-migrate
```

## 🔐 Authentication Flow

### Local Development Users

The setup creates these test users:

| Email | Password | Role | Supabase ID |
|-------|----------|------|-------------|
| admin@example.com | - | admin | 00000000-0000-0000-0000-000000000001 |
| user@example.com | - | user | 00000000-0000-0000-0000-000000000002 |
| moderator@example.com | - | moderator | 00000000-0000-0000-0000-000000000003 |

### Authentication Methods

1. **Email/Password**: Traditional login
2. **Magic Links**: Passwordless authentication
3. **JWT Tokens**: API authentication

### Testing Authentication

**Get JWT token:**
```bash
# Register new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"newuser@example.com","password":"password123"}'

# Login existing user
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'
```

**Use JWT token:**
```bash
# Get current user profile
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:8000/api/v1/users/me
```

## 🔄 Background Tasks

### Task Types

1. **Webhook Processing**: Handle Supabase database changes
2. **Email Notifications**: Welcome emails, post notifications
3. **Analytics**: Generate usage reports
4. **Cleanup**: Remove expired tokens
5. **Sync**: Synchronize with Supabase

### Monitoring Tasks

**View task logs:**
```bash
docker-compose logs -f worker
```

**Redis task queue:**
```bash
# Connect to Redis
redis-cli -h localhost -p 6379

# View queues
KEYS *
LLEN dramatiq:default
```

## 📧 Email Testing

Inbucket provides email testing at http://localhost:54324

**Features:**
- View all sent emails
- Test email templates
- Debug email delivery

**Email flows to test:**
1. User registration welcome email
2. Magic link authentication
3. Password reset
4. Post publication notifications

## 🔍 Debugging

### Common Issues

**Services not starting:**
```bash
# Check Docker status
docker-compose ps

# View service logs
docker-compose logs supabase-db
docker-compose logs supabase-kong
```

**Database connection issues:**
```bash
# Test database connection
python -c "
import asyncio
from app.database import AsyncSessionLocal
async def test():
    async with AsyncSessionLocal() as db:
        print('Database connection successful!')
asyncio.run(test())
"
```

**Authentication issues:**
```bash
# Test Supabase connection
curl http://localhost:54321/rest/v1/ \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0"
```

### Logging

**Application logs:**
```bash
# FastAPI logs
docker-compose logs -f app

# Worker logs  
docker-compose logs -f worker
```

**Database logs:**
```bash
docker-compose logs -f supabase-db
```

## 🚀 Deployment

### Production Checklist

1. **Environment Variables:**
   - Set `ENVIRONMENT=production`
   - Configure production Supabase instance
   - Set strong secrets and keys

2. **Database:**
   - Run migrations
   - Set up backups
   - Configure connection pooling

3. **Security:**
   - Configure CORS origins
   - Set up HTTPS
   - Enable rate limiting

4. **Monitoring:**
   - Set up health checks
   - Configure logging
   - Monitor background tasks

### Docker Production

```bash
# Build production image
docker build -t fastapi-supabase-app .

# Run with production settings
docker run -p 8000:8000 --env-file .env.production fastapi-supabase-app
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Supabase Documentation](https://supabase.com/docs)
- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/en/20/)
- [Dramatiq Documentation](https://dramatiq.io/)
- [Strawberry GraphQL Documentation](https://strawberry.rocks/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

### Code Style

- Use Black for code formatting
- Follow PEP 8 guidelines
- Add type hints
- Write docstrings for functions
- Keep functions small and focused