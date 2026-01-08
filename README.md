# FastAPI + Supabase Projects

This repository contains two comprehensive FastAPI projects with Supabase integration, each designed for different use cases and complexity levels.

## 📁 Clean Project Structure

```
fastapi_supabase/                    # Root directory
├── fastapi-basic-supabase/          # Basic FastAPI + Supabase project
│   ├── app/                         # Application code
│   ├── supabase/                    # Supabase configuration
│   ├── scripts/                     # Utility scripts
│   ├── tests/                       # Test suite
│   ├── .env.example                 # Environment template
│   ├── requirements.txt             # Python dependencies
│   ├── docker-compose.yml           # Docker configuration
│   ├── Makefile                     # Development commands
│   └── start_dev.sh                 # Startup script
│
├── fastapi-ai-supabase/             # AI-enhanced FastAPI + Supabase project
│   ├── app/                         # AI application code
│   ├── supabase/                    # Supabase + pgvector configuration
│   ├── scripts/                     # AI utility scripts
│   ├── .env.example                 # AI environment template
│   ├── requirements.txt             # AI dependencies
│   ├── docker-compose.yml           # AI Docker configuration
│   ├── Makefile                     # AI development commands
│   └── start_ai_dev.sh              # AI startup script
│
├── README.md                        # This overview file
├── start_project.sh                 # Interactive project selector
└── .gitignore                       # Git ignore rules
```

## 🚀 Projects Overview

### 1. FastAPI Basic Supabase (`fastapi-basic-supabase/`)

A production-ready FastAPI application with comprehensive Supabase integration.

**🎯 Target Use Case:** Traditional web applications, APIs, and microservices

**✨ Key Features:**
- 🔐 **Authentication & Authorization**: JWT verification, magic links, RBAC, RLS
- 🗄️ **Database & CRUD**: Async SQLAlchemy, pagination, filtering, soft delete
- 🚀 **GraphQL**: Query, mutation support with auth protection
- ⚡ **Realtime**: WebSocket connections and database webhooks
- 🔒 **Security**: Field-level encryption, rate limiting, secure webhooks
- 📈 **Scaling**: Connection pooling, background tasks, caching

**🌐 Services (Port 8000):**
- FastAPI App: http://localhost:8000
- API Docs: http://localhost:8000/docs
- GraphQL: http://localhost:8000/graphql
- Supabase API: http://localhost:54321

### 2. FastAPI AI Supabase (`fastapi-ai-supabase/`)

An AI-enhanced FastAPI application with vector database and machine learning capabilities.

**🎯 Target Use Case:** AI-powered applications, document processing, semantic search

**🤖 AI Features:**
- 🧠 **Vector Database**: pgvector + Qdrant for semantic search
- 💬 **AI Chat**: OpenAI/Anthropic integration with context
- 📄 **Document AI**: Intelligent document processing and analysis
- 🔍 **Semantic Search**: AI-powered content discovery
- 📊 **Recommendations**: ML-driven content suggestions
- 🖼️ **Computer Vision**: Image analysis and processing

**🌐 Services (Port 8001):**
- FastAPI AI App: http://localhost:8001
- API Docs: http://localhost:8001/docs
- AI Chat: http://localhost:8001/api/v1/chat
- Vector Search: http://localhost:8001/api/v1/search
- Qdrant Vector DB: http://localhost:6333

## 🚀 Quick Start

### Basic Project
```bash
cd fastapi-basic-supabase
make setup
make dev
```

### AI Project
```bash
cd fastapi-ai-supabase
make ai-setup
# Add your AI API keys to .env file
make dev
```

## 📊 Feature Comparison

| Feature | Basic Project | AI Project |
|---------|---------------|------------|
| **Port** | 8000 | 8001 |
| **Authentication** | ✅ JWT + Supabase | ✅ JWT + Supabase |
| **Database CRUD** | ✅ PostgreSQL | ✅ PostgreSQL + pgvector |
| **GraphQL API** | ✅ Strawberry | ✅ Strawberry |
| **Background Tasks** | ✅ Dramatiq | ✅ Celery |
| **Webhooks** | ✅ Supabase | ✅ Supabase |
| **Vector Database** | ❌ | ✅ pgvector + Qdrant |
| **AI Chat** | ❌ | ✅ OpenAI/Anthropic |
| **Semantic Search** | ❌ | ✅ Vector similarity |
| **Document Processing** | ❌ | ✅ AI-powered |
| **Image Analysis** | ❌ | ✅ Computer vision |
| **Embeddings** | ❌ | ✅ OpenAI + local models |
| **Recommendations** | ❌ | ✅ ML-driven |

## 🔧 Development Commands

Both projects support similar development commands:

```bash
# Setup
make setup          # Basic setup
make ai-setup       # AI setup (AI project only)

# Development
make dev            # Start development environment
make dev-docker     # Full Docker environment

# Database
make db-init        # Initialize with sample data
make db-reset       # Reset database

# Maintenance
make test           # Run tests
make clean          # Clean up containers
make stop           # Stop all services
make logs           # View logs
```

## 🔑 Configuration

### Basic Project (.env)
```env
SUPABASE_URL=http://localhost:54321
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:54322/postgres
REDIS_URL=redis://localhost:6379/0
```

### AI Project (.env)
```env
# All basic project settings plus:
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
QDRANT_URL=http://localhost:6333
VECTOR_DIMENSION=1536
```

## 🏗️ Architecture

### Basic Project Architecture
```
FastAPI App (8000) ←→ Supabase (54321) ←→ PostgreSQL (54322)
       ↓
   Redis (6379) ←→ Background Tasks
```

### AI Project Architecture
```
FastAPI AI App (8001) ←→ Supabase (54321) ←→ PostgreSQL + pgvector (54322)
       ↓                                              ↓
   Redis (6379) ←→ Celery Tasks              Qdrant Vector DB (6333)
       ↓                                              ↓
   OpenAI/Anthropic APIs ←→ Embeddings ←→ Vector Search
```

## 🔧 Code Quality

Both projects follow modern Python best practices:

- **Pathlib**: All file operations use `pathlib.Path` instead of `os.path`
- **Async/Await**: Fully async-first architecture
- **Type Hints**: Comprehensive type annotations
- **Pydantic V2**: Modern data validation and serialization
- **SQLAlchemy 2.0**: Latest async ORM patterns
- **Docker**: Containerized development and deployment

## 📚 Documentation

Each project includes comprehensive documentation:

- **Basic Project**: `fastapi-basic-supabase/README.md`
- **AI Project**: `fastapi-ai-supabase/README.md`
- **Development Guide**: `DEVELOPMENT.md` (in each project)

## 🎯 When to Use Which Project

### Choose Basic Project When:
- Building traditional web applications or APIs
- Need authentication, CRUD operations, and basic features
- Don't require AI/ML capabilities
- Want a lightweight, fast-starting solution
- Building microservices or standard backends

### Choose AI Project When:
- Building AI-powered applications
- Need semantic search or document processing
- Want to integrate chatbots or AI assistants
- Require vector databases for similarity search
- Building recommendation systems
- Need computer vision capabilities

## ✨ Clean Architecture Benefits

- **No Duplication**: Each project is completely self-contained
- **Clear Separation**: No confusion between basic and AI features
- **Independent Development**: Work on either project without conflicts
- **Easy Navigation**: Simple, logical folder structure
- **Minimal Root**: Only essential management files in root directory

## 🚀 Getting Started

1. **Choose your project** based on requirements
2. **Navigate to the project folder**
3. **Follow the project-specific README**
4. **Run the setup commands**
5. **Start developing!**

Both projects are production-ready and can run simultaneously on different ports for development and testing purposes.

## 🤝 Contributing

1. Choose the appropriate project folder
2. Follow the development setup in the project README
3. Make your changes
4. Run tests with `make test`
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

**Happy coding!** 🚀 Choose the project that best fits your needs and start building amazing applications with FastAPI and Supabase.