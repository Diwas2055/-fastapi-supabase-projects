#!/bin/bash

# FastAPI + Supabase Project Selector

echo "🚀 FastAPI + Supabase Project Selector"
echo "======================================"
echo ""
echo "Available Projects:"
echo "1. Basic FastAPI + Supabase (Port 8000)"
echo "   - Authentication & CRUD"
echo "   - GraphQL API"
echo "   - Background tasks"
echo "   - Webhooks"
echo ""
echo "2. AI-Enhanced FastAPI + Supabase (Port 8001)"
echo "   - All basic features plus:"
echo "   - Vector database (pgvector + Qdrant)"
echo "   - AI chat (OpenAI/Anthropic)"
echo "   - Semantic search"
echo "   - Document processing"
echo "   - Computer vision"
echo ""

read -p "Select project (1 or 2): " choice

case $choice in
    1)
        echo "🔧 Starting Basic FastAPI + Supabase project..."
        cd fastapi-basic-supabase
        if [ ! -f .env ]; then
            echo "📝 Setting up environment..."
            make setup
        fi
        echo "🚀 Starting development environment..."
        make dev
        ;;
    2)
        echo "🤖 Starting AI-Enhanced FastAPI + Supabase project..."
        cd fastapi-ai-supabase
        if [ ! -f .env ]; then
            echo "📝 Setting up AI environment..."
            make ai-setup
            echo ""
            echo "⚠️  IMPORTANT: Please edit the .env file and add your AI API keys:"
            echo "   - OPENAI_API_KEY for OpenAI models"
            echo "   - ANTHROPIC_API_KEY for Claude models"
            echo ""
            read -p "Press Enter after adding your API keys to continue..."
        fi
        echo "🚀 Starting AI development environment..."
        make dev
        ;;
    *)
        echo "❌ Invalid selection. Please choose 1 or 2."
        exit 1
        ;;
esac