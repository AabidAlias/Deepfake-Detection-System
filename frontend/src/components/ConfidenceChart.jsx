import React, { useEffect, useRef } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'
import { Bar } from 'react-chartjs-2'

// Register required Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
)

/**
 * Confidence chart – shows per-frame fake/real probability as a grouped bar chart.
 *
 * Props:
 *   frameResults: Array<{ frame_index, confidence_fake, confidence_real }>
 */
export default function ConfidenceChart({ frameResults }) {
  if (!frameResults || frameResults.length === 0) return null

  const labels = frameResults.map((f) =>
    frameResults.length === 1 ? 'Image' : `Frame ${f.frame_index + 1}`,
  )

  const fakeData = frameResults.map((f) => +(f.confidence_fake * 100).toFixed(1))
  const realData = frameResults.map((f) => +(f.confidence_real * 100).toFixed(1))

  const data = {
    labels,
    datasets: [
      {
        label: 'Fake %',
        data: fakeData,
        backgroundColor: 'rgba(244, 63, 94, 0.7)',
        borderColor: 'rgba(244, 63, 94, 1)',
        borderWidth: 1,
        borderRadius: 4,
      },
      {
        label: 'Real %',
        data: realData,
        backgroundColor: 'rgba(34, 197, 94, 0.7)',
        borderColor: 'rgba(34, 197, 94, 1)',
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    plugins: {
      legend: {
        labels: {
          color: '#94a3b8',
          font: { size: 12 },
        },
      },
      title: {
        display: true,
        text: frameResults.length > 1 ? 'Per-Frame Confidence Scores' : 'Confidence Scores',
        color: '#e2e8f0',
        font: { size: 14, weight: '600' },
        padding: { bottom: 12 },
      },
      tooltip: {
        backgroundColor: '#1e293b',
        titleColor: '#e2e8f0',
        bodyColor: '#94a3b8',
        borderColor: '#334155',
        borderWidth: 1,
        callbacks: {
          label: (ctx) => ` ${ctx.dataset.label}: ${ctx.parsed.y.toFixed(1)}%`,
        },
      },
    },
    scales: {
      x: {
        ticks: { color: '#64748b', maxRotation: 45 },
        grid: { color: '#1e293b' },
      },
      y: {
        min: 0,
        max: 100,
        ticks: {
          color: '#64748b',
          callback: (v) => `${v}%`,
        },
        grid: { color: '#1e293b' },
      },
    },
  }

  return (
    <div className="card">
      <h3 className="text-slate-200 font-semibold mb-4 flex items-center gap-2">
        <svg className="w-5 h-5 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
        Confidence Graph
      </h3>
      <div style={{ height: Math.max(220, Math.min(frameResults.length * 20 + 100, 400)) }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  )
}
