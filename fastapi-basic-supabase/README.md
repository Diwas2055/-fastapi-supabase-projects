# FastAPI Basic Supabase Integration Project

A production-ready FastAPI application with comprehensive Supabase integration including authentication, database operations, GraphQL, realtime features, and more.

## 🚀 Features

- 🔐 **Authentication & Authorization**: JWT verification, magic links, RBAC, RLS
- 🗄️ **Database & CRUD**: Async SQLAlchemy, pagination, filtering, soft delete, auditing
- 🚀 **GraphQL**: Query, mutation, subscription support with auth protection
- ⚡ **Realtime**: WebSocket connections and database webhooks
- 🔒 **Security**: Field-level encryption, secrets management, secure webhooks
- 📈 **Scaling**: Read replicas, connection pooling, background tasks

## 🏗️ Architecture

- **FastAPI**: Async-first web framework
- **Supabase**: Backend-as-a-Service with Postgres
- **SQLAlchemy 2.0**: Async ORM with connection pooling
- **Strawberry GraphQL**: Modern GraphQL implementation
- **Redis**: Caching and session storage
- **Docker**: Containerized deployment

## 🚀 Quick Start

```bash
# Setup and start
cd fastapi-basic-supabase
./start_dev.sh
```

## 📊 Services

- **FastAPI App**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **GraphQL Playground**: http://localhost:8000/graphql
- **Health Check**: http://localhost:8000/api/v1/health
- **Supabase Studio**: http://localhost:54323
- **Database**: localhost:54322
- **Email Testing**: http://localhost:54324

## 🔧 Development

### Local Development Setup

**Prerequisites:**
- Python 3.11+
- Docker and Docker Compose
- Git

**Quick Start:**
```bash
# Clone and setup
cd fastapi-basic-supabase
cp .env.example .env
# The .env file is pre-configured for local development

# Option A: Full Docker Setup (Recommended)
make setup
make dev

# Option B: Local Development (FastAPI local, Supabase in Docker)
make setup
./start_dev.sh
```

### What Gets Started

**Supabase Services:**
- **Database**: PostgreSQL with Row Level Security
- **Auth**: User authentication and management
- **API**: Auto-generated REST API
- **Realtime**: WebSocket connections
- **Storage**: File storage service
- **Email Testing**: Inbucket for email testing

**Application Services:**
- **FastAPI App**: Main application server
- **Background Worker**: Dramatiq task processor
- **Redis**: Caching and task queue

### Test Data

The setup automatically creates:

**Users:**
- `admin@example.com` (Admin role)
- `user@example.com` (User role)  
- `moderator@example.com` (Moderator role)

**Posts:**
- Welcome post (Published, Featured)
- GraphQL tutorial (Published)
- Authentication guide (Published, Featured)
- Draft example (Draft)

## 🔧 Available Commands

```bash
make help          # Show all available commands
make setup         # Initial project setup
make dev           # Start local development
make dev-docker    # Start full Docker development
make test          # Run tests
make clean         # Clean up Docker containers
make stop          # Stop all services
make logs          # View Docker logs
make db-init       # Initialize database
make db-reset      # Reset database
```

## 📚 API Endpoints

### REST API
- **Health**: `GET /api/v1/health/`
- **Authentication**: 
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/magic-link`
  - `POST /api/v1/auth/refresh`
  - `POST /api/v1/auth/logout`
- **Users**: 
  - `GET /api/v1/users/me`
  - `PUT /api/v1/users/me`
  - `GET /api/v1/users/` (Admin only)
- **Posts**: 
  - `GET /api/v1/posts/`
  - `POST /api/v1/posts/`
  - `GET /api/v1/posts/{id}`
  - `PUT /api/v1/posts/{id}`
  - `DELETE /api/v1/posts/{id}`

### GraphQL
- **Endpoint**: `POST /graphql`
- **Playground**: `GET /graphql` (development only)

### Webhooks
- **Supabase Database**: `POST /api/v1/webhooks/supabase`
- **Supabase Auth**: `POST /api/v1/webhooks/auth`

## 🔐 Local Supabase Configuration

The local Supabase instance is configured with:

- **Database URL**: `postgresql://postgres:postgres@localhost:54322/postgres`
- **API URL**: `http://localhost:54321`
- **Anon Key**: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0`
- **Service Role Key**: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU`

## 🏆 Key Features Implemented

✅ **Authentication**: Complete JWT + Supabase auth integration  
✅ **Database**: Async SQLAlchemy with full CRUD operations  
✅ **GraphQL**: Strawberry GraphQL with auth protection  
✅ **Webhooks**: Supabase webhook processing  
✅ **Background Tasks**: Dramatiq task queue  
✅ **Caching**: Redis-based caching system  
✅ **Rate Limiting**: Redis-based rate limiting  
✅ **Encryption**: Field-level encryption utilities  
✅ **Testing**: Pytest async test framework  
✅ **Docker**: Complete containerization  
✅ **Migrations**: Alembic database migrations  
✅ **Monitoring**: Health checks and logging  

This FastAPI application provides a production-ready foundation with comprehensive Supabase integration, covering authentication, database operations, GraphQL, webhooks, and background tasks.