// Comunicación con la API. La interfaz no calcula nada del protocolo: solo muestra eventos.
import { useCallback, useEffect, useRef, useState } from 'react'

const initial = { status: 'idle', error: null, runs: [], total: 0 }

function reduce(state, event) {
  if (event.type === 'loading') return { ...state, status: 'loading' }
  if (event.type === 'job_end') return { ...state, status: event.status, error: event.error ?? null }
  const runs = [...state.runs]
  if (event.type === 'run_start') {
    runs[event.run] = { ...event, eve: [], bob: [], bases: {}, stage: 'alice' }
    return { ...state, status: 'running', runs }
  }
  const run = { ...runs[event.run] }
  if (!run.type) return state
  if (event.type === 'message') run.message = event.message
  if (event.type === 'alice') run.alice = event
  if (event.type === 'bases') run.bases = { ...run.bases, [event.who]: event.bases }
  if (event.type === 'stage') run.stage = event.stage
  if (event.type === 'qubit') {
    const values = [...run[event.who]]
    values[event.i] = event.value
    run[event.who] = values
  }
  if (['sifting', 'evaluation', 'otp', 'communication'].includes(event.type)) {
    run[event.type] = event
    run.stage = event.type
  }
  if (event.type === 'run_end') {
    run.end = event
    run.stage = 'done'
  }
  runs[event.run] = run
  return { ...state, runs }
}

async function request(url, options) {
  const response = await fetch(url, options)
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = body?.detail
    const error = new Error(typeof detail === 'string' ? detail
      : Array.isArray(detail) ? detail.map((d) => `${d.loc?.at(-1)}: ${d.msg}`).join('; ')
      : `La API no responde (${response.status}). ¿Está arrancado el backend?`)
    error.status = response.status
    throw error
  }
  return body
}

export function useCatalog() {
  const [catalog, setCatalog] = useState(null)
  const [error, setError] = useState(null)
  useEffect(() => {
    // En el primer arranque la API tarda bastante más que Vite: se reintenta hasta que responda.
    let timer
    let active = true
    const load = () =>
      request('/api/backends')
        .then((data) => {
          if (!active) return
          setError(null)
          setCatalog(data)
        })
        .catch((e) => {
          if (!active) return
          setError(`${e.message} Reintentando…`)
          timer = setTimeout(load, 2000)
        })
    load()
    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [])
  return { catalog, error }
}

export function useSimulation() {
  const [state, setState] = useState(initial)
  const source = useRef(null)
  const jobId = useRef(null)

  const start = useCallback(async (config) => {
    source.current?.close()
    setState({ ...initial, status: 'loading', total: config.densities.length * config.simulations })
    try {
      const { id } = await request('/api/simulations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config),
      })
      jobId.current = id
      const events = new EventSource(`/api/simulations/${id}/events`)
      source.current = events
      events.onmessage = (message) => {
        const event = JSON.parse(message.data)
        if (event.type === 'job_end') events.close()
        setState((current) => reduce(current, event))
      }
      events.onerror = () => {
        // EventSource reintenta solo; CLOSED significa que ya no lo hará.
        if (events.readyState === EventSource.CLOSED) {
          setState((current) => ({ ...current, status: 'failed', error: 'Se perdió la conexión con la API.' }))
        }
      }
    } catch (error) {
      setState({ ...initial, status: 'failed', error: error.message })
    }
  }, [])

  const cancel = useCallback(() => {
    if (jobId.current) request(`/api/simulations/${jobId.current}`, { method: 'DELETE' }).catch(() => {})
  }, [])

  useEffect(() => () => source.current?.close(), [])
  return { ...state, start, cancel }
}
