export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

// Fetch a backend endpoint and return parsed JSON, throwing an Error with the backend's message on failure.
export async function apiRequest(path, options) {
  let res
  try {
    res = await fetch(`${API_BASE_URL}${path}`, options)
  } catch {
    throw new Error(`Could not reach the backend. Is it running on ${API_BASE_URL}?`)
  }
  const body = await res.json().catch(() => null)
  if (!res.ok) {
    throw new Error(formatDetail(body?.detail) ?? `Request failed with status ${res.status}`)
  }
  return body
}

// FastAPI returns a string for HTTPException, or a list of objects for validation errors.
function formatDetail(detail) {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((d) => d.msg).join('; ')
  return null
}
