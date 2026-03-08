# HealthAssistance

A healthcare voice AI assistant for a medical office. It processes call recordings, runs compliance checks, schedules callbacks, and uses a LiveKit-based voice agent to remind patients about appointments and collect consent.

## Features

- **Recording & compliance**: Ingest call recordings, validate against do-not-call and callback timing policies, then store results and schedule follow-up.
- **Voice agent**: LiveKit agent with Deepgram STT, Groq LLM, and Cartesia TTS. Greets patients, uses DB context (patient, recording, job), and can confirm or update appointments via tools.
- **Scheduling**: Celery + Redis to schedule calls; optional local browser test that opens the voice test page for a patient.
- **Browser voice test**: FastAPI app to get LiveKit tokens and join a room from the browser for local testing.

## Requirements

- Python 3.10+
- Redis (for Celery)
- LiveKit Cloud (or self-hosted) for the voice agent
- API keys: Groq, Deepgram, LiveKit

## Setup

1. **Clone and create a virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment variables**

   Create a `.env` in the project root with:

   - `LIVEKIT_URL` – LiveKit WebSocket URL (e.g. `wss://your-project.livekit.cloud`)
   - `LIVEKIT_API_KEY` – LiveKit API key
   - `LIVEKIT_API_SECRET` – LiveKit API secret
   - `GROQ_API_KEY` – Groq API key (for LLM)
   - `DEEPGRAM_API_KEY` – Deepgram API key (for STT)
   - Optional: `LOCAL_BROWSER_TEST=1`, `BROWSER_TEST_BASE_URL=http://localhost:8000` for Celery to open the browser when scheduling a call

3. **Database**

   SQLite is used by default (`database.db`). Tables are created when the voice agent or DB code runs:

   ```bash
   python -m src.database
   ```

   Optionally add test data (see `populate_db_with_test_data()` in `src/database.py`).

4. **Redis**

   Start Redis locally (e.g. `redis-server`) for Celery.

## Running

- **Voice agent (LiveKit worker)**

  ```bash
  python -m src.voice_agent.voice_agent
  ```

  Use the same LiveKit URL/keys in your LiveKit Cloud project so the agent registers and gets dispatched.

- **Browser voice test**

  ```bash
  uvicorn src.voice_agent.browser_app:app --reload
  ```

  Open http://localhost:8000, get a token (or use `/api/token/patient/{patient_id}` for patient context), and join the room to talk to the agent.

- **Celery worker**

  ```bash
  celery -A src.scheduling.celery_app worker --loglevel=info
  ```

- **End-to-end flow**

  Run `python -m src.main` to process a recording (configure path in `run_flow()`), run compliance, persist to DB, and schedule a call via Celery. With `LOCAL_BROWSER_TEST=1`, the scheduled task will open the browser voice test page for that patient.

## Project layout

```
src/
  voice_agent/          # LiveKit agent, browser app, token utils
  scheduling/           # Celery app and schedule_call task
  model/                # Domain models, SQLAlchemy models, compliance builder
  compilance/           # Compliance checks (do-not-call, callback timings)
  database.py           # SQLite engine, session, init_db, test data helpers
  main.py               # Recording → compliance → DB → schedule_call flow
```

## License

Private / unlicensed unless stated otherwise.
