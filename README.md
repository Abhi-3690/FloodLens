# FloodLens

**Community-powered waterlogging reports and mapping with experimental AI image classification.**

FloodLens is a web-based MVP that helps people submit and view community waterlogging reports. Reports include a location, severity, description, and optional photo. An experimental AI classifier labels uploaded images as **dry** or **flooded**.

> **Important:** FloodLens does not provide safe-route navigation, road-passability guarantees, flood-depth estimates, or emergency guidance. Community reports may be incomplete or outdated. Never enter floodwater to take a photo.

## Features

- Submit waterlogging reports with GPS coordinates, severity, description, and an optional image.
- View community reports on an interactive Leaflet/OpenStreetMap map.
- Track report status: unverified, confirmed, or cleared.
- Classify uploaded images as dry or flooded using an experimental AI model.
- FastAPI backend with SQLite persistence.

## Technology Stack

- **Backend:** Python, FastAPI, SQLite
- **Frontend:** HTML, CSS, JavaScript, Leaflet, OpenStreetMap
- **AI:** PyTorch, TorchVision, MobileNetV3-Large
- **Testing:** pytest

## Quick Start

The application source is inside the `FloodLens/` directory.

### 1. Clone the repository

```powershell
git clone https://github.com/Abhi-3690/FloodLens.git
cd FloodLens/FloodLens
```

### 2. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install a compatible PyTorch and TorchVision build using the official selector:

https://pytorch.org/get-started/locally/

Then install AI utility dependencies:

```powershell
python -m pip install -r ai/requirements-ai.txt
```

### 4. Run the application

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open:

- Application: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/health
- API documentation: http://127.0.0.1:8000/docs

If port 8000 is occupied, use another port.

### 5. Run tests

```powershell
python -m pytest -q
```

## AI Model

The experimental classifier uses MobileNetV3-Large and predicts one of two labels: `dry` or `flooded`.

Recorded validation accuracy: **95.15%** on 2,062 validation images, with 8,241 training images.

This is a dataset validation metric, not a measurement of real-world road-waterlogging accuracy. The dataset split has not been established as free of near-duplicate or location leakage. Raw model scores are not calibrated probabilities or safety scores.

The trained model and metadata are stored in `FloodLens/ai/models/`. The training dataset is not included in this repository.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Service health check |
| GET | `/api/reports` | Retrieve community reports |
| POST | `/api/reports` | Submit a report |
| PATCH | `/api/reports/{report_id}/status` | Update report status |
| POST | `/api/ai/predict` | Classify an uploaded image |

## Project Structure

```text
FloodLens/
├── backend/
├── frontend/
├── ai/
│   ├── models/
│   └── src/
├── tests/
├── requirements.txt
└── README.md
```

For detailed documentation, AI setup, dataset preparation, training, and inference instructions, see [FloodLens/README.md](FloodLens/README.md) and [FloodLens/ai/README.md](FloodLens/ai/README.md).

## Dataset Attribution

The model was trained using the Flood10K dataset hosted on Mendeley Data. The dataset is licensed under **CC BY-NC 4.0**. Attribution is required and non-commercial restrictions apply. Review the dataset licence before reuse or redistribution.

## Responsible Use

FloodLens is a community-awareness and experimentation prototype. Do not treat its classifier output or report map as confirmation that a road is safe or passable. Verify conditions through reliable local authorities and stay away from floodwater.

## License

No project-wide open-source licence is currently specified in this repository. Check the licences of individual dependencies and datasets before reuse.
