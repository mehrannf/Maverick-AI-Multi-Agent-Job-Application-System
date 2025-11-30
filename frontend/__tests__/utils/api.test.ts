import { getAuthToken, getAuthHeaders, apiRequest } from '@/utils/api'

describe('API utilities', () => {
  beforeEach(() => {
    // Clear localStorage
    localStorage.clear()
    // Reset fetch mock
    global.fetch = jest.fn()
  })

  describe('getAuthToken', () => {
    it('returns token from localStorage', () => {
      localStorage.setItem('maverick_token', 'test-token-123')
      expect(getAuthToken()).toBe('test-token-123')
    })

    it('returns null when no token', () => {
      expect(getAuthToken()).toBeNull()
    })
  })

  describe('getAuthHeaders', () => {
    it('includes Authorization header when token exists', () => {
      localStorage.setItem('maverick_token', 'test-token-123')
      const headers = getAuthHeaders()
      expect(headers).toHaveProperty('Authorization', 'Bearer test-token-123')
      expect(headers).toHaveProperty('Content-Type', 'application/json')
    })

    it('does not include Authorization header when no token', () => {
      const headers = getAuthHeaders()
      expect(headers).not.toHaveProperty('Authorization')
      expect(headers).toHaveProperty('Content-Type', 'application/json')
    })
  })

  describe('apiRequest', () => {
    it('makes request with auth headers', async () => {
      localStorage.setItem('maverick_token', 'test-token-123')
      const mockResponse = { ok: true, json: jest.fn().mockResolvedValue({}) }
      global.fetch = jest.fn().mockResolvedValue(mockResponse)

      await apiRequest('http://localhost:8000/api/test')

      expect(global.fetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/test',
        expect.objectContaining({
          headers: expect.objectContaining({
            'Authorization': 'Bearer test-token-123',
            'Content-Type': 'application/json',
          }),
        })
      )
    })

    it('handles errors and shows toast', async () => {
      const mockShowErrorToast = jest.fn()
      const mockResponse = {
        ok: false,
        status: 500,
        json: jest.fn().mockResolvedValue({ detail: 'Server error' }),
      }
      global.fetch = jest.fn().mockResolvedValue(mockResponse)

      await expect(
        apiRequest('http://localhost:8000/api/test', {}, mockShowErrorToast)
      ).rejects.toThrow()

      expect(mockShowErrorToast).toHaveBeenCalledWith('Server error')
    })
  })
})

