# Resume Analyzer

A local full-stack web app that scores how well a resume fits a job description. Upload a resume (PDF or Markdown), paste a job description, and the app uses Google's Gemini API to return a **0–100 fitment score** plus specific recommendations: missing keywords, skill gaps, phrasing improvements, and formatting notes. Every analysis is saved to a local SQLite database so you can come back to past reports.

> **Built with Claude.** This project's code was written with [Claude Code](https://claude.com/claude-code), Anthropic's agentic coding tool. The goal was to **learn Claude Code and its ecosystem** through a realistic workflow: Jira tickets read over MCP, a guided feature-development plugin, project conventions in `AGENTS.md`, and a branch-and-PR flow on GitHub. See [How this project was built](#how-this-project-was-built).

---

## Table of contents

- [Screenshots](#screenshots)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Using the app](#using-the-app)
- [API reference](#api-reference)
- [Data storage](#data-storage)
- [Error handling](#error-handling)
- [How this project was built](#how-this-project-was-built)
- [Known limitations and next steps](#known-limitations-and-next-steps)

---

## Screenshots

All screenshots use a made-up sample resume and job descriptions.

**1. Upload a resume and paste a job description**

![Analyze form with a resume selected and a job description pasted](docs/screenshots/01-analyze-form.png)

**2. Get a fitment score and grouped recommendations**

![Analysis report showing a 75/100 Good fit score with missing keywords, skill gaps, phrasing suggestions and formatting notes](docs/screenshots/02-analysis-report.png)

**3. Browse past analyses**

![History tab listing three past analyses with dates, resume filenames and color-coded scores](docs/screenshots/03-history.png)

**4. Reopen any saved report**

![A saved report reopened from history, showing a 15/100 Weak fit score for a frontend role](docs/screenshots/04-history-detail.png)

---

## Features

- **Resume upload**: `.pdf` (text-based) and `.md` files up to 5 MB.
- **Pasted job description**: plain text of any length.
- **LLM fitment analysis**: Gemini compares the two documents and returns structured JSON, which is checked against a Pydantic schema before it's used.
- **Score and tier**: a 0–100 score with a tier label calculated from it in code, so the score and label always agree:

  | Score | Tier |
  |---|---|
  | 85–100 | Strong fit |
  | 70–84 | Good fit |
  | 40–69 | Moderate fit |
  | 0–39 | Weak fit |

- **Grouped recommendations**: a short summary plus four lists: missing keywords, skill gaps, phrasing suggestions, and formatting notes.
- **Persistent history**: every successful run is saved to SQLite with the raw resume text, job description, and full report, so past results can be shown again without calling the LLM.
- **Clear errors**: bad file types, empty inputs, unreadable PDFs, and Gemini failures each show a specific message in the UI.

---

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Python 3.11+, [FastAPI](https://fastapi.tiangolo.com/), Uvicorn |
| Frontend | [React](https://react.dev/) 18 + [Vite](https://vite.dev/) |
| Database | SQLite (Python standard-library `sqlite3`) |
| LLM | Gemini (`gemini-2.5-flash` by default) via `google-generativeai` |
| File parsing | `pypdf` for PDF, UTF-8 decoding for Markdown |
| Validation | Pydantic models for every request and response |

---

## Architecture

```
┌────────────────────────┐   multipart/form-data    ┌──────────────────────────────────────────┐
│  React (Vite) :5173    │ ───────────────────────▶ │  FastAPI :8000                           │
│                        │   POST /api/analyze      │                                          │
│  Analyze tab           │                          │  routes/resume.py                        │
│   └ ResumeUploadForm   │                          │    1. validate job description           │
│   └ AnalysisReport     │                          │    2. file_parser.extract_text()  ──┐    │
│                        │                          │    3. gemini_client.analyze()  ─────┼──▶ Gemini API
│  History tab           │   GET /api/analyses      │    4. database.save_analysis() ──┐  │    │
│   └ HistoryList        │ ◀─────────────────────── │                                  │  │    │
│   └ AnalysisReport     │   GET /api/analyses/{id} │  routes/analyses.py ─────────────┤  │    │
└────────────────────────┘                          └──────────────────────────────────┼──┼────┘
                                                                                       ▼  │
                                                                        resume_analyzer.db (SQLite)
```

**What happens on one request:**

1. The frontend sends the resume file and job description as a multipart form.
2. The backend rejects an empty job description, then checks the file's type and size and extracts its text.
3. `gemini_client.analyze()` builds the prompt, asks Gemini for a JSON reply, and checks it against the `GeminiAnalysis` model. It then calculates the tier from the score.
4. The report is saved to SQLite together with the inputs, and the saved record (report plus `id` and `created_at`) is returned.
5. The History tab reads saved records back through the `/api/analyses` endpoints. Gemini isn't called again.

**Design conventions** (from [`AGENTS.md`](AGENTS.md)):
- All endpoints are under `/api/...` and use Pydantic models; no raw dicts cross route boundaries.
- Prompt construction lives only in `services/gemini_client.py`.
- LLM failures return a clear `502` rather than falling back silently.
- Frontend API calls live in `src/api/`. Components are small, functional, and use hooks.

---

## Project structure

```
resume-analyzer/
├── backend/
│   ├── main.py                  # FastAPI app, CORS, router mounting, DB init on startup
│   ├── database.py              # SQLite schema + save/list/get helpers
│   ├── models.py                # Pydantic schemas (GeminiAnalysis, AnalysisReport, AnalysisRecord, ...)
│   ├── routes/
│   │   ├── resume.py            # POST /api/analyze
│   │   ├── analyses.py          # GET /api/analyses, GET /api/analyses/{id}
│   │   └── gemini.py            # GET /api/ping-gemini (smoke test)
│   ├── services/
│   │   ├── gemini_client.py     # Prompt building, Gemini calls, tier mapping
│   │   └── file_parser.py       # PDF / Markdown validation and text extraction
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Analyze / History tabs
│   │   ├── pages/
│   │   │   ├── ResumeReview.jsx     # Upload → analyze → show report
│   │   │   └── AnalysisHistory.jsx  # List past runs, open one
│   │   ├── components/
│   │   │   ├── ResumeUploadForm.jsx
│   │   │   ├── AnalysisReport.jsx
│   │   │   ├── RecommendationList.jsx
│   │   │   └── HistoryList.jsx
│   │   ├── api/
│   │   │   ├── client.js        # Base URL + shared error handling
│   │   │   ├── resume.js        # analyzeResume()
│   │   │   └── analyses.js      # listAnalyses(), getAnalysis()
│   │   └── utils/
│   │       ├── formatDate.js
│   │       └── tierColors.js
│   ├── package.json
│   └── vite.config.js
├── docs/screenshots/            # Images used in this README
├── AGENTS.md                    # Standing technical conventions for humans and AI agents
└── resume_analyzer.db           # Created at runtime (gitignored)
```

---

## Getting started

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer, with npm
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 1. Backend (http://localhost:8000)

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
echo 'GEMINI_API_KEY=your_key_here' > .env
uvicorn main:app --reload
```

> **Tip:** run `uvicorn` with the virtual environment **activated** (or call `venv/bin/uvicorn` directly). A globally installed `uvicorn` uses a different Python and fails with `ModuleNotFoundError: No module named 'fastapi'`.

Check it's running at http://localhost:8000/api/health. Interactive API docs are at http://localhost:8000/docs.

### 2. Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### 3. Smoke test the Gemini connection (optional)

```bash
curl http://localhost:8000/api/ping-gemini
```

A `200` with a short reply means your key works. A `502` includes the reason, for example `GEMINI_API_KEY is not set`.

---

## Configuration

All settings are environment variables, loaded from `backend/.env` by `python-dotenv`. `.env` is gitignored; never commit your key.

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | Yes | – | Gemini API key used for every analysis |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Gemini model name |
| `DATABASE_PATH` | No | `<repo>/resume_analyzer.db` | SQLite file location (handy for testing with a throwaway DB) |
| `VITE_API_BASE_URL` | No (frontend) | `http://localhost:8000` | Backend URL the frontend calls |

CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`. If you serve the frontend somewhere else, update `allow_origins` in `backend/main.py`.

Restart `uvicorn` after editing `.env`; `--reload` only watches Python files.

---

## Using the app

1. **Analyze tab**: choose a `.pdf` or `.md` resume, paste the job description, and click **Analyze resume**. A Gemini call usually takes a few seconds.
2. Read the report: the score and tier at the top, a short summary, then the four recommendation lists. A list with nothing to report says "Nothing to flag."
3. **History tab**: shows your 50 most recent runs, newest first, with local date and time, resume filename, and score. Click a row to reopen its full report; you can expand the job description it was scored against at the bottom. Use **← Back to history** to return.

Scanned or image-only PDFs have no text layer to extract. Use a text-based PDF or a Markdown export of your resume.

---

## API reference

All endpoints return JSON. Errors use FastAPI's standard shape: `{"detail": "message"}`.

### `POST /api/analyze`

Analyze a resume against a job description and save the result.

**Request**: `multipart/form-data`

| Field | Type | Notes |
|---|---|---|
| `resume` | file | `.pdf` or `.md`, at most 5 MB |
| `job_description` | text | Must not be empty or only whitespace |

```bash
curl -X POST http://localhost:8000/api/analyze \
  -F "resume=@my_resume.pdf" \
  -F "job_description=Senior Backend Engineer. Python, FastAPI, PostgreSQL, AWS."
```

**Response `200`**

```json
{
  "id": 3,
  "created_at": "2026-12-20T12:52:10+00:00",
  "resume_filename": "my_resume.pdf",
  "job_description": "Senior Backend Engineer. Python, FastAPI, PostgreSQL, AWS.",
  "score": 75,
  "tier": "Good fit",
  "summary": "Strong Python and FastAPI background; missing explicit AWS experience.",
  "missing_keywords": ["AWS", "Kubernetes"],
  "skill_gaps": ["No demonstrated cloud infrastructure experience"],
  "phrasing_suggestions": ["Quantify the scale of the APIs you built"],
  "formatting_notes": ["Add a dedicated Technical Skills section"]
}
```

| Status | When |
|---|---|
| `400` | Empty job description; unsupported, empty, oversize, corrupt, or non-UTF-8 file; no extractable text |
| `422` | `resume` field missing |
| `502` | Gemini API key missing or invalid, Gemini call failed, or reply in an unexpected format |
| `500` | Analysis could not be saved to the database |

### `GET /api/analyses`

The 50 most recent analyses, newest first.

```json
[
  { "id": 3, "created_at": "2026-12-20T12:52:10+00:00", "resume_filename": "my_resume.pdf", "score": 75, "tier": "Good fit" }
]
```

### `GET /api/analyses/{id}`

One saved analysis, in the same shape as the `POST /api/analyze` response. Returns `404` if the id doesn't exist.

### `GET /api/ping-gemini`

Smoke test: sends a fixed prompt to Gemini and returns `{ "model", "prompt", "response" }`. Returns `502` on failure.

### `GET /api/health`

Liveness check: `{ "status": "ok" }`.

---

## Data storage

The database is a single SQLite file. It's created automatically, along with its schema, when the backend starts. There are no migrations to run.

**Table: `analyses`**

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER PK | Auto-increment id |
| `created_at` | TEXT | UTC timestamp, ISO 8601 |
| `resume_filename` | TEXT | Original upload filename |
| `resume_text` | TEXT | Raw text extracted from the resume |
| `job_description` | TEXT | Job description as submitted (trimmed) |
| `score` | INTEGER | 0–100 |
| `tier` | TEXT | Tier calculated from the score |
| `report_json` | TEXT | Full report as JSON |

Because the raw inputs are stored next to the output, every past result can be reproduced and shown again without calling the LLM. To reset history, stop the backend and delete `resume_analyzer.db`.

Inspect it directly:

```bash
sqlite3 resume_analyzer.db "SELECT id, created_at, resume_filename, score, tier FROM analyses ORDER BY id DESC;"
```

---

## Error handling

| Situation | Where it's caught | What the user sees |
|---|---|---|
| No file, wrong type, empty job description | Frontend form (before sending) | Inline red message |
| Same checks, plus size, corrupt PDF, encoding | `file_parser.py` / `routes/resume.py` → `400` | Backend message shown in red |
| Gemini down, bad key, malformed reply | `gemini_client.py` → `GeminiError` → `502` | "Gemini API call failed: …" |
| Database can't be written or read | `database.py` → `DatabaseError` → `500` | "Failed to save analysis: …" |
| Backend not running | `src/api/client.js` | "Could not reach the backend. Is it running on …?" |

---

## How this project was built

This repository is a hands-on exercise in **AI-assisted software development**. Its code was written with **Claude Code**, Anthropic's agentic coding tool, working in the terminal alongside the developer. The intent was not just to produce an app, but to **learn Claude Code and its surrounding ecosystem** by running a realistic, ticket-driven workflow from start to finish.

### Workflow

1. **Tickets in Jira.** Each unit of work was a Jira story with acceptance criteria:
   - KAN-5: project scaffolding and a Gemini smoke test
   - KAN-6: resume and job description upload, producing the analysis report
   - KAN-7: saving analyses to SQLite, with a history view
2. **Conventions in `AGENTS.md`.** Standing rules covered the stack, folder layout, API and database conventions, and git practices. Claude Code reads this file automatically, so every change followed the same conventions without repeating them in each request.
3. **Claude Code reads the ticket** through the **Atlassian MCP server** (Model Context Protocol), straight from Jira, so the requirements weren't copied by hand.
4. **Guided feature development.** The `/feature-dev` plugin workflow structured each ticket into phases:
   - **Discovery:** what the ticket asks for
   - **Codebase exploration:** what already exists
   - **Clarifying questions:** decisions like score format, history scope, and failure behaviour went back to the developer instead of being guessed
   - **Architecture proposal:** approved by the developer before any code was written
   - **Implementation, verification, and summary**
5. **Verification before PR.** Claude Code ran the backend locally and tested every acceptance criterion and error path against real HTTP requests (including live Gemini calls), and built the frontend.
6. **Branches and pull requests.** Each ticket got a `feature/kan-N-…` branch, a focused commit, and a PR opened with the GitHub CLI. The PR described what changed and how it was tested. The developer reviewed and merged every PR. The Jira ticket was then moved to *In Review* through MCP.
7. **This README.** The screenshots were captured by Claude Code driving a headless Chrome against a throwaway demo database with made-up data.

### Claude Code features used

| Feature | How it was used |
|---|---|
| `AGENTS.md` project instructions | Conventions applied to every change automatically |
| MCP (Atlassian) | Read Jira tickets and change their status from the terminal |
| Plugins and skills (`/feature-dev`) | Phase-by-phase workflow with explicit approval points |
| Interactive questions | Underspecified requirements turned into multiple-choice decisions for the developer |
| Sandboxed shell and auto mode | Commands ran in an OS-level sandbox. Network access, local servers, and secrets like `.env` stayed off-limits unless explicitly needed |
| Git and GitHub CLI | Branching, commits with co-author attribution, and opening PRs |

### What the developer owned

Claude Code wrote the code, but the developer:
- set the requirements (Jira)
- answered every design question
- approved each plan before implementation
- supplied the API key
- reviewed and merged every pull request

Commits written with Claude carry a `Co-Authored-By: Claude` trailer, so the AI's contributions are visible in the git history.

---

## Known limitations and next steps

- **SDK deprecation:** `google-generativeai` is no longer maintained; migrate to the `google-genai` package.
- **No `.env.example`:** add `backend/.env.example` so new contributors can copy it.
- **No automated tests:** add pytest tests for `file_parser`, `database`, and the routes, using `DATABASE_PATH` with a temporary file and a mocked Gemini client.
- **Scanned PDFs:** these have no text layer; OCR support (e.g. Tesseract) would cover them.
- **Job description upload:** the job description can only be pasted; uploading it as a file isn't supported yet.
- **History management:** no delete, search, or pagination beyond the newest 50.
- **Styling:** the UI uses minimal inline styles; a proper design system would improve the look.
- **Single-user and local:** there's no authentication, and it isn't meant to be exposed publicly.
