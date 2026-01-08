.PHONY: help install dev dev-docker test clean setup stop logs

# Default target
help:
	@echo "🚀 FastAPI + Supabase Development Commands"
	@echo "=========================================="
	@echo "make setup      - Initial project setup"
	@echo "make dev        - Start local development (FastAPI local, Supabase in Docker)"
	@echo "make dev-docker - Start full Docker development environment"
	@echo "make test       - Run tests"
	@echo "make clean      - Clean up Docker containers and volumes"
	@echo "make stop       - Stop all services"
	@echo "make logs       - View Docker logs"
	@echo "make install    - Install Python dependencies"

# Initial setup
setup:
	@echo "🔧 Setting up development environment..."
	@cp .env.example .env || true
	@python3 -m venv .venv
	@.venv/bin/pip install --upgrade pip
	@.venv/bin/pip install -r requirements.txt
	@echo "✅ Setup complete! Run 'make dev' to start development."

# Install dependencies
install:
	@echo "📦 Installing Python dependencies..."
	@python3 -m venv .venv
	@.venv/bin/pip install --upgrade pip
	@.venv/bin/pip install -r requirements.txt

# Local development (FastAPI local, Supabase in Docker)
dev:
	@echo "🚀 Starting local development environment..."
	@./start_dev.sh

# Full Docker development
dev-docker:
	@echo "🐳 Starting full Docker development environment..."
	@python scripts/setup_local_dev.py

# Run tests
test:
	@echo "🧪 Running tests..."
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
	@echo "🗄️ Initializing database..."
	@.venv/bin/python scripts/init_db.py --with-data

db-migrate:
	@echo "🔄 Running database migrations..."
	@.venv/bin/python scripts/run_migrations.py upgrade

db-reset:
	@echo "🔄 Resetting database..."
	@docker-compose down -v
	@docker-compose up -d supabase-db
	@sleep 10
	@.venv/bin/python scripts/init_db.py --with-data