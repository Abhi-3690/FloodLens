# FloodLens

AI-assisted community reporting for waterlogged roads.

## MVP status
This first prototype supports manual road-hazard reports, optional photo evidence, browser GPS, SQLite storage, and an interactive map. It does **not** yet include a trained AI model or production-grade route avoidance. Do not rely on it for emergency navigation.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

## Stack
Python, FastAPI, SQLite, HTML/CSS/JavaScript, Leaflet, OpenStreetMap.

## API
- `GET /api/health`
- `GET /api/reports`
- `POST /api/reports` (multipart form: latitude, longitude, severity, description, optional image)
- `PATCH /api/reports/{id}/status` (multipart form: status)

## Safety and privacy
Never enter a flooded road to capture evidence. Obtain consent before collecting or sharing location or images. Reports may be inaccurate or stale; verify conditions locally.
