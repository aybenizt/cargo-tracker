# Phase 3 REST API

Project selection: **Flask (Python)**

Project members:
- TODO: Name Surname (Student ID)
- TODO: Name Surname (Student ID)

## What this project does
A stateless REST API built on the Phase 2 cargo tracking logic. It exposes CRUD endpoints for cargo items and containers using JSON request/response bodies and avoids the attach/watch mechanisms. The Phase 2 classes (`CargoDirectory`, `CargoItem`, `Container`, `Tracker`) are reused directly.

## Repository contents
- `app.py` — Flask application with REST endpoints.
- `requirements.txt` — runtime dependency list (Flask only).
- `api_usage.md` — cURL walkthrough for the main endpoints.
- `postman_collection.json` — ready-to-import Postman collection covering the implemented API.
- `PHASE3.txt` — assignment description (provided).

## How to run
1. Create a virtual environment (optional but recommended).
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows PowerShell
   ```
2. Install dependencies.
   ```bash
   pip install -r phase3/requirements.txt
   ```
3. Start the API server from the repo root (default port 8000).
   ```bash
   python phase3/app.py
   ```
4. Use the cURL examples in `api_usage.md` or import `postman_collection.json` into Postman to exercise the endpoints.

## Notes
- Responses follow `{ "result": "success", "value": ... }` or `{ "result": "error", "reason": ... }`.
- All request/response bodies are JSON.
- Attach/watch or real-time notification features from Phase 2 are intentionally omitted to keep the API stateless.
