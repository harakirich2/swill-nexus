import aiosqlite
import json

async def init_db():
    async with aiosqlite.connect('swill_bot.db') as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                business_type TEXT,
                industry TEXT,
                budget TEXT,
                pain_points TEXT,
                contact_requested INTEGER DEFAULT 0,
                contact_info TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def save_user(telegram_id, business_type=None, industry=None, budget=None, pain_points=None):
    pain_points_str = json.dumps(pain_points) if pain_points else None
    async with aiosqlite.connect('swill_bot.db') as db:
        await db.execute("""
            INSERT OR REPLACE INTO users (telegram_id, business_type, industry, budget, pain_points)
            VALUES (?, ?, ?, ?, ?)
        """, (telegram_id, business_type, industry, budget, pain_points_str))
        await db.commit()

async def save_contact_request(telegram_id, contact_info):
    async with aiosqlite.connect('swill_bot.db') as db:
        await db.execute("""
            UPDATE users SET contact_requested = 1, contact_info = ? WHERE telegram_id = ?
        """, (contact_info, telegram_id))
        await db.commit()

async def get_user_data(telegram_id):
    async with aiosqlite.connect('swill_bot.db') as db:
        cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        row = await cursor.fetchone()
        if row:
            columns = [desc[0] for desc in cursor.description]
            user = dict(zip(columns, row))
            if user.get('pain_points'):
                user['pain_points'] = json.loads(user['pain_points'])
            return user
        return None

async def get_all_users():
    async with aiosqlite.connect('swill_bot.db') as db:
        cursor = await db.execute("SELECT * FROM users")
        rows = await cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        users = [dict(zip(columns, row)) for row in rows]
        for user in users:
            if user.get('pain_points'):
                user['pain_points'] = json.loads(user['pain_points'])
        return users