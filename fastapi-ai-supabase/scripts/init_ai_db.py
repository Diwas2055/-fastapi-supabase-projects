#!/usr/bin/env python3
"""
AI Database initialization script.
Creates tables and optionally seeds with AI-focused sample data.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.database import init_db, AsyncSessionLocal
from app.repositories.user_repository import UserRepository
from app.repositories.document_repository import DocumentRepository
from app.models.user import UserRole
from app.models.document import DocumentType, ProcessingStatus
from loguru import logger


async def create_ai_sample_data():
    """Create AI-focused sample data for development."""
    async with AsyncSessionLocal() as db:
        user_repo = UserRepository(db)
        doc_repo = DocumentRepository(db)

        # Create AI researcher user
        ai_researcher_data = {
            "supabase_id": "00000000-0000-0000-0000-000000000004",
            "email": "ai-researcher@example.com",
            "username": "airesearcher",
            "full_name": "AI Researcher",
            "role": UserRole.USER,
            "is_active": True,
            "is_verified": True,
            "email_verified": True,
            "bio": "AI researcher specializing in machine learning and natural language processing.",
        }

        existing_researcher = await user_repo.get_by_email(ai_researcher_data["email"])
        if not existing_researcher:
            ai_researcher = await user_repo.create(ai_researcher_data)
            logger.info(f"Created AI researcher user: {ai_researcher.email}")
        else:
            ai_researcher = existing_researcher
            logger.info("AI researcher user already exists")

        # Create sample AI documents
        ai_documents = [
            {
                "title": "Introduction to Machine Learning",
                "content": """Machine learning is a subset of artificial intelligence (AI) that provides systems the ability to automatically learn and improve from experience without being explicitly programmed. Machine learning focuses on the development of computer programs that can access data and use it to learn for themselves.

The process of learning begins with observations or data, such as examples, direct experience, or instruction, in order to look for patterns in data and make better decisions in the future based on the examples that we provide. The primary aim is to allow the computers to learn automatically without human intervention or assistance and adjust actions accordingly.

Machine learning algorithms build a model based on training data in order to make predictions or decisions without being explicitly programmed to do so. Machine learning algorithms are used in a wide variety of applications, such as in medicine, email filtering, speech recognition, and computer vision, where it is difficult or unfeasible to develop conventional algorithms to perform the needed tasks.""",
                "file_type": DocumentType.TXT,
                "processing_status": ProcessingStatus.COMPLETED,
                "author_id": ai_researcher.id,
                "metadata": {
                    "tags": ["machine-learning", "ai", "introduction", "algorithms"],
                    "language": "en",
                    "difficulty": "beginner",
                    "estimated_reading_time": 3,
                },
            },
            {
                "title": "Deep Learning and Neural Networks",
                "content": """Deep learning is part of a broader family of machine learning methods based on artificial neural networks with representation learning. Learning can be supervised, semi-supervised or unsupervised.

Deep-learning architectures such as deep neural networks, deep belief networks, deep reinforcement learning, recurrent neural networks and convolutional neural networks have been applied to fields including computer vision, speech recognition, natural language processing, machine translation, bioinformatics, drug design, medical image analysis, material inspection and board game programs, where they have produced results comparable to and in some cases surpassing human expert performance.

Artificial neural networks (ANNs) were inspired by information processing and distributed communication nodes in biological systems. ANNs have various differences from biological brains. Specifically, neural networks tend to be static and symbolic, while the biological brain of most living organisms is dynamic (plastic) and analog.""",
                "file_type": DocumentType.TXT,
                "processing_status": ProcessingStatus.COMPLETED,
                "author_id": ai_researcher.id,
                "metadata": {
                    "tags": ["deep-learning", "neural-networks", "ai", "advanced"],
                    "language": "en",
                    "difficulty": "intermediate",
                    "estimated_reading_time": 4,
                },
            },
            {
                "title": "Natural Language Processing Fundamentals",
                "content": """Natural language processing (NLP) is a subfield of linguistics, computer science, and artificial intelligence concerned with the interactions between computers and human language, in particular how to program computers to process and analyze large amounts of natural language data.

The goal is a computer capable of "understanding" the contents of documents, including the contextual nuances of the language within them. The technology can then accurately extract information and insights contained in the documents as well as categorize and organize the documents themselves.

Challenges in natural language processing frequently involve speech recognition, natural language understanding, and natural language generation. Modern NLP algorithms are based on machine learning, especially statistical machine learning. The paradigm of machine learning is different from that of most prior attempts at language processing.""",
                "file_type": DocumentType.TXT,
                "processing_status": ProcessingStatus.COMPLETED,
                "author_id": ai_researcher.id,
                "metadata": {
                    "tags": [
                        "nlp",
                        "natural-language-processing",
                        "linguistics",
                        "text-analysis",
                    ],
                    "language": "en",
                    "difficulty": "intermediate",
                    "estimated_reading_time": 3,
                },
            },
            {
                "title": "Computer Vision and Image Recognition",
                "content": """Computer vision is an interdisciplinary scientific field that deals with how computers can gain high-level understanding from digital images or videos. From the perspective of engineering, it seeks to understand and automate tasks that the human visual system can do.

Computer vision tasks include methods for acquiring, processing, analyzing and understanding digital images, and extraction of high-dimensional data from the real world in order to produce numerical or symbolic information, e.g. in the forms of decisions. Understanding in this context means the transformation of visual images (the input of the retina) into descriptions of the world that make sense to thought processes and can elicit appropriate action.

This image understanding can be seen as the disentangling of symbolic information from image data using models constructed with the aid of geometry, physics, statistics, and learning theory. The scientific discipline of computer vision is concerned with the theory behind artificial systems that extract information from images.""",
                "file_type": DocumentType.TXT,
                "processing_status": ProcessingStatus.COMPLETED,
                "author_id": ai_researcher.id,
                "metadata": {
                    "tags": [
                        "computer-vision",
                        "image-recognition",
                        "visual-processing",
                        "ai",
                    ],
                    "language": "en",
                    "difficulty": "intermediate",
                    "estimated_reading_time": 4,
                },
            },
            {
                "title": "Reinforcement Learning Concepts",
                "content": """Reinforcement learning (RL) is an area of machine learning concerned with how intelligent agents ought to take actions in an environment in order to maximize the notion of cumulative reward. Reinforcement learning is one of three basic machine learning paradigms, alongside supervised learning and unsupervised learning.

Reinforcement learning differs from supervised learning in not needing labelled input/output pairs to be presented, and in not needing sub-optimal actions to be explicitly corrected. Instead the focus is on finding a balance between exploration (of uncharted territory) and exploitation (of current knowledge).

The environment is typically stated in the form of a Markov decision process (MDP), because many reinforcement learning algorithms for this context use dynamic programming techniques. The main difference between the classical dynamic programming methods and reinforcement learning algorithms is that the latter do not assume knowledge of an exact mathematical model of the MDP and they target large MDPs where exact methods become infeasible.""",
                "file_type": DocumentType.TXT,
                "processing_status": ProcessingStatus.COMPLETED,
                "author_id": ai_researcher.id,
                "metadata": {
                    "tags": [
                        "reinforcement-learning",
                        "rl",
                        "agents",
                        "decision-making",
                    ],
                    "language": "en",
                    "difficulty": "advanced",
                    "estimated_reading_time": 4,
                },
            },
        ]

        for doc_data in ai_documents:
            existing_doc = await doc_repo.get_by_title(doc_data["title"])
            if not existing_doc:
                doc = await doc_repo.create(doc_data, created_by=doc_data["author_id"])
                logger.info(f"Created AI document: {doc.title}")
            else:
                logger.info(f"AI document already exists: {doc_data['title']}")

        await db.commit()
        logger.info("AI sample data creation completed!")


async def main():
    """Main initialization function."""
    logger.info("🤖 Initializing AI database...")

    # Initialize database tables
    await init_db()
    logger.info("🗄️ Database tables created")

    # Create AI sample data
    if len(sys.argv) > 1 and sys.argv[1] == "--with-data":
        logger.info("🧠 Creating AI sample data...")
        await create_ai_sample_data()
        logger.info("✅ AI sample data created")

    logger.info("🎉 AI database initialization complete!")


if __name__ == "__main__":
    asyncio.run(main())
