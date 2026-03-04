import React from 'react'

/**
 * Full-page loading overlay shown during analysis.
 *
 * Props:
 *   progress (number 0-100) – upload progress percentage.
 *   message  (string)       – status message to display.
 */
export default function LoadingSpinner({ progress = 0, message = 'Analysing…' }) {
  return (
    <div className="fixed inset-0 bg-slate-950/90 backdrop-blur-sm z-50
                    flex flex-col items-center justify-center gap-6">
      {/* Animated rings */}
      <div className="relative w-24 h-24">
        <div className="absolute inset-0 rounded-full border-4 border-slate-700" />
        <div
          className="absolute inset-0 rounded-full border-4 border-transparent
                     border-t-primary-500 animate-spin"
        />
        <div
          className="absolute inset-2 rounded-full border-4 border-transparent
                     border-t-primary-400 animate-spin"
          style={{ animationDuration: '1.5s', animationDirection: 'reverse' }}
        />
        {/* Percentage in centre */}
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-primary-400 font-bold text-sm">{progress}%</span>
        </div>
      </div>

      {/* Progress bar */}
      <div className="w-64 bg-slate-800 rounded-full h-1.5 overflow-hidden">
        <div
          className="h-full bg-gradient-to-r from-primary-600 to-primary-400 transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* Status message */}
      <p className="text-slate-300 font-medium text-sm">{message}</p>
      <p className="text-slate-500 text-xs">This may take a moment for videos…</p>
    </div>
  )
}
