#!/bin/bash

# FastAPI + Supabase Local Development Startup Script

set -e

echo "🚀 Starting FastAPI + Supabase Local Development Environment"
echo "============================================================"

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
else
    echo "✅ .env file already exists"
fi

# Install Python dependencies if requirements.txt is newer than last install
if [ ! -f .venv/pyvenv.cfg ] || [ requirements.txt -nt .venv/pyvenv.cfg ]; then
    echo "📦 Setting up Python virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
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

# Start Supabase services
echo "🐳 Starting Supabase services with Docker..."
docker-compose up -d supabase-db supabase-kong supabase-auth supabase-rest supabase-realtime supabase-storage supabase-imgproxy supabase-inbucket redis

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are ready
check_service "Supabase API" "http://localhost:54321/rest/v1/"
check_service "Supabase Auth" "http://localhost:54321/auth/v1/settings"
check_service "Email Testing (Inbucket)" "http://localhost:54324/"

# Initialize database
echo "🗄️ Initializing database..."
python scripts/init_db.py --with-data

# Start the application and worker in the background
echo "🚀 Starting FastAPI application..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
APP_PID=$!

echo "👷 Starting background worker..."
dramatiq app.workers.tasks &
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
echo "🎉 Development environment is ready!"
echo "============================================================"
echo "📋 SERVICE INFORMATION"
echo "============================================================"
echo "🚀 FastAPI Application:     http://localhost:8000"
echo "📚 API Documentation:       http://localhost:8000/docs"
echo "🔍 GraphQL Playground:      http://localhost:8000/graphql"
echo "🏥 Health Check:            http://localhost:8000/api/v1/health"
echo ""
echo "🔧 SUPABASE SERVICES"
echo "------------------------------------------------------------"
echo "🌐 Supabase API:            http://localhost:54321"
echo "🗄️  Database:                localhost:54322"
echo "📧 Email Testing (Inbucket): http://localhost:54324"
echo "📊 Redis:                   localhost:6379"
echo ""
echo "🔑 TEST ACCOUNTS"
echo "------------------------------------------------------------"
echo "👑 Admin:      admin@example.com"
echo "👤 User:       user@example.com"
echo "🛡️  Moderator:  moderator@example.com"
echo ""
echo "💡 USEFUL COMMANDS"
echo "------------------------------------------------------------"
echo "🛑 Stop: Press Ctrl+C"
echo "🔄 Restart Supabase: docker-compose restart"
echo "📋 View logs: docker-compose logs -f"
echo "============================================================"
echo ""
echo "✨ Happy coding! Press Ctrl+C to stop all services."

# Wait for user interrupt
wait