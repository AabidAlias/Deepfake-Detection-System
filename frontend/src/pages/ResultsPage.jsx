import React from 'react'
import ResultBadge from '../components/ResultBadge.jsx'
import ConfidenceChart from '../components/ConfidenceChart.jsx'
import HeatmapPanel from '../components/HeatmapPanel.jsx'
import ExplanationPanel from '../components/ExplanationPanel.jsx'

/**
 * ResultsPage – displays the full deepfake analysis report.
 *
 * Props:
 *   results    (DetectionResponse) – API response object.
 *   previewUrl (string)            – Object URL for original file preview.
 *   onReset    ()                  – navigate back to upload page.
 */
export default function ResultsPage({ results, previewUrl, onReset }) {
  const {
    prediction,
    confidence,
    confidence_real,
    media_type,
    frame_results,
    heatmap_base64,
    explanation_text,
    explanation_items,
  } = results

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-8">
      {/* Page title */}
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Analysis Report</h2>
          <p className="text-slate-400 text-sm mt-1">
            {media_type === 'video'
              ? `Video · ${frame_results.length} frames sampled`
              : 'Image · Single frame analysis'}
          </p>
        </div>
        <button onClick={onReset} className="btn-primary flex items-center gap-2">
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M7 16l-4-4m0 0l4-4m-4 4h18" />
          </svg>
          New Analysis
        </button>
      </div>

      {/* Main 2-column grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left column */}
        <div className="space-y-6">
          {/* Verdict badge */}
          <ResultBadge prediction={prediction} confidence={confidence} />

          {/* Heatmap */}
          <HeatmapPanel
            heatmapBase64={heatmap_base64}
            originalUrl={previewUrl}
            mediaType={media_type}
          />
        </div>

        {/* Right column */}
        <div className="space-y-6">
          {/* Confidence chart */}
          <ConfidenceChart frameResults={frame_results} />

          {/* Explanation */}
          <ExplanationPanel
            explanationText={explanation_text}
            explanationItems={explanation_items}
            prediction={prediction}
          />
        </div>
      </div>

      {/* Raw stats (collapsible) */}
      <RawStats frameResults={frame_results} confidence={confidence} confidenceReal={confidence_real} />

      {/* Warning footer */}
      <div className="rounded-xl bg-amber-500/10 border border-amber-500/20 px-5 py-4 flex gap-3">
        <svg className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
        </svg>
        <p className="text-amber-300 text-sm leading-relaxed">
          <span className="font-semibold">Important Disclaimer: </span>
          AI-based deepfake detection is not 100% accurate. False positives and negatives are possible,
          especially with high-quality deepfakes or heavily compressed media. This tool should be
          used as one of multiple verification methods and not as standalone evidence.
        </p>
      </div>
    </div>
  )
}


/** Collapsible raw statistics table */
function RawStats({ frameResults, confidence, confidenceReal }) {
  const [open, setOpen] = React.useState(false)

  return (
    <div className="card">
      <button
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between text-left"
      >
        <span className="text-slate-300 font-medium text-sm flex items-center gap-2">
          <svg className="w-4 h-4 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M4 6h16M4 10h16M4 14h16M4 18h16" />
          </svg>
          Raw Frame Data
        </span>
        <svg className={`w-4 h-4 text-slate-500 transition-transform ${open ? 'rotate-180' : ''}`}
          fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {open && (
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b border-slate-800">
                <th className="pb-2 text-slate-500 font-medium pr-8">Frame</th>
                <th className="pb-2 text-slate-500 font-medium pr-8">Fake %</th>
                <th className="pb-2 text-slate-500 font-medium">Real %</th>
              </tr>
            </thead>
            <tbody>
              {frameResults.map((fr) => (
                <tr key={fr.frame_index} className="border-b border-slate-800/50">
                  <td className="py-1.5 pr-8 text-slate-300">
                    {frameResults.length === 1 ? 'Image' : `Frame ${fr.frame_index + 1}`}
                  </td>
                  <td className={`py-1.5 pr-8 font-mono ${fr.confidence_fake >= 0.5 ? 'text-danger-400' : 'text-slate-400'}`}>
                    {(fr.confidence_fake * 100).toFixed(1)}%
                  </td>
                  <td className={`py-1.5 font-mono ${fr.confidence_real >= 0.5 ? 'text-success-400' : 'text-slate-400'}`}>
                    {(fr.confidence_real * 100).toFixed(1)}%
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr>
                <td className="pt-3 pr-8 text-slate-500 font-medium">Average</td>
                <td className={`pt-3 pr-8 font-mono font-medium ${confidence >= 0.5 ? 'text-danger-400' : 'text-slate-400'}`}>
                  {(confidence * 100).toFixed(1)}%
                </td>
                <td className={`pt-3 font-mono font-medium ${confidenceReal >= 0.5 ? 'text-success-400' : 'text-slate-400'}`}>
                  {(confidenceReal * 100).toFixed(1)}%
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      )}
    </div>
  )
}
