-- Create custom types
CREATE TYPE user_role AS ENUM ('admin', 'user', 'moderator');

CREATE TYPE post_status AS ENUM ('draft', 'published', 'archived');

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid (),
    supabase_id UUID UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE,
    full_name VARCHAR(255),
    bio TEXT,
    avatar_url VARCHAR(500),
    role user_role DEFAULT 'user',
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    email_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP
    WITH
        TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP
    WITH
        TIME ZONE DEFAULT NOW(),
        last_login TIMESTAMP
    WITH
        TIME ZONE,
        password_changed_at TIMESTAMP
    WITH
        TIME ZONE,
        is_deleted BOOLEAN DEFAULT false,
        created_by UUID,
        updated_by UUID
);

-- Create posts table
CREATE TABLE IF NOT EXISTS posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid (),
    title VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    content TEXT NOT NULL,
    excerpt TEXT,
    status post_status DEFAULT 'draft',
    is_featured BOOLEAN DEFAULT false,
    meta_title VARCHAR(255),
    meta_description TEXT,
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    author_id UUID NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    created_at TIMESTAMP
    WITH
        TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP
    WITH
        TIME ZONE DEFAULT NOW(),
        is_deleted BOOLEAN DEFAULT false,
        created_by UUID,
        updated_by UUID
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);

CREATE INDEX IF NOT EXISTS idx_users_username ON users (username);

CREATE INDEX IF NOT EXISTS idx_users_supabase_id ON users (supabase_id);

CREATE INDEX IF NOT EXISTS idx_users_role ON users (role);

CREATE INDEX IF NOT EXISTS idx_users_is_active ON users (is_active);

CREATE INDEX IF NOT EXISTS idx_users_is_deleted ON users (is_deleted);

CREATE INDEX IF NOT EXISTS idx_posts_slug ON posts (slug);

CREATE INDEX IF NOT EXISTS idx_posts_author_id ON posts (author_id);

CREATE INDEX IF NOT EXISTS idx_posts_status ON posts (status);

CREATE INDEX IF NOT EXISTS idx_posts_is_featured ON posts (is_featured);

CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts (created_at);

CREATE INDEX IF NOT EXISTS idx_posts_is_deleted ON posts (is_deleted);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_posts_updated_at BEFORE UPDATE ON posts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security (RLS) Policies
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

ALTER TABLE posts ENABLE ROW LEVEL SECURITY;

-- Users can read their own profile and public profiles
CREATE POLICY "Users can view own profile" ON users FOR
SELECT USING (
        auth.uid () = supabase_id
        OR NOT is_deleted
    );

-- Users can update their own profile
CREATE POLICY "Users can update own profile" ON users FOR
UPDATE USING (auth.uid () = supabase_id);

-- Only admins can insert users (or service role)
CREATE POLICY "Admins can insert users" ON users FOR
INSERT
WITH
    CHECK (
        auth.jwt () ->> 'role' = 'service_role'
        OR (
            auth.jwt () -> 'user_metadata' ->> 'role'
        ) = 'admin'
    );

-- Only admins can delete users
CREATE POLICY "Admins can delete users" ON users FOR DELETE USING (
    (
        auth.jwt () -> 'user_metadata' ->> 'role'
    ) = 'admin'
);

-- Posts visibility based on status and ownership
CREATE POLICY "Published posts are viewable by everyone" ON posts FOR
SELECT USING (
        status = 'published'
        AND NOT is_deleted
    );

CREATE POLICY "Users can view own posts" ON posts FOR
SELECT USING (
        auth.uid () IN (
            SELECT supabase_id
            FROM users
            WHERE
                id = posts.author_id
        )
        AND NOT is_deleted
    );

CREATE POLICY "Moderators can view all posts" ON posts FOR
SELECT USING (
        (
            auth.jwt () -> 'user_metadata' ->> 'role'
        ) IN ('admin', 'moderator')
        AND NOT is_deleted
    );

-- Users can create posts
CREATE POLICY "Authenticated users can create posts" ON posts FOR
INSERT
WITH
    CHECK (
        auth.uid () IN (
            SELECT supabase_id
            FROM users
            WHERE
                id = posts.author_id
        )
    );

-- Users can update their own posts, moderators can update any
CREATE POLICY "Users can update own posts" ON posts FOR
UPDATE USING (
    auth.uid () IN (
        SELECT supabase_id
        FROM users
        WHERE
            id = posts.author_id
    )
    OR (
        auth.jwt () -> 'user_metadata' ->> 'role'
    ) IN ('admin', 'moderator')
);

-- Users can delete their own posts, moderators can delete any
CREATE POLICY "Users can delete own posts" ON posts FOR DELETE USING (
    auth.uid () IN (
        SELECT supabase_id
        FROM users
        WHERE
            id = posts.author_id
    )
    OR (
        auth.jwt () -> 'user_metadata' ->> 'role'
    ) IN ('admin', 'moderator')
);

-- Insert sample data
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
    ) ON CONFLICT (email) DO NOTHING;

-- Insert sample posts
INSERT INTO
    posts (
        title,
        slug,
        content,
        excerpt,
        status,
        is_featured,
        author_id
    )
VALUES (
        'Welcome to FastAPI with Supabase',
        'welcome-to-fastapi-with-supabase',
        'This is a comprehensive FastAPI application with full Supabase integration. It includes authentication, database operations, GraphQL, realtime features, and more.',
        'A comprehensive FastAPI application with full Supabase integration.',
        'published',
        true,
        (
            SELECT id
            FROM users
            WHERE
                email = 'admin@example.com'
        )
    ),
    (
        'Getting Started with GraphQL',
        'getting-started-with-graphql',
        'Learn how to use GraphQL with this FastAPI application. This post covers queries, mutations, and subscriptions.',
        'Learn how to use GraphQL with this FastAPI application.',
        'published',
        false,
        (
            SELECT id
            FROM users
            WHERE
                email = 'user@example.com'
        )
    ),
    (
        'Draft Post Example',
        'draft-post-example',
        'This is a draft post that demonstrates the draft functionality.',
        'A draft post example.',
        'draft',
        false,
        (
            SELECT id
            FROM users
            WHERE
                email = 'user@example.com'
        )
    ) ON CONFLICT (slug) DO NOTHING;