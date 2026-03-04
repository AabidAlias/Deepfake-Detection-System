import React, { useState } from 'react'
import DropZone from '../components/DropZone.jsx'
import FilePreview from '../components/FilePreview.jsx'
import LoadingSpinner from '../components/LoadingSpinner.jsx'
import { useDetection } from '../hooks/useDetection.js'

/**
 * HomePage – the upload and analysis initiation page.
 *
 * Props:
 *   onResults(data, previewUrl) – called when analysis succeeds.
 */
export default function HomePage({ onResults }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const { loading, progress, error, analyse } = useDetection()

  const handleFile = (file, url) => {
    setSelectedFile(file)
    setPreviewUrl(url)
  }

  const handleClear = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl)
    setSelectedFile(null)
    setPreviewUrl(null)
  }

  const handleAnalyse = async () => {
    if (!selectedFile) return
    const data = await analyse(selectedFile)
    if (data) {
      onResults(data, previewUrl)
    }
  }

  const getStatusMessage = () => {
    if (progress < 100) return `Uploading… ${progress}%`
    return 'Running AI analysis…'
  }

  return (
    <>
      {loading && <LoadingSpinner progress={progress} message={getStatusMessage()} />}

      <div className="max-w-2xl mx-auto px-4 py-12 space-y-8">
        {/* Hero */}
        <div className="text-center space-y-3">
          <div className="inline-flex items-center gap-2 bg-primary-500/10 border border-primary-500/20
                          text-primary-400 rounded-full px-4 py-1.5 text-sm font-medium">
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path d="M10 12a2 2 0 100-4 2 2 0 000 4z" />
              <path fillRule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clipRule="evenodd" />
            </svg>
       Powered by Fine-Tuned ResNet18 + Grad-CAM
          </div>

          <h1 className="text-4xl font-bold text-white">
            Deepfake Detection System
          </h1>
          <p className="text-slate-400 text-lg max-w-xl mx-auto">
          Upload an image or video to analyze it for synthetic manipulation.
For videos, frames are analyzed individually and aggregated to produce the final prediction.
          </p>
        </div>

        {/* Feature pills */}
        <div className="flex flex-wrap justify-center gap-3">
          {[
            { icon: '🔬', text: 'XceptionNet Model' },
            { icon: '🗺️', text: 'Grad-CAM Heatmap (Image Mode)' },
            { icon: '📊', text: 'Confidence Score' },
            { icon: '📝', text: 'Explainable AI' },
          ].map(({ icon, text }) => (
            <span key={text}
              className="flex items-center gap-1.5 bg-slate-800 text-slate-300 text-xs
                         px-3 py-1.5 rounded-full border border-slate-700">
              <span>{icon}</span>{text}
            </span>
          ))}
        </div>

        {/* Upload area */}
        <div className="card space-y-4">
          {selectedFile ? (
            <FilePreview
              file={selectedFile}
              previewUrl={previewUrl}
              onClear={handleClear}
            />
          ) : (
            <DropZone onFile={handleFile} disabled={loading} />
          )}

          {/* Error banner */}
          {error && (
            <div className="flex items-start gap-3 bg-danger-500/10 border border-danger-500/30
                            rounded-xl px-4 py-3 text-danger-400 text-sm">
              <svg className="w-5 h-5 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <div>
                <p className="font-medium">Analysis Error</p>
                <p className="text-danger-500 mt-0.5">{error}</p>
              </div>
            </div>
          )}

          {/* Analyse button */}
          {selectedFile && (
            <button
              onClick={handleAnalyse}
              disabled={loading}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Analysing…
                </>
              ) : (
                <>
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                      d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                  Analyse for Deepfakes
                </>
              )}
            </button>
          )}
        </div>

        {/* Disclaimer */}
        <p className="text-center text-slate-600 text-xs leading-relaxed">
          This tool is intended for research and awareness purposes only.
          No files are stored beyond the duration of analysis.
          Results should not be used as sole evidence in any legal or editorial decision.
        </p>
      </div>
    </>
  )
}
