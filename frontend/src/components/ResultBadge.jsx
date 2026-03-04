import React from 'react'

/**
 * Large prediction result badge (FAKE / REAL).
 */
export default function ResultBadge({ prediction, confidence }) {
  const isFake = prediction === 'FAKE'
  const pct = Math.round(confidence * 100)

  return (
    <div className={`rounded-2xl p-6 text-center border
      ${isFake
        ? 'bg-danger-500/10 border-danger-500/30'
        : 'bg-success-500/10 border-success-500/30'
      }`}>
      {/* Icon */}
      <div className={`mx-auto w-16 h-16 rounded-full flex items-center justify-center mb-4
        ${isFake ? 'bg-danger-500/20' : 'bg-success-500/20'}`}>
        {isFake ? (
          <svg className="w-8 h-8 text-danger-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        ) : (
          <svg className="w-8 h-8 text-success-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        )}
      </div>

      {/* Verdict */}
      <div className={isFake ? 'badge-fake mx-auto mb-2' : 'badge-real mx-auto mb-2'}>
        {prediction}
      </div>

      {/* Confidence */}
      <p className="text-slate-300 text-sm mt-3">
        {isFake
          ? `${pct}% probability of being a deepfake`
          : `${100 - pct}% probability of being authentic`}
      </p>

      {/* Confidence bar */}
      <div className="mt-4 bg-slate-800 rounded-full h-2 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-1000 ease-out
            ${isFake ? 'bg-danger-500' : 'bg-success-500'}`}
          style={{ width: isFake ? `${pct}%` : `${100 - pct}%` }}
        />
      </div>
      <div className="flex justify-between text-xs text-slate-500 mt-1">
        <span>Real</span>
        <span>Fake</span>
      </div>
    </div>
  )
}
