# FastAPI AI-Powered Application with Self-Hosted Supabase

A comprehensive FastAPI application with self-hosted Supabase integration, featuring AI services including vector database, embeddings, and intelligent content processing.

## 🤖 AI Features

- **Vector Database**: Supabase pgvector for semantic search
- **Embeddings**: OpenAI/Hugging Face embeddings for content similarity
- **Semantic Search**: AI-powered content discovery
- **Content Analysis**: Automated content categorization and tagging
- **Recommendation Engine**: AI-driven content recommendations
- **Chat Interface**: AI-powered chat with document context
- **Image Analysis**: Computer vision for image processing
- **Text Generation**: AI content generation and summarization

## 🏗️ Architecture

- **FastAPI**: Async-first web framework
- **Self-Hosted Supabase**: Complete backend-as-a-service
- **pgvector**: PostgreSQL extension for vector operations
- **Redis**: Caching and vector storage
- **OpenAI/Hugging Face**: AI model integrations
- **Qdrant**: Alternative vector database option
- **Celery**: Background AI processing tasks

## 🚀 Quick Start

```bash
# Setup and start
cd fastapi-ai-supabase
./start_ai_dev.sh
```

## 📊 Services

- **FastAPI App**: http://localhost:8001
- **Supabase Studio**: http://localhost:54323
- **Vector Search API**: http://localhost:8001/api/v1/search
- **AI Chat Interface**: http://localhost:8001/api/v1/chat
- **Admin Dashboard**: http://localhost:8001/admin

## 🔧 AI Integrations

### Vector Database
- Semantic document search
- Content similarity matching
- Recommendation systems

### Content Processing
- Automatic text summarization
- Content categorization
- Sentiment analysis
- Language detection

### Image AI
- Object detection
- Image classification
- OCR text extraction
- Visual similarity search