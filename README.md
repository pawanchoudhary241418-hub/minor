# Udyam Setu

Udyam Setu is an independent rural business advisory, financial planning, and agricultural intelligence platform with English, Hindi, Marathi, and RTL Urdu support.

## Demo Login Credentials

- **Email**: `demo@udyamsetu.in`
- **Password**: `DemoUser@123`

The demo account, 13 business categories, 22 business ideas, and 5 government scheme references are automatically initialized and seeded on startup.

## Deploy on Vercel

This repository is structured for zero-config Vercel deployment:

- `public/` — static frontend (`index.html`, `frontend/*.js`, `assets/*`) served via Vercel CDN.
- `api/index.py` — Vercel Python Serverless Function wrapping the FastAPI backend (`backend/app`).
- `requirements.txt` — Python runtime dependencies installed by Vercel.
- `vercel.json` — rewrites `/api/*` to `/api/index` and maps legacy HTML/asset paths.

### Steps to Deploy

1. Import or deploy the `udyamsetu-main` project folder (the folder containing `vercel.json`) in Vercel.
2. *(Optional but recommended for persistent storage across cold starts)* Set these Environment Variables in **Vercel Project Settings -> Environment Variables**:
   - `DATABASE_URL`: A PostgreSQL connection string (e.g., Neon, Supabase, or Vercel Postgres). If omitted, Vercel runs with an ephemeral `/tmp/udyam_setu.db` SQLite database.
   - `SECRET_KEY`: A random 32+ character signing key for JWT sessions.
   - `GEMINI_API_KEY`: Optional Google Gemini API key to enable AI Assistant & AI Business Plan generation.
   - `ENVIRONMENT`: `production`
3. Deploy — Vercel serves the frontend at `/` and the FastAPI backend at `/api/v1/*`.

## Run Locally (Windows PowerShell)

1. **Start Backend (`http://127.0.0.1:8001`)**:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
   ```
2. **Start Frontend (`http://127.0.0.1:3001`)** in another terminal:
   ```powershell
   .\backend\.venv\Scripts\python.exe .\frontend\serve_frontend.py --port 3001
   ```
3. Open `http://127.0.0.1:3001/` in your browser.
