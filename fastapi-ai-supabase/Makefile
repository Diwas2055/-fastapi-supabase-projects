.PHONY: help install dev dev-docker test clean setup stop logs ai-setup

# Default target
help:
	@echo "🤖 FastAPI AI + Supabase Development Commands"
	@echo "=============================================="
	@echo "make setup      - Initial project setup"
	@echo "make ai-setup   - Setup with AI dependencies"
	@echo "make dev        - Start local development"
	@echo "make dev-docker - Start full Docker development environment"
	@echo "make test       - Run tests"
	@echo "make clean      - Clean up Docker containers and volumes"
	@echo "make stop       - Stop all services"
	@echo "make logs       - View Docker logs"
	@echo "make install    - Install Python dependencies"
	@echo "make vectors    - Reset vector database"

# Initial setup
setup:
	@echo "🔧 Setting up AI development environment..."
	@cp .env.example .env || true
	@mkdir -p uploads
	@python3 -m venv .venv
	@.venv/bin/pip install --upgrade pip
	@.venv/bin/pip install -r requirements.txt
	@echo "✅ Setup complete! Add your AI API keys to .env and run 'make dev'"

# AI-specific setup
ai-setup: setup
	@echo "🧠 Setting up AI models and dependencies..."
	@.venv/bin/python -m spacy download en_core_web_sm
	@echo "📚 Downloaded spaCy language model"
	@echo "✅ AI setup complete!"

# Install dependencies
install:
	@echo "📦 Installing Python dependencies..."
	@python3 -m venv .venv
	@.venv/bin/pip install --upgrade pip
	@.venv/bin/pip install -r requirements.txt
	@.venv/bin/python -m spacy download en_core_web_sm

# Local development
dev:
	@echo "🚀 Starting AI development environment..."
	@./start_ai_dev.sh

# Full Docker development
dev-docker:
	@echo "🐳 Starting full Docker AI development environment..."
	@docker-compose up --build

# Run tests
test:
	@echo "🧪 Running AI tests..."
	@.venv/bin/python -m pytest

# Clean up
clean:
	@echo "🧹 Cleaning up Docker containers and volumes..."
	@docker-compose down -v --remove-orphans
	@docker system prune -f

# Stop services
stop:
	@echo "🛑 Stopping all services..."
	@docker-compose down

# View logs
logs:
	@echo "📋 Viewing Docker logs..."
	@docker-compose logs -f

# Database operations
db-init:
	@echo "🗄️ Initializing AI database..."
	@.venv/bin/python scripts/init_ai_db.py --with-data

# Reset vector database
vectors:
	@echo "🔄 Resetting vector database..."
	@docker-compose exec qdrant curl -X DELETE http://localhost:6333/collections/documents || true
	@echo "✅ Vector database reset"

# AI-specific operations
embeddings:
	@echo "🧠 Generating embeddings for existing documents..."
	@.venv/bin/python scripts/generate_embeddings.py

chat-test:
	@echo "💬 Testing AI chat functionality..."
	@curl -X POST http://localhost:8001/api/v1/chat/test \
		-H "Content-Type: application/json" \
		-d '{"message": "Hello, how are you?"}'

search-test:
	@echo "🔍 Testing semantic search..."
	@curl -X POST http://localhost:8001/api/v1/search \
		-H "Content-Type: application/json" \
		-d '{"query": "machine learning algorithms", "limit": 5}'

# Health checks
health:
	@echo "🏥 Checking service health..."
	@curl -s http://localhost:8001/api/v1/health | python -m json.tool

# Development utilities
format:
	@echo "🎨 Formatting code..."
	@.venv/bin/black app/ scripts/
	@.venv/bin/isort app/ scripts/

lint:
	@echo "🔍 Linting code..."
	@.venv/bin/flake8 app/ scripts/
	@.venv/bin/mypy app/

# Backup and restore
backup:
	@echo "💾 Creating database backup..."
	@docker-compose exec supabase-db pg_dump -U postgres postgres > backup_$(shell date +%Y%m%d_%H%M%S).sql

restore:
	@echo "📥 Restoring database from backup..."
	@echo "Usage: make restore BACKUP_FILE=backup_20240101_120000.sql"
	@docker-compose exec -T supabase-db psql -U postgres postgres < $(BACKUP_FILE)