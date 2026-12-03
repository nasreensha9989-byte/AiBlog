from dotenv import load_dotenv
import os
import sqlite3
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from google import genai
from google.genai import errors

load_dotenv()

app = FastAPI()

# -----------------------------
# Jinja2 Templates
# -----------------------------
templates = Jinja2Templates(directory="templates")

# -----------------------------
# SQLite Database
# -----------------------------
DB_FILE = "blog_database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT,
            title TEXT,
            content TEXT,
            summary TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

# -----------------------------
# Gemini Client
# -----------------------------
try:
    client = genai.Client()
except Exception as e:
    print(f"Gemini Client Error : {e}")
    client = None


# -----------------------------
# Banner Image
# -----------------------------
@app.get("/roses.png")
async def get_rose_image():

    if os.path.exists("roses.jpg"):
        return FileResponse(
            "roses.jpg",
            media_type="image/jpeg"
        )

    return {"error": "Image not found"}




# -----------------------------
# Home Page
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, author, title, content, summary
        FROM posts
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    saved_posts = []

    for row in rows:
        saved_posts.append({
            "id": row[0],
            "author": row[1],
            "title": row[2],
            "content": row[3],
            "summary": row[4]
        })

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"posts": saved_posts}
    )

# -----------------------------
# Home Page
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, author, title, content, summary
        FROM posts
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    saved_posts = []

    for row in rows:
        saved_posts.append({
            "id": row[0],
            "author": row[1],
            "title": row[2],
            "content": row[3],
            "summary": row[4]
        })

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"posts": saved_posts}
    )

# -----------------------------
# Publish Blog
# -----------------------------
@app.post("/publish")
async def publish_post(

    author: str = Form(...),
    title: str = Form(...),
    content: str = Form(...)

):

    ai_summary = "AI was unable to generate a summary."

    if client:

        try:

            prompt = f"""
You are an assistant for a beautiful creative blog.

Read the article below and write a short engaging summary.

Maximum 3 bullet points.

Article:

{content}
"""

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            if response.text:
                ai_summary = response.text.strip()

        except errors.APIError as api_err:
            print(api_err)

        except Exception as err:
            print(err)

    conn = sqlite3.connect(DB_FILE)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO posts
        (author,title,content,summary)
        VALUES(?,?,?,?)
        """,
        (
            author,
            title,
            content,
            ai_summary
        )
    )

    conn.commit()

    conn.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# -----------------------------
# Delete Blog
# -----------------------------

@app.post("/delete/{post_id}")
async def delete_blog(post_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM posts WHERE id = ?",
        (post_id,)
    )

    conn.commit()
    conn.close()

    return RedirectResponse(url="/", status_code=303)
