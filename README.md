# Udyam Setu

Udyam Setu is an independent rural business advisory, financial planning, and agricultural intelligence platform with English, Hindi, Marathi, and RTL Urdu support.

## Demo Login Credentials

- **Email**: `demo@udyamsetu.in`
- **Password**: `DemoUser@123`

The demo account, 13 business categories, 22 business ideas, and 5 government scheme references are automatically initialized and seeded on startup.

## Deploy on Vercel

This repository is configured for Vercel:

- `public/` — static frontend (`index.html`, `frontend/*.js`, `assets/*`) served via Vercel CDN.
- `api/index.py` — Vercel Python Serverless Function wrapping the FastAPI backend (`backend/app`).
- `requirements.txt` — Python runtime dependencies installed by Vercel.
- `vercel.json` — rewrites `/api/*` to the `/api` function and maps legacy HTML/asset paths.

### Steps to Deploy

1. Import this GitHub repository into Vercel as one standalone project, not as multiple Services. Leave **Root Directory** at the repository root (the directory containing `vercel.json`); the root project combines the static frontend and API function.
2. Set these values in **Vercel Project Settings -> Environment Variables** for Production (and Preview if needed):
   - `DATABASE_URL`: A PostgreSQL connection string from a managed provider (for example Neon or Supabase). Without it, the app uses `/tmp/udyam_setu.db`, which is temporary and can lose data between serverless instances.
   - `SECRET_KEY`: A random signing key of at least 32 characters for JWT sessions.
   - `GEMINI_API_KEY`: Optional Google Gemini API key for AI Assistant and AI Business Plan generation.
   - `ENVIRONMENT`: `production`. The app also defaults to production when Vercel sets `VERCEL=1`.
3. Leave custom Build Command and Output Directory unset so Vercel can detect the Python function and root `requirements.txt`.
4. Deploy. The frontend is served from `/`; the FastAPI endpoints are under `/api/v1/`. Check `/api/v1/health` after deployment.

The app can start without a database service for a temporary demo, but persistent PostgreSQL and a configured `SECRET_KEY` are required for reliable production data and sessions.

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
