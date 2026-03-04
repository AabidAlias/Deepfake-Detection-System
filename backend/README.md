# Backend – Deepfake Detection API

FastAPI + PyTorch backend for deepfake detection.

## Setup

```bash
# Install system dependency
sudo apt-get install libmagic1   # Ubuntu/Debian
brew install libmagic             # macOS

# Python environment
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# ========================
# 🔴 CHANGE THIS
# ========================
# Edit .env: set MODEL_PATH to your model.pth location

# Run
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/detect` | Analyse image or video |
| GET | `/api/docs` | Swagger UI |
| GET | `/api/redoc` | ReDoc UI |

## Detection Endpoint

```
POST /api/v1/detect
Content-Type: multipart/form-data

file: <image or video file>
```

Response:
```json
{
  "prediction": "FAKE",
  "confidence": 0.92,
  "confidence_real": 0.08,
  "media_type": "image",
  "frame_results": [
    { "frame_index": 0, "confidence_fake": 0.92, "confidence_real": 0.08 }
  ],
  "heatmap_base64": "data:image/png;base64,...",
  "explanation_text": "The model predicts...",
  "explanation_items": [
    { "rule": "High Fake Probability", "description": "...", "severity": "high" }
  ]
}
```
