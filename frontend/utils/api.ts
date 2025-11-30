// Client-side utility functions for API requests

export function getAuthToken(): string | null {
  if (typeof window === 'undefined') return null
  return localStorage.getItem('maverick_token')
}

export function getAuthHeaders(token?: string | null): Record<string, string> {
  const authToken = token || getAuthToken()
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  
  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`
  }
  
  return headers
}

export async function apiRequest(
  url: string,
  options: RequestInit = {},
  token?: string | null,
  showErrorToast?: (message: string) => void
): Promise<Response> {
  const headers = new Headers(options.headers)
  
  // Use provided token, or fallback to localStorage token
  const authToken = token || getAuthToken()
  if (authToken) {
    headers.set('Authorization', `Bearer ${authToken}`)
  }

  try {
    const response = await fetch(url, {
      ...options,
      headers,
    })

    if (!response.ok && showErrorToast) {
      const errorData = await response.json().catch(() => ({}))
      showErrorToast(errorData.detail || errorData.message || 'An error occurred')
    }

    return response
  } catch (error) {
    if (showErrorToast) {
      showErrorToast('Network error. Please check your connection.')
    }
    throw error
  }
}
