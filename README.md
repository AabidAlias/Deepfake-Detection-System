# Deepfake Detection System — Local Setup (No Docker)

Upload an image or video → get a **REAL / FAKE** verdict, **Grad-CAM heatmap**, **confidence graph**, and rule-based explanations.

---

## Prerequisites

| Tool | Version | Download |
|---|---|---|
| Python | 3.11+ | https://python.org |
| Node.js | 20+ | https://nodejs.org |
| npm | 10+ | (comes with Node) |
| libmagic | any | see install steps below |

---

## Project Structure

```
deepfake-detection/
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   └── app/
│       ├── main.py            ← FastAPI entry point
│       ├── config.py          ← all settings (reads .env)
│       ├── routes/
│       │   └── detection.py   ← POST /api/v1/detect
│       ├── services/
│       │   ├── model_service.py      ← loads model.pth
│       │   └── detection_service.py  ← full pipeline
│       ├── models/
│       │   └── xception.py    ← XceptionNet architecture
│       ├── utils/
│       │   ├── gradcam.py     ← Grad-CAM heatmap
│       │   ├── video.py       ← frame extraction
│       │   ├── image.py       ← preprocessing
│       │   ├── validation.py  ← file type/size check
│       │   └── explanation.py ← rule-based explanations
│       └── schemas/
│           └── detection.py   ← request/response shapes
└── frontend/
    ├── package.json
    ├── vite.config.js         ← proxies /api/* to localhost:8000
    ├── tailwind.config.js
    └── src/
        ├── App.jsx
        ├── components/        ← DropZone, Chart, Heatmap, etc.
        ├── pages/             ← HomePage, ResultsPage
        ├── services/api.js    ← Axios client
        └── hooks/useDetection.js
```

---

## Step 1 — Install libmagic

**Ubuntu / Debian:**
```bash
sudo apt-get install libmagic1
```

**macOS:**
```bash
brew install libmagic
```

**Windows:**
Skip this step. Instead, open `backend/requirements.txt` and:
- Comment out:  `python-magic==0.4.27`
- Uncomment:    `python-magic-bin==0.4.14`

---

## Step 2 — Backend Setup

```bash
cd backend

#better hoga run this one 
.\.venv-fixed\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Create and activate virtual environment
python -m venv .venv

# Mac/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create your .env file
cp .env.example .env
```

Now edit `backend/.env` — the only required change:
```env
# ========================
# 🔴 CHANGE THIS
# ========================
MODEL_PATH=models/model.pth   # path to your trained weights file
```

Place your trained `model.pth` inside `backend/models/`:
```bash
mkdir -p backend/models
cp /path/to/your/model.pth backend/models/model.pth
```

> **No model yet?** The server will still start and run — it just uses random weights
> and predictions will be meaningless. See "Training the Model" below.

Start the backend:
```bash



uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Verify it's running:
- API: http://localhost:8000/health
- Swagger UI: http://localhost:8000/api/docs

---

## Step 3 — Frontend Setup

Open a **second terminal**:

```bash
cd frontend

npm install

npm run dev
```

Open your browser at **http://localhost:5173**

> The Vite dev server automatically proxies all `/api/*` requests to
> `http://localhost:8000` — no extra config needed.

---

## Step 4 — Test It

1. Go to http://localhost:5173
2. Drag and drop any face image or video
3. Click **Analyse for Deepfakes**
4. See the verdict, heatmap, chart, and explanation

---

## Training the Model on FaceForensics++

### 1. Get the dataset

FaceForensics++ requires manual access request:
```
https://github.com/ondyari/FaceForensics
```

After approval, download with their script:
```bash
python download_ff_data.py -d all -c c23 --server EU -t videos /path/to/dataset/
```

### 2. Extract frames

```python
import cv2, os

def extract_frames(video_path, out_dir, n=50):
    os.makedirs(out_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, total // n)
    i = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if i % step == 0:
            cv2.imwrite(f"{out_dir}/frame_{i:05d}.png", frame)
        i += 1
    cap.release()
```

### 3. Train

```python
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import transforms
from app.models.xception import build_model

# ========================
# 🔴 CHANGE THIS
# ========================
# Set these paths to your extracted frames:
REAL_DIR = "/path/to/FaceForensics++/original_sequences"
FAKE_DIR = "/path/to/FaceForensics++/manipulated_sequences"

model = build_model(num_classes=2)
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
criterion = nn.CrossEntropyLoss()

# ... build your Dataset, DataLoader, training loop ...

torch.save(model.state_dict(), "backend/models/model.pth")
```

### Recommended hyperparameters

| Setting | Value |
|---|---|
| Input size | 299 × 299 |
| Batch size | 32 |
| Epochs | 30 |
| Learning rate | 1e-4 |
| Optimizer | AdamW |
| Augmentation | RandomHorizontalFlip, ColorJitter |

---

## Replacing Model Weights

```bash
# Copy new weights
cp /path/to/new_model.pth backend/models/model.pth

# Restart the backend server (Ctrl+C then run again)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The model loader accepts:
- `torch.save(model.state_dict(), "model.pth")` — raw state dict
- Checkpoint dicts with key `"model_state_dict"` or `"state_dict"`

---

## Environment Variables (backend/.env)

| Variable | Default | Notes |
|---|---|---|
| `MODEL_PATH` | `models/model.pth` | 🔴 Set this |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Fine for local dev |
| `DEBUG` | `true` | Set false in production |
| `MAX_FILE_SIZE` | `104857600` | 100 MB |
| `VIDEO_FRAME_SAMPLE_COUNT` | `16` | Frames sampled per video |
| `FAKE_THRESHOLD` | `0.5` | Min confidence to label FAKE |
| `TEMP_DIR` | `/tmp/deepfake_uploads` | Windows: use `C:/Temp/...` |
| `LOG_LEVEL` | `INFO` | DEBUG for verbose output |

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'magic'`**
→ Run `sudo apt-get install libmagic1` (Linux) or `brew install libmagic` (macOS).
→ Windows: use `python-magic-bin` in requirements.txt (see Step 1).

**`Model weights file NOT FOUND`**
→ Check that `model.pth` exists at the path set in `MODEL_PATH` in `.env`.

**CORS error in browser**
→ Make sure `CORS_ORIGINS` in `.env` includes `http://localhost:5173`.

**Port already in use**
→ Change port: `uvicorn app.main:app --port 8001` and update `vite.config.js` proxy target to match.

**Video analysis is slow**
→ Reduce `VIDEO_FRAME_SAMPLE_COUNT` in `.env` (e.g. set to `8`).
