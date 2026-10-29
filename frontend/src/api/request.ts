const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  const token = localStorage.getItem('token')
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.error || body.message || `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export async function authenticatedImage(url: string): Promise<string> {
  const response = await fetch(url, { headers: { Authorization: `Bearer ${localStorage.getItem('token') || ''}` } })
  if (!response.ok) throw new Error('Image loading failed')
  return URL.createObjectURL(await response.blob())
}
