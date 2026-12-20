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

## Usage

Open http://localhost:5173, choose a resume (`.pdf` or `.md`, max 5 MB), paste a job description, and click **Analyze resume**. The report shows a 0–100 fitment score with a tier (Strong / Good / Moderate / Weak fit), a short summary, and recommendations grouped into missing keywords, skill gaps, phrasing suggestions, and formatting notes.

Every analysis is saved to a local SQLite file, `resume_analyzer.db` at the repo root (created automatically on first start, gitignored; set `DATABASE_PATH` to use a different file). Open the **History** tab to see past runs and click one to view its full report.

## API

- `POST /api/analyze` — multipart form with `resume` (file) and `job_description` (text). Saves and returns the analysis (report plus `id`, `created_at`, `resume_filename`, `job_description`). `400` for an invalid file or empty job description, `502` if the Gemini call fails, `500` if it can't be saved.
- `GET /api/analyses` — the 50 most recent analyses (id, timestamp, filename, score, tier), newest first.
- `GET /api/analyses/{id}` — one saved analysis with its full report; `404` if it doesn't exist.
- `GET /api/ping-gemini` — smoke test that sends a hardcoded prompt to Gemini and returns the reply (`502` if the API key is missing or invalid).
- `GET /api/health` — liveness check.
