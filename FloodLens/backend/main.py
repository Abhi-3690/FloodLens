from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import uuid4
import sqlite3

from ai.src.inference import predict_image

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import get_connection, init_db
from .schemas import ReportOut

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="FloodLens API", description="Community-powered road waterlogging reports.", version="0.1.0")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND_DIR / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "FloodLens API", "version": "0.1.0"}

def row_to_report(row: sqlite3.Row):
    return {
        "id": row["id"], "latitude": row["latitude"], "longitude": row["longitude"],
        "severity": row["severity"], "description": row["description"],
        "image_url": f"/uploads/{row['image_filename']}" if row["image_filename"] else None,
        "status": row["status"], "created_at": row["created_at"],
    }

@app.get("/api/reports", response_model=list[ReportOut])
def list_reports():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM reports ORDER BY created_at DESC LIMIT 500").fetchall()
    return [row_to_report(row) for row in rows]

@app.post("/api/reports", response_model=ReportOut, status_code=201)
async def create_report(
    latitude: float = Form(...), longitude: float = Form(...),
    severity: str = Form(...), description: str = Form(""),
    image: Optional[UploadFile] = File(None),
):
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise HTTPException(status_code=422, detail="Invalid GPS coordinates.")
    if severity not in {"low", "moderate", "high", "critical"}:
        raise HTTPException(status_code=422, detail="Invalid severity.")
    if len(description) > 500:
        raise HTTPException(status_code=422, detail="Description must be 500 characters or fewer.")

    image_filename = None
    if image and image.filename:
        allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
        if image.content_type not in allowed:
            raise HTTPException(status_code=415, detail="Upload JPG, PNG, or WEBP images only.")
        content = await image.read()
        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Image must be 5 MB or smaller.")
        image_filename = f"{uuid4().hex}{allowed[image.content_type]}"
        (UPLOAD_DIR / image_filename).write_bytes(content)

    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO reports (latitude, longitude, severity, description, image_filename, status, created_at) VALUES (?, ?, ?, ?, ?, 'unverified', ?)",
            (latitude, longitude, severity, description.strip(), image_filename, created_at),
        )
        report_id = cursor.lastrowid
        conn.commit()
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    return row_to_report(row)

@app.patch("/api/reports/{report_id}/status")
def update_report_status(report_id: int, status: str = Form(...)):
    if status not in {"unverified", "confirmed", "cleared"}:
        raise HTTPException(status_code=422, detail="Invalid report status.")
    with get_connection() as conn:
        cursor = conn.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Report not found.")
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    return row_to_report(row)


@app.post("/api/ai/predict")
async def predict_waterlogging(image: UploadFile = File(...)):
    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPG, PNG, or WEBP image."
        )

    content = await image.read(5 * 1024 * 1024 + 1)

    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image must be 5 MB or smaller."
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    try:
        result = predict_image(content)
    except ValueError as exc:
        raise HTTPException(status_code=415, detail=str(exc))

    return result
