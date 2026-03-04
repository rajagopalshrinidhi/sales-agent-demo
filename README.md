# Sales Agent Demo

A full-stack app that analyzes sales call transcripts with Anthropic Claude, extracts structured deal data, stores it in Supabase Postgres, and lets you view, edit, and delete deals in a dark-themed React UI.

## Architecture

- **Backend**: Python 3.10+, FastAPI, Anthropic Messages API (tool-calling), Supabase Python client.
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS.
- **Flow**: User pastes a transcript → backend calls Claude with a structured tool schema → extracted deal is upserted into Supabase (idempotent by transcript fingerprint) → frontend shows deal cards with edit/delete.

## Backend setup

### 1. Virtual environment and dependencies

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment variables

Copy `.env.example` to `.env` and set:

- `ANTHROPIC_API_KEY` – from [Anthropic Console](https://console.anthropic.com/) (API keys).
- `ANTHROPIC_MODEL` – optional; defaults to `claude-haiku-4-5`.
- `SUPABASE_PROJECT_ID` – from Supabase: Project Settings → General → Reference ID.
- `SUPABASE_API_KEY` – from Supabase: Project Settings → API (use **service_role** for server-side).

Backend loads `.env` from the **project root** when you run uvicorn from there.

### 3. Supabase: create `deals` table

In the Supabase SQL Editor, run:

```sql
-- Create table (run once)
CREATE TABLE IF NOT EXISTS deals (
  id BIGSERIAL PRIMARY KEY,
  customer_id TEXT,
  contact_name TEXT,
  contact_title TEXT,
  company_name TEXT,
  deal_stage TEXT CHECK (deal_stage IN (
    'prospecting', 'discovery', 'demo', 'proposal',
    'negotiation', 'closed_won', 'closed_lost'
  )),
  deal_amount NUMERIC,
  currency TEXT,
  client_concerns TEXT[] DEFAULT '{}',
  action_items TEXT[] DEFAULT '{}',
  sentiment TEXT CHECK (sentiment IN ('positive', 'neutral', 'negative')),
  next_meeting_date DATE,
  transcript TEXT,
  fingerprint TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ DEFAULT timezone('utc', now())
);

-- Optional: ensure columns exist (for existing tables)
ALTER TABLE deals ADD COLUMN IF NOT EXISTS customer_id TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS contact_name TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS contact_title TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS company_name TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS deal_stage TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS deal_amount NUMERIC;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS currency TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS client_concerns TEXT[];
ALTER TABLE deals ADD COLUMN IF NOT EXISTS action_items TEXT[];
ALTER TABLE deals ADD COLUMN IF NOT EXISTS sentiment TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS next_meeting_date DATE;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS transcript TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS fingerprint TEXT;
ALTER TABLE deals ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ;
```

Supabase URL is `https://<SUPABASE_PROJECT_ID>.supabase.co`.

### 4. Run the backend

From the project root (with `.venv` activated):

```bash
uvicorn backend.main:app --reload --port 8000
```

API: `http://localhost:8000` (docs at `http://localhost:8000/docs`).

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. The app talks to the backend at `http://localhost:8000` (CORS is configured for `http://localhost:5173`).

## Testing

### Backend

From the project root with the venv activated:

```bash
pytest
# or with coverage
pytest --cov=backend --cov-report=term-missing --cov-fail-under=99
```

Tests mock Anthropic and Supabase; no real API keys needed for tests.

### Frontend

From `frontend/`:

```bash
npm run test
npm run test:coverage
```

## Design notes

- **Idempotency**: Re-analyzing the same transcript (identical text) overwrites the same row via a SHA-256 `fingerprint` unique constraint, so duplicates are avoided.
- **Arrays**: `client_concerns` and `action_items` are stored as Postgres `TEXT[]` and edited as newline-separated text in the UI.
- **Supabase key**: The backend uses the **service role** key (or a dedicated server key) so it can bypass RLS; keep it server-side only.

## Project layout

- `backend/` – FastAPI app (`main.py`), agent (`agent.py`), database layer (`database.py`), settings (`settings.py`), `.env.example`.
- `frontend/` – Vite + React + TypeScript + Tailwind; `src/api.ts`, `src/types.ts`, `src/components/` (DealCard, Modal, Toast, EditDealForm), `src/contexts/ToastContext.tsx`.
- Root: `requirements.txt`, `README.md`, `.env.example`, `.gitignore`, `pytest.ini`.
