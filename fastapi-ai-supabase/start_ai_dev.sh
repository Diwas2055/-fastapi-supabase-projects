#!/bin/bash

# FastAPI AI + Supabase Local Development Startup Script

set -e

echo "🤖 Starting FastAPI AI + Supabase Development Environment"
echo "=========================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo "⚠️  Please edit .env file and add your AI API keys (OpenAI, Anthropic, etc.)"
else
    echo "✅ .env file already exists"
fi

# Create uploads directory
mkdir -p uploads
echo "📁 Created uploads directory"

# Install Python dependencies if requirements.txt is newer than last install
if [ ! -f .venv/pyvenv.cfg ] || [ requirements.txt -nt .venv/pyvenv.cfg ]; then
    echo "📦 Setting up Python virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Download spaCy model
    echo "📚 Downloading spaCy language model..."
    python -m spacy download en_core_web_sm
    
    echo "✅ Python dependencies installed"
else
    echo "✅ Python virtual environment already set up"
    source .venv/bin/activate
fi

# Function to check if a service is running
check_service() {
    local service_name=$1
    local url=$2
    local max_attempts=30
    local attempt=1
    
    echo "🔍 Checking $service_name..."
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s "$url" > /dev/null 2>&1; then
            echo "✅ $service_name is ready!"
            return 0
        fi
        
        echo "⏳ Waiting for $service_name... (attempt $attempt/$max_attempts)"
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo "❌ $service_name failed to start"
    return 1
}

# Start all services with Docker
echo "🐳 Starting AI services with Docker..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 15

# Check if services are ready
check_service "Supabase API" "http://localhost:54321/rest/v1/"
check_service "Qdrant Vector DB" "http://localhost:6333/collections"
check_service "Redis" "http://localhost:6379" || echo "⚠️  Redis check skipped (no HTTP endpoint)"

# Initialize database
echo "🗄️ Initializing database with AI schema..."
python scripts/init_ai_db.py --with-data

# Start the application and worker in the background
echo "🚀 Starting FastAPI AI application..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001 &
APP_PID=$!

echo "👷 Starting AI background worker..."
celery -A app.workers.celery_app worker --loglevel=info &
WORKER_PID=$!

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    
    # Kill background processes
    if [ ! -z "$APP_PID" ]; then
        kill $APP_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$WORKER_PID" ]; then
        kill $WORKER_PID 2>/dev/null || true
    fi
    
    # Stop Docker services
    echo "🐳 Stopping Docker services..."
    docker-compose down
    
    echo "✅ Cleanup completed!"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Wait a moment for services to start
sleep 5

# Show service information
echo ""
echo "🎉 AI Development environment is ready!"
echo "=========================================================="
echo "📋 SERVICE INFORMATION"
echo "=========================================================="
echo "🤖 FastAPI AI App:          http://localhost:8001"
echo "📚 API Documentation:       http://localhost:8001/docs"
echo "🔍 GraphQL Playground:      http://localhost:8001/graphql"
echo "🏥 Health Check:            http://localhost:8001/api/v1/health"
echo "💬 AI Chat Interface:       http://localhost:8001/api/v1/chat"
echo "🔎 Vector Search:           http://localhost:8001/api/v1/search"
echo ""
echo "🔧 AI SERVICES"
echo "------------------------------------------------------------"
echo "🌐 Supabase API:            http://localhost:54321"
echo "🗄️  Database (pgvector):     localhost:54322"
echo "🔍 Qdrant Vector DB:        http://localhost:6333"
echo "📧 Email Testing (Inbucket): http://localhost:54324"
echo "📊 Redis:                   localhost:6379"
echo ""
echo "🤖 AI FEATURES"
echo "------------------------------------------------------------"
echo "📄 Document Processing:     Upload and process documents"
echo "🔍 Semantic Search:         AI-powered content search"
echo "💬 AI Chat:                 Conversational AI interface"
echo "📊 Recommendations:         AI-driven content suggestions"
echo "🖼️  Image Analysis:          Computer vision capabilities"
echo ""
echo "🔑 TEST ACCOUNTS"
echo "------------------------------------------------------------"
echo "👑 Admin:      admin@example.com"
echo "👤 User:       user@example.com"
echo "🛡️  Moderator:  moderator@example.com"
echo "🤖 AI User:    ai-researcher@example.com"
echo ""
echo "💡 USEFUL COMMANDS"
echo "------------------------------------------------------------"
echo "🛑 Stop: Press Ctrl+C"
echo "🔄 Restart services: docker-compose restart"
echo "📋 View logs: docker-compose logs -f"
echo "🧹 Clean vectors: docker-compose exec qdrant curl -X DELETE localhost:6333/collections/documents"
echo "=========================================================="
echo ""
echo "⚠️  IMPORTANT: Make sure to add your AI API keys to the .env file!"
echo "   - OPENAI_API_KEY for OpenAI models"
echo "   - ANTHROPIC_API_KEY for Claude models"
echo "   - HUGGINGFACE_API_KEY for Hugging Face models"
echo ""
echo "✨ Happy AI coding! Press Ctrl+C to stop all services."

# Wait for user interrupt
wait