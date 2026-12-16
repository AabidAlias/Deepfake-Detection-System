/**
 * API service – wraps all calls to the FastAPI backend.
 *
 * ========================
 * 🔴 CHANGE THIS
 * ========================
 * Set VITE_API_BASE_URL in your .env file to point to your backend.
 * During development the Vite proxy handles /api/* automatically.
 */

import axios from 'axios'

// Base URL: falls back to empty string so Vite proxy handles it in dev
const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

const apiClient = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  timeout: 120_000, // 2 min timeout for large videos
})

// Response interceptor – standardise error shape
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error?.response?.data?.detail ||
      error?.message ||
      'An unexpected error occurred. Please try again.'
    return Promise.reject(new Error(message))
  },
)

/**
 * Upload a file (image or video) for deepfake analysis.
 *
 * @param {File} file - The file to upload.
 * @param {Function} onProgress - Optional progress callback (0-100).
 * @returns {Promise<DetectionResult>}
 */
export async function detectDeepfake(file, onProgress) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await apiClient.post('/detect', formData, {
    // Do not set Content-Type manually. The browser adds the required
    // multipart boundary when it serialises FormData.
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded / e.total) * 100))
      }
    },
  })

  return response.data
}

export default apiClient
