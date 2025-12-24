from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from models import create_pool, get_all_users
from config import ADMIN_HOST, ADMIN_PORT
import uvicorn

app = FastAPI(title="SWILL NEXUS Admin Panel")

pool = None

@app.on_event("startup")
async def startup():
    global pool
    pool = await create_pool()

@app.get("/leads", response_class=HTMLResponse)
async def get_leads():
    users = await get_all_users(pool)
    html = """
    <html>
    <head><title>SWILL NEXUS Leads</title></head>
    <body>
    <h1>Leads</h1>
    <table border="1">
    <tr>
    <th>ID</th>
    <th>Telegram ID</th>
    <th>Business Type</th>
    <th>Industry</th>
    <th>Budget</th>
    <th>Pain Points</th>
    <th>Contact Requested</th>
    <th>Contact Info</th>
    <th>Created At</th>
    <th>Action</th>
    </tr>
    """
    for user in users:
        html += f"""
        <tr>
        <td>{user['id']}</td>
        <td>{user['telegram_id']}</td>
        <td>{user['business_type'] or 'N/A'}</td>
        <td>{user['industry'] or 'N/A'}</td>
        <td>{user['budget'] or 'N/A'}</td>
        <td>{', '.join(user['pain_points']) if user['pain_points'] else 'N/A'}</td>
        <td>{'Yes' if user.get('contact_requested', False) else 'No'}</td>
        <td>{user.get('contact_info', 'N/A')}</td>
        <td>{user['created_at']}</td>
        <td>
        <a href="tg://user?id={user['telegram_id']}" target="_blank">Send Message</a>
        <button onclick="navigator.clipboard.writeText('{user['telegram_id']}')">Copy ID</button>
        </td>
        </tr>
        """
    html += """
    </table>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

if __name__ == "__main__":
    uvicorn.run(app, host=ADMIN_HOST, port=ADMIN_PORT)