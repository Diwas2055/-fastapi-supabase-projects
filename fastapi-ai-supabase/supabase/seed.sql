-- Insert AI models
INSERT INTO
    ai_models (
        name,
        provider,
        model_type,
        config,
        is_active
    )
VALUES (
        'gpt-3.5-turbo',
        'openai',
        'chat',
        '{"max_tokens": 4000, "temperature": 0.7}',
        true
    ),
    (
        'gpt-4',
        'openai',
        'chat',
        '{"max_tokens": 8000, "temperature": 0.7}',
        true
    ),
    (
        'text-embedding-ada-002',
        'openai',
        'embedding',
        '{"dimensions": 1536}',
        true
    ),
    (
        'claude-3-sonnet',
        'anthropic',
        'chat',
        '{"max_tokens": 4000, "temperature": 0.7}',
        true
    ),
    (
        'all-MiniLM-L6-v2',
        'huggingface',
        'embedding',
        '{"dimensions": 384}',
        true
    ) ON CONFLICT (name) DO NOTHING;

-- Insert sample users
INSERT INTO
    users (
        supabase_id,
        email,
        username,
        full_name,
        role,
        is_active,
        is_verified,
        email_verified
    )
VALUES (
        '00000000-0000-0000-0000-000000000001',
        'admin@example.com',
        'admin',
        'Admin User',
        'admin',
        true,
        true,
        true
    ),
    (
        '00000000-0000-0000-0000-000000000002',
        'user@example.com',
        'testuser',
        'Test User',
        'user',
        true,
        true,
        true
    ),
    (
        '00000000-0000-0000-0000-000000000003',
        'moderator@example.com',
        'moderator',
        'Moderator User',
        'moderator',
        true,
        true,
        true
    ),
    (
        '00000000-0000-0000-0000-000000000004',
        'ai-researcher@example.com',
        'airesearcher',
        'AI Researcher',
        'user',
        true,
        true,
        true
    ) ON CONFLICT (email) DO NOTHING;

-- Insert sample documents
INSERT INTO
    documents (
        title,
        content,
        file_type,
        processing_status,
        author_id,
        metadata
    )
VALUES (
        'Introduction to Machine Learning',
        'Machine learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computer systems to improve their performance on a specific task through experience. The field of machine learning has grown exponentially in recent years, driven by advances in computing power, the availability of large datasets, and improvements in algorithmic techniques.',
        'txt',
        'completed',
        (
            SELECT id
            FROM users
            WHERE
                email = 'ai-researcher@example.com'
        ),
        '{"tags": ["machine-learning", "ai", "introduction"], "language": "en"}'
    ),
    (
        'Deep Learning Fundamentals',
        'Deep learning is a subset of machine learning that uses artificial neural networks with multiple layers to model and understand complex patterns in data. These networks are inspired by the structure and function of the human brain, consisting of interconnected nodes (neurons) that process and transmit information. Deep learning has revolutionized many fields including computer vision, natural language processing, and speech recognition.',
        'txt',
        'completed',
        (
            SELECT id
            FROM users
            WHERE
                email = 'ai-researcher@example.com'
        ),
        '{"tags": ["deep-learning", "neural-networks", "ai"], "language": "en"}'
    ),
    (
        'Natural Language Processing Overview',
        'Natural Language Processing (NLP) is a branch of artificial intelligence that deals with the interaction between computers and humans through natural language. The ultimate objective of NLP is to read, decipher, understand, and make sense of human languages in a manner that is valuable. NLP combines computational linguistics with statistical, machine learning, and deep learning models.',
        'txt',
        'completed',
        (
            SELECT id
            FROM users
            WHERE
                email = 'user@example.com'
        ),
        '{"tags": ["nlp", "language", "processing"], "language": "en"}'
    ),
    (
        'Computer Vision Applications',
        'Computer vision is a field of artificial intelligence that trains computers to interpret and understand the visual world. Using digital images from cameras and videos and deep learning models, machines can accurately identify and classify objects and then react to what they see. Computer vision applications include autonomous vehicles, medical image analysis, facial recognition, and augmented reality.',
        'txt',
        'completed',
        (
            SELECT id
            FROM users
            WHERE
                email = 'moderator@example.com'
        ),
        '{"tags": ["computer-vision", "image-processing", "ai"], "language": "en"}'
    ) ON CONFLICT DO NOTHING;

-- Insert sample document chunks (with placeholder embeddings)
-- Note: In a real application, these would be generated by the embedding service
INSERT INTO
    document_chunks (
        document_id,
        chunk_index,
        content,
        metadata
    )
VALUES (
        (
            SELECT id
            FROM documents
            WHERE
                title = 'Introduction to Machine Learning'
        ),
        0,
        'Machine learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computer systems to improve their performance on a specific task through experience.',
        '{"chunk_type": "paragraph", "word_count": 32}'
    ),
    (
        (
            SELECT id
            FROM documents
            WHERE
                title = 'Introduction to Machine Learning'
        ),
        1,
        'The field of machine learning has grown exponentially in recent years, driven by advances in computing power, the availability of large datasets, and improvements in algorithmic techniques.',
        '{"chunk_type": "paragraph", "word_count": 28}'
    ),
    (
        (
            SELECT id
            FROM documents
            WHERE
                title = 'Deep Learning Fundamentals'
        ),
        0,
        'Deep learning is a subset of machine learning that uses artificial neural networks with multiple layers to model and understand complex patterns in data.',
        '{"chunk_type": "paragraph", "word_count": 26}'
    ),
    (
        (
            SELECT id
            FROM documents
            WHERE
                title = 'Deep Learning Fundamentals'
        ),
        1,
        'These networks are inspired by the structure and function of the human brain, consisting of interconnected nodes (neurons) that process and transmit information.',
        '{"chunk_type": "paragraph", "word_count": 25}'
    ) ON CONFLICT (document_id, chunk_index) DO NOTHING;

-- Insert sample conversations
INSERT INTO
    conversations (title, user_id, system_prompt)
VALUES (
        'AI Research Discussion',
        (
            SELECT id
            FROM users
            WHERE
                email = 'ai-researcher@example.com'
        ),
        'You are an AI research assistant. Help the user understand complex AI concepts and provide detailed explanations.'
    ),
    (
        'Machine Learning Help',
        (
            SELECT id
            FROM users
            WHERE
                email = 'user@example.com'
        ),
        'You are a helpful AI tutor specializing in machine learning. Provide clear, educational responses.'
    ) ON CONFLICT DO NOTHING;

-- Insert sample messages
INSERT INTO
    messages (
        conversation_id,
        role,
        content
    )
VALUES (
        (
            SELECT id
            FROM conversations
            WHERE
                title = 'AI Research Discussion'
        ),
        'user',
        'Can you explain the difference between supervised and unsupervised learning?'
    ),
    (
        (
            SELECT id
            FROM conversations
            WHERE
                title = 'AI Research Discussion'
        ),
        'assistant',
        'Supervised learning uses labeled training data to learn a mapping from inputs to outputs, while unsupervised learning finds patterns in data without labeled examples. Supervised learning includes tasks like classification and regression, while unsupervised learning includes clustering and dimensionality reduction.'
    ),
    (
        (
            SELECT id
            FROM conversations
            WHERE
                title = 'Machine Learning Help'
        ),
        'user',
        'What are neural networks?'
    ),
    (
        (
            SELECT id
            FROM conversations
            WHERE
                title = 'Machine Learning Help'
        ),
        'assistant',
        'Neural networks are computing systems inspired by biological neural networks. They consist of interconnected nodes (neurons) organized in layers that process information by passing signals between them. They can learn complex patterns in data through training.'
    ) ON CONFLICT DO NOTHING;