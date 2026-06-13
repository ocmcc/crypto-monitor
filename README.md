# Crypto Market Monitor

A starter monorepo for monitoring cryptocurrency market movement.

## Stack

- Backend: Python, FastAPI, asyncio
- Cache: Redis
- Database: PostgreSQL
- Frontend: Next.js, React, TypeScript
- Runtime: Docker Compose

## Project Layout

```text
backend/       FastAPI API, websocket stream, market service
frontend/      Next.js dashboard
infra/         PostgreSQL initialization
docker-compose.yml
.env.example
```

## Quick Start With Docker

```bash
cp .env.example .env
docker compose up --build
```

Then open:

- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health
- API docs: http://localhost:8000/docs

## Local Backend Development

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Local Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## Next Integration Steps

1. Replace the mock market feed in `backend/app/services/market_data.py` with exchange WebSocket adapters.
2. Persist selected ticks or candles into PostgreSQL.
3. Add alert rules and delivery integrations such as Telegram, Discord, email, or SMS.
4. Add authentication if this becomes more than a local personal dashboard.
