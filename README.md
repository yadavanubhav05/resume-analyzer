# Resume Analyzer

Local full-stack app that scores a resume against a job description using the Gemini API. See `AGENTS.md` for conventions.

## Setup

### Backend (http://localhost:8000)

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set GEMINI_API_KEY
uvicorn main:app --reload
```

### Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

## Smoke test

Open http://localhost:5173 and click **Ping Gemini**. The backend's `GET /api/ping-gemini` sends a hardcoded prompt to Gemini and returns the reply. If the API key is missing or invalid, the endpoint returns `502` with the error message.
