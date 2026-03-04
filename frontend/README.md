# Frontend – Deepfake Detection UI

React + Vite + Tailwind CSS frontend.

## Setup

```bash
npm install
cp .env.example .env
# ========================
# 🔴 CHANGE THIS
# ========================
# Edit .env: set VITE_API_BASE_URL if backend is not on localhost:8000

npm run dev        # Development: http://localhost:5173
npm run build      # Production build → dist/
npm run preview    # Preview production build
```

## Key Components

| Component | Description |
|---|---|
| `DropZone` | Drag-and-drop file upload with react-dropzone |
| `FilePreview` | Media preview before analysis |
| `ResultBadge` | REAL/FAKE verdict with confidence bar |
| `ConfidenceChart` | Per-frame chart.js bar chart |
| `HeatmapPanel` | Grad-CAM heatmap with original toggle |
| `ExplanationPanel` | Narrative + accordion rule-based reasons |

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `VITE_API_BASE_URL` | Production only | Backend URL e.g. `https://api.yourdomain.com` |
