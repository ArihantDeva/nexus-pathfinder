# Nexus-SCM Pathfinder

Deterministic hackathon MVP for a supply-chain crisis response dashboard. The app simulates a Suez Canal disruption, streams mock agent activity, chooses a replacement supplier and reroute, generates a Bill of Lading PDF, and lets an operator approve execution.

## Stack

- Backend: FastAPI, Pydantic v2, ReportLab, pytest
- Frontend: Next.js 14 App Router, TypeScript, Tailwind CSS, Playwright
- Runtime: Docker Compose with mock-only deterministic data

No secrets, auth, real RAG, Qdrant, LLM calls, Postgres, or production integrations are required.

## Run with Docker Compose

```bash
docker compose up --build
```

Open http://localhost:3000. The backend is available at http://localhost:8000 and exposes `/health` plus `/api/*` endpoints.

## Local development

Backend:

```bash
cd backend
python3 -m pip install -e .
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Optional environment values are shown in `.env.example`. Defaults use mock mode and `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`.

## Validation

```bash
python3 -m pytest backend/tests/test_simulation.py
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend run test:e2e
```

The Playwright smoke test expects the frontend on port 3000 and backend on port 8000. Start both services first, or run them through Docker Compose.

## Demo flow

1. Open the dashboard.
2. Click `Simulate Suez Collapse`.
3. Watch the route map, Suez hazard, token routing decisions, and agent console update.
4. Review the mitigation blueprint for supplier `SUP-MY-017` and the Cape of Good Hope route.
5. Click `Download Manifest` for the generated PDF.
6. Click `Approve & Execute` to mark execution approved.
