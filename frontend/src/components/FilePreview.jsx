import React from 'react'

/**
 * Shows a preview of the selected file before analysis.
 *
 * Props:
 *   file       (File)   – the selected File object.
 *   previewUrl (string) – object URL for preview.
 *   onClear    ()       – callback to remove the file.
 */
export default function FilePreview({ file, previewUrl, onClear }) {
  if (!file) return null

  const isVideo = file.type.startsWith('video/')
  const sizeStr = file.size > 1_000_000
    ? `${(file.size / 1_000_000).toFixed(1)} MB`
    : `${(file.size / 1_000).toFixed(0)} KB`

  return (
    <div className="rounded-2xl border border-slate-700 bg-slate-900 overflow-hidden">
      {/* Media preview */}
      <div className="relative bg-slate-800 flex items-center justify-center min-h-[160px] max-h-[300px] overflow-hidden">
        {isVideo ? (
          <video
            src={previewUrl}
            className="max-w-full max-h-[300px] object-contain"
            controls
            muted
          />
        ) : (
          <img
            src={previewUrl}
            alt="Preview"
            className="max-w-full max-h-[300px] object-contain"
          />
        )}
      </div>

      {/* File info row */}
      <div className="flex items-center justify-between px-4 py-3">
        <div className="flex items-center gap-3 min-w-0">
          <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0
            ${isVideo ? 'bg-purple-500/20' : 'bg-primary-500/20'}`}>
            {isVideo ? (
              <svg className="w-4 h-4 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M15 10l4.553-2.069A1 1 0 0121 8.82v6.361a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
            ) : (
              <svg className="w-4 h-4 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01" />
              </svg>
            )}
          </div>
          <div className="min-w-0">
            <p className="text-slate-200 text-sm font-medium truncate">{file.name}</p>
            <p className="text-slate-500 text-xs">{sizeStr} · {file.type}</p>
          </div>
        </div>

        {/* Remove button */}
        <button
          onClick={onClear}
          className="text-slate-500 hover:text-danger-400 transition-colors ml-2 flex-shrink-0"
          title="Remove file"
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>
  )
}
