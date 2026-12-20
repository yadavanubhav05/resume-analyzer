const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export async function pingGemini() {
  const res = await fetch(`${API_BASE_URL}/api/ping-gemini`)
  const body = await res.json().catch(() => null)
  if (!res.ok) {
    throw new Error(body?.detail ?? `Request failed with status ${res.status}`)
  }
  return body
}
