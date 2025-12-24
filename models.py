import asyncpg
from config import DATABASE_URL

async def create_pool():
    return await asyncpg.create_pool(DATABASE_URL)

async def init_db(pool):
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                business_type TEXT,
                industry TEXT,
                budget TEXT,
                pain_points TEXT[],
                contact_requested BOOLEAN DEFAULT FALSE,
                contact_info TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        # Add columns if they don't exist
        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS contact_requested BOOLEAN DEFAULT FALSE
        """)
        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS contact_info TEXT
        """)

async def save_user(pool, telegram_id, business_type=None, industry=None, budget=None, pain_points=None):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO users (telegram_id, business_type, industry, budget, pain_points)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (telegram_id) DO UPDATE SET
                business_type = EXCLUDED.business_type,
                industry = EXCLUDED.industry,
                budget = EXCLUDED.budget,
                pain_points = EXCLUDED.pain_points
        """, telegram_id, business_type, industry, budget, pain_points)

async def save_contact_request(pool, telegram_id, contact_info):
    async with pool.acquire() as conn:
        await conn.execute("""
            UPDATE users SET contact_requested = TRUE, contact_info = $2 WHERE telegram_id = $1
        """, telegram_id, contact_info)

async def get_user_data(pool, telegram_id):
    async with pool.acquire() as conn:
        return await conn.fetchrow("SELECT * FROM users WHERE telegram_id = $1", telegram_id)

async def get_all_users(pool):
    async with pool.acquire() as conn:
        return await conn.fetch("SELECT * FROM users")