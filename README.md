# Cargo Tracking System

Project selection: **Flask (Python) & Web Frontend**

Project members:
- TODO: Name Surname (Student ID)
- TODO: Name Surname (Student ID)

## What this project does
This project is a comprehensive Cargo Tracking System featuring a layered architecture encompassing:
- **Core Domain Logic (Phase 2):** Object-oriented modeling of Cargo Items, Containers, and Trackers, providing local tracking and container management capabilities.
- **REST API (Phase 3):** A stateless API built with Flask, exposing CRUD endpoints for manipulating cargo and containers using JSON.
- **Web Frontend (Phase 4):** A user interface with real-time updates via SocketIO and role-based access control (Admin/Client).

## Repository contents
- `app.py` — Flask application, REST endpoints, and WebSocket event handlers.
- `cargo_item.py`, `container.py`, `tracker.py` — Core logistics and domain classes.
- `static/` & `templates/` — Web frontend assets and HTML views.
- `requirements.txt` — Python dependencies.
- `api_usage.md` & `code_explanation.md` — Technical documentation.
- `tests/` — Automated test suite.

## How to run
1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows PowerShell
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the server (default port 8000):
   ```bash
   python app.py
   ```
4. Access the web interface at `http://localhost:8000/`.

## Features
- **Real-Time Synchronisation:** Uses Flask-SocketIO to update the UI instantly across multiple tabs when item/container states change.
- **Role-Based Access:** Log in as "Admin" for full modification rights or "Client" for a read-only dashboard.
- **Comprehensive API:** Use cURL or Postman (provided collections) to interact with the system programmatically.
