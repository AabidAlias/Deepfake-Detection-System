import React, { useState } from 'react'

/**
 * Displays the Grad-CAM heatmap overlay returned from the backend.
 *
 * Props:
 *   heatmapBase64 (string) – data URI (data:image/png;base64,...)
 *   originalUrl   (string) – object URL of the uploaded file (for comparison)
 *   mediaType     (string) – "image" | "video"
 */
export default function HeatmapPanel({ heatmapBase64, originalUrl, mediaType }) {
  const [showOriginal, setShowOriginal] = useState(false)

  if (!heatmapBase64) {
    return (
      <div className="card">
        <h3 className="text-slate-200 font-semibold mb-4 flex items-center gap-2">
          <HeatmapIcon />
          Grad-CAM Heatmap
        </h3>
        <div className="flex items-center justify-center h-40 rounded-xl bg-slate-800/50 text-slate-500 text-sm">
          Heatmap unavailable
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-slate-200 font-semibold flex items-center gap-2">
          <HeatmapIcon />
          Grad-CAM Heatmap
        </h3>
        {/* Toggle between heatmap and original */}
        {originalUrl && mediaType === 'image' && (
          <button
            onClick={() => setShowOriginal((v) => !v)}
            className="text-xs text-primary-400 hover:text-primary-300 underline transition-colors"
          >
            {showOriginal ? 'Show Heatmap' : 'Show Original'}
          </button>
        )}
      </div>

      <div className="relative rounded-xl overflow-hidden bg-slate-800">
        {showOriginal && originalUrl ? (
          <img
            src={originalUrl}
            alt="Original upload"
            className="w-full object-contain max-h-80"
          />
        ) : (
          <img
            src={heatmapBase64}
            alt="Grad-CAM heatmap overlay"
            className="w-full object-contain max-h-80"
          />
        )}
      </div>

      <p className="text-slate-400 text-xs mt-3 leading-relaxed">
        <span className="font-medium text-slate-300">Reading the heatmap: </span>
        Red/warm regions indicate areas that most influenced the model's{' '}
        {mediaType === 'video' ? 'highest-confidence' : ''} prediction.
        These typically correspond to facial boundaries, eye regions, and skin texture anomalies.
      </p>
    </div>
  )
}

function HeatmapIcon() {
  return (
    <svg className="w-5 h-5 text-orange-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
        d="M17.657 18.657A8 8 0 016.343 7.343S7 9 9 10c0-2 .5-5 2.986-7C14 5 16.09 5.777 17.656 7.343A7.975 7.975 0 0120 13a7.975 7.975 0 01-2.343 5.657z" />
    </svg>
  )
}
