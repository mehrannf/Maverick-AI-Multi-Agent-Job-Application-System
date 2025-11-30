/**
 * API Error Handler Utility
 * Provides consistent error handling and user-friendly error messages
 */

export interface ApiError {
  message: string
  status?: number
  code?: string
  details?: any
}

/**
 * Parse API error response
 */
export async function parseApiError(response: Response): Promise<ApiError> {
  let errorMessage = 'An unexpected error occurred'
  let errorDetails: any = null

  try {
    const contentType = response.headers.get('content-type')
    if (contentType && contentType.includes('application/json')) {
      errorDetails = await response.json()
      errorMessage = errorDetails.detail || errorDetails.message || errorDetails.error || errorMessage
    } else {
      errorMessage = await response.text() || errorMessage
    }
  } catch (e) {
    // If parsing fails, use default message
    console.error('Error parsing API error response:', e)
  }

  return {
    message: errorMessage,
    status: response.status,
    code: errorDetails?.code,
    details: errorDetails,
  }
}

/**
 * Get user-friendly error message based on status code
 */
export function getUserFriendlyError(error: ApiError): string {
  // If we have a specific message from the API, use it
  if (error.message && error.message !== 'An unexpected error occurred') {
    return error.message
  }

  // Otherwise, provide user-friendly messages based on status code
  switch (error.status) {
    case 400:
      return 'Invalid request. Please check your input and try again.'
    case 401:
      return 'You are not authorized. Please log in and try again.'
    case 403:
      return 'You do not have permission to perform this action.'
    case 404:
      return 'The requested resource was not found.'
    case 409:
      return 'This resource already exists. Please try a different value.'
    case 422:
      return 'Validation failed. Please check your input.'
    case 429:
      return 'Too many requests. Please wait a moment and try again.'
    case 500:
      return 'Server error. Please try again later.'
    case 502:
      return 'Service temporarily unavailable. Please try again later.'
    case 503:
      return 'Service is currently unavailable. Please try again later.'
    default:
      if (error.status && error.status >= 500) {
        return 'Server error. Please try again later.'
      }
      if (error.status && error.status >= 400) {
        return 'Request failed. Please check your input and try again.'
      }
      return 'Network error. Please check your connection and try again.'
  }
}

/**
 * Handle API error with user feedback
 */
export async function handleApiError(
  error: unknown,
  options: {
    showToast?: (message: string) => void
    logError?: boolean
  } = {}
): Promise<string> {
  const { showToast, logError = true } = options

  let errorMessage = 'An unexpected error occurred'

  if (logError) {
    console.error('API Error:', error)
  }

  if (error instanceof Response) {
    const apiError = await parseApiError(error)
    errorMessage = getUserFriendlyError(apiError)
  } else if (error instanceof Error) {
    errorMessage = error.message || 'An unexpected error occurred'
    
    // Handle network errors
    if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
      errorMessage = 'Network error. Please check your internet connection and try again.'
    }
  } else if (typeof error === 'string') {
    errorMessage = error
  }

  if (showToast) {
    showToast(errorMessage)
  }

  return errorMessage
}

/**
 * Safe API request wrapper with error handling
 */
export async function safeApiRequest<T>(
  request: () => Promise<Response>,
  options: {
    showToast?: (message: string) => void
    logError?: boolean
  } = {}
): Promise<{ data?: T; error?: string }> {
  try {
    const response = await request()

    if (!response.ok) {
      const errorMessage = await handleApiError(response, options)
      return { error: errorMessage }
    }

    const data = await response.json()
    return { data }
  } catch (error) {
    const errorMessage = await handleApiError(error, options)
    return { error: errorMessage }
  }
}

/**
 * Check if error is a network error
 */
export function isNetworkError(error: unknown): boolean {
  if (error instanceof Error) {
    return (
      error.message.includes('Failed to fetch') ||
      error.message.includes('NetworkError') ||
      error.message.includes('Network request failed')
    )
  }
  return false
}

/**
 * Check if error is a timeout error
 */
export function isTimeoutError(error: unknown): boolean {
  if (error instanceof Error) {
    return error.message.includes('timeout') || error.message.includes('Timeout')
  }
  return false
}

