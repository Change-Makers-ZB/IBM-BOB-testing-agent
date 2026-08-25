-- IBM BOB PostgreSQL initialization
-- This runs when the container first starts with an empty data volume.
-- Actual schema is managed by Alembic migrations.

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pg_trgm for future full-text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Grant permissions to the application user
GRANT ALL PRIVILEGES ON DATABASE ibmbob TO ibmbob;
