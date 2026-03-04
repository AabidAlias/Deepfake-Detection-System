import React, { useState } from 'react'

const SEVERITY_STYLES = {
  high: {
    bg: 'bg-danger-500/10',
    border: 'border-danger-500/30',
    badge: 'bg-danger-500/20 text-danger-400',
    icon: 'text-danger-400',
  },
  medium: {
    bg: 'bg-amber-500/10',
    border: 'border-amber-500/30',
    badge: 'bg-amber-500/20 text-amber-400',
    icon: 'text-amber-400',
  },
  low: {
    bg: 'bg-primary-500/10',
    border: 'border-primary-500/30',
    badge: 'bg-primary-500/20 text-primary-400',
    icon: 'text-primary-400',
  },
}

/**
 * "Why It Might Be Fake" panel.
 *
 * Props:
 *   explanationText  (string)        – narrative explanation paragraph.
 *   explanationItems (array)         – list of { rule, description, severity }.
 *   prediction       (string)        – "FAKE" | "REAL"
 */
export default function ExplanationPanel({ explanationText, explanationItems, prediction }) {
  const [expanded, setExpanded] = useState(null)
  const isFake = prediction === 'FAKE'

  return (
    <div className="space-y-4">
      {/* Narrative explanation */}
      <div className="card">
        <h3 className="text-slate-200 font-semibold mb-3 flex items-center gap-2">
          <svg className="w-5 h-5 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          AI Explanation
        </h3>
        <p className="text-slate-300 text-sm leading-relaxed">{explanationText}</p>
      </div>

      {/* Rule-based indicators (only shown when FAKE) */}
      {isFake && explanationItems && explanationItems.length > 0 && (
        <div className="card">
          <h3 className="text-slate-200 font-semibold mb-4 flex items-center gap-2">
            <svg className="w-5 h-5 text-danger-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Why It Might Be Fake
          </h3>

          <div className="space-y-2">
            {explanationItems.map((item, idx) => {
              const styles = SEVERITY_STYLES[item.severity] || SEVERITY_STYLES.medium
              const isOpen = expanded === idx

              return (
                <div
                  key={idx}
                  className={`rounded-xl border transition-all duration-200
                    ${styles.bg} ${styles.border}`}
                >
                  {/* Accordion header */}
                  <button
                    onClick={() => setExpanded(isOpen ? null : idx)}
                    className="w-full flex items-center justify-between px-4 py-3 text-left"
                  >
                    <div className="flex items-center gap-3">
                      {/* Severity dot */}
                      <span className={`w-2 h-2 rounded-full flex-shrink-0 ${styles.icon.replace('text', 'bg')}`} />
                      <span className="text-sm font-medium text-slate-200">{item.rule}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${styles.badge}`}>
                        {item.severity}
                      </span>
                      <svg
                        className={`w-4 h-4 text-slate-400 transition-transform ${isOpen ? 'rotate-180' : ''}`}
                        fill="none" viewBox="0 0 24 24" stroke="currentColor"
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                      </svg>
                    </div>
                  </button>

                  {/* Accordion body */}
                  {isOpen && (
                    <div className="px-4 pb-4">
                      <p className="text-slate-400 text-sm leading-relaxed">{item.description}</p>
                    </div>
                  )}
                </div>
              )
            })}
          </div>

          <p className="text-slate-500 text-xs mt-4 italic">
            ⚠️ These indicators are based on known deepfake patterns and heuristic rules.
            Always verify media through multiple sources before drawing conclusions.
          </p>
        </div>
      )}
    </div>
  )
}
