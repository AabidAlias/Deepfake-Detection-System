/**
 * useDetection – custom hook that manages the upload + detection lifecycle.
 */

import { useState, useCallback } from 'react'
import { detectDeepfake } from '../services/api.js'

const INITIAL_STATE = {
  loading: false,
  progress: 0,
  result: null,
  error: null,
}

export function useDetection() {
  const [state, setState] = useState(INITIAL_STATE)

  const analyse = useCallback(async (file) => {
    setState({ loading: true, progress: 0, result: null, error: null })

    try {
      const data = await detectDeepfake(file, (pct) =>
        setState((prev) => ({ ...prev, progress: pct })),
      )
      setState({ loading: false, progress: 100, result: data, error: null })
      return data
    } catch (err) {
      setState({ loading: false, progress: 0, result: null, error: err.message })
      return null
    }
  }, [])

  const reset = useCallback(() => {
    setState(INITIAL_STATE)
  }, [])

  return { ...state, analyse, reset }
}
