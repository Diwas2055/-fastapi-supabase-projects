-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

ALTER TABLE posts ENABLE ROW LEVEL SECURITY;

-- Users policies
CREATE POLICY "Users can view own profile" ON users FOR
SELECT USING (
        auth.uid () = supabase_id
        OR NOT is_deleted
    );

CREATE POLICY "Users can update own profile" ON users FOR
UPDATE USING (auth.uid () = supabase_id);

CREATE POLICY "Admins can insert users" ON users FOR
INSERT
WITH
    CHECK (
        auth.jwt () ->> 'role' = 'service_role'
        OR (
            auth.jwt () -> 'user_metadata' ->> 'role'
        ) = 'admin'
    );

CREATE POLICY "Admins can delete users" ON users FOR DELETE USING (
    (
        auth.jwt () -> 'user_metadata' ->> 'role'
    ) = 'admin'
);

-- Posts policies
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