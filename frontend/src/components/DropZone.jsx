import React, { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'

const ACCEPTED_TYPES = {
  'image/jpeg': ['.jpg', '.jpeg'],
  'image/png': ['.png'],
  'image/webp': ['.webp'],
  'video/mp4': ['.mp4'],
  'video/webm': ['.webm'],
  'video/quicktime': ['.mov'],
  'video/x-msvideo': ['.avi'],
}

const MAX_SIZE_BYTES = 100 * 1024 * 1024 // 100 MB

/**
 * Drag-and-drop file upload zone.
 *
 * Props:
 *   onFile(file, previewUrl) – called when a valid file is selected.
 */
export default function DropZone({ onFile, disabled }) {
  const [error, setError] = useState(null)

  const onDrop = useCallback(
    (accepted, rejected) => {
      setError(null)

      if (rejected.length > 0) {
        const reason = rejected[0].errors[0]?.message || 'Invalid file'
        setError(`File rejected: ${reason}`)
        return
      }

      if (accepted.length === 0) return

      const file = accepted[0]
      const previewUrl = URL.createObjectURL(file)
      onFile(file, previewUrl)
    },
    [onFile],
  )

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: MAX_SIZE_BYTES,
    maxFiles: 1,
    disabled,
  })

  const borderColor = isDragReject
    ? 'border-danger-500'
    : isDragActive
    ? 'border-primary-500'
    : 'border-slate-600 hover:border-slate-400'

  return (
    <div className="space-y-3">
      <div
        {...getRootProps()}
        className={`
          relative flex flex-col items-center justify-center gap-4
          rounded-2xl border-2 border-dashed transition-all duration-200 cursor-pointer
          p-10 text-center min-h-[220px]
          bg-slate-900/50 hover:bg-slate-900
          ${borderColor}
          ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        <input {...getInputProps()} />

        {/* Icon */}
        <div className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-colors
          ${isDragActive ? 'bg-primary-500/20' : 'bg-slate-800'}`}>
          {isDragActive ? (
            <svg className="w-8 h-8 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          ) : (
            <svg className="w-8 h-8 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          )}
        </div>

        {/* Text */}
        <div>
          {isDragActive ? (
            <p className="text-primary-400 font-semibold text-lg">Drop it here!</p>
          ) : (
            <>
              <p className="text-slate-200 font-semibold text-lg">
                Drag &amp; drop your file here
              </p>
              <p className="text-slate-400 mt-1">or click to browse</p>
            </>
          )}
        </div>

        {/* Accepted types */}
        <div className="flex flex-wrap justify-center gap-2 mt-2">
          {['JPG', 'PNG', 'WEBP', 'MP4', 'MOV', 'AVI', 'WEBM'].map((ext) => (
            <span key={ext} className="text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded">
              {ext}
            </span>
          ))}
        </div>
        <p className="text-slate-500 text-xs">Maximum file size: 100 MB</p>
      </div>

      {/* Error message */}
      {error && (
        <p className="text-danger-500 text-sm text-center flex items-center justify-center gap-1.5">
          <svg className="w-4 h-4 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
          </svg>
          {error}
        </p>
      )}
    </div>
  )
}
