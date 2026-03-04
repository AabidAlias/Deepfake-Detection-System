import React from 'react'

/**
 * Top navigation bar.
 * Shows a "New Analysis" button when results are active.
 */
export default function Navbar({ onReset }) {
  return (
    <nav className="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Logo + title */}
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
            <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
          </div>
          <span className="font-bold text-lg text-white tracking-tight">
            DeepfakeDetect
          </span>
          <span className="hidden sm:block text-slate-500 text-sm">
            · AI Misinformation Warning System
          </span>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-3">
          {onReset && (
            <button
              onClick={onReset}
              className="btn-primary text-sm px-4 py-2"
            >
              ＋ New Analysis
            </button>
          )}
        </div>
      </div>
    </nav>
  )
}
