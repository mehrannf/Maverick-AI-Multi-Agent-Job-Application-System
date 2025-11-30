/**
 * Message caching utility for performance optimization
 */

interface CachedMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

interface CachedSession {
  sessionId: number
  messages: CachedMessage[]
  lastUpdated: number
}

const CACHE_PREFIX = 'maverick_messages_'
const CACHE_EXPIRY = 1000 * 60 * 60 // 1 hour
const MAX_CACHE_SIZE = 50 // Maximum number of sessions to cache

/**
 * Get cached messages for a session
 */
export function getCachedMessages(sessionId: number): CachedMessage[] | null {
  if (typeof window === 'undefined') return null

  try {
    const cacheKey = `${CACHE_PREFIX}${sessionId}`
    const cached = localStorage.getItem(cacheKey)
    
    if (!cached) return null

    const sessionCache: CachedSession = JSON.parse(cached)
    
    // Check if cache is expired
    if (Date.now() - sessionCache.lastUpdated > CACHE_EXPIRY) {
      localStorage.removeItem(cacheKey)
      return null
    }

    return sessionCache.messages
  } catch (error) {
    console.error('Error reading message cache:', error)
    return null
  }
}

/**
 * Cache messages for a session
 */
export function cacheMessages(sessionId: number, messages: CachedMessage[]): void {
  if (typeof window === 'undefined') return

  try {
    // Clean up old caches if we exceed max size
    cleanupCache()

    const cacheKey = `${CACHE_PREFIX}${sessionId}`
    const sessionCache: CachedSession = {
      sessionId,
      messages,
      lastUpdated: Date.now(),
    }

    localStorage.setItem(cacheKey, JSON.stringify(sessionCache))
  } catch (error) {
    console.error('Error caching messages:', error)
    // If storage is full, try to clean up and retry
    if (error instanceof DOMException && error.code === 22) {
      cleanupCache(true)
      try {
        const cacheKey = `${CACHE_PREFIX}${sessionId}`
        const sessionCache: CachedSession = {
          sessionId,
          messages,
          lastUpdated: Date.now(),
        }
        localStorage.setItem(cacheKey, JSON.stringify(sessionCache))
      } catch (retryError) {
        console.error('Error retrying cache after cleanup:', retryError)
      }
    }
  }
}

/**
 * Add a single message to cache
 */
export function addMessageToCache(sessionId: number, message: CachedMessage): void {
  const cached = getCachedMessages(sessionId)
  if (cached) {
    cacheMessages(sessionId, [...cached, message])
  } else {
    cacheMessages(sessionId, [message])
  }
}

/**
 * Update last message in cache (for streaming)
 */
export function updateLastMessageInCache(sessionId: number, content: string): void {
  const cached = getCachedMessages(sessionId)
  if (cached && cached.length > 0) {
    const updated = [...cached]
    updated[updated.length - 1] = {
      ...updated[updated.length - 1],
      content,
      timestamp: Date.now(),
    }
    cacheMessages(sessionId, updated)
  }
}

/**
 * Clear cache for a specific session
 */
export function clearSessionCache(sessionId: number): void {
  if (typeof window === 'undefined') return
  const cacheKey = `${CACHE_PREFIX}${sessionId}`
  localStorage.removeItem(cacheKey)
}

/**
 * Clear all message caches
 */
export function clearAllCaches(): void {
  if (typeof window === 'undefined') return
  
  const keys: string[] = []
  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i)
    if (key && key.startsWith(CACHE_PREFIX)) {
      keys.push(key)
    }
  }
  
  keys.forEach(key => localStorage.removeItem(key))
}

/**
 * Clean up old or excess caches
 */
function cleanupCache(aggressive: boolean = false): void {
  if (typeof window === 'undefined') return

  const caches: Array<{ key: string; lastUpdated: number }> = []

  // Collect all caches
  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i)
    if (key && key.startsWith(CACHE_PREFIX)) {
      try {
        const cached = localStorage.getItem(key)
        if (cached) {
          const sessionCache: CachedSession = JSON.parse(cached)
          caches.push({
            key,
            lastUpdated: sessionCache.lastUpdated,
          })
        }
      } catch {
        // Invalid cache, remove it
        localStorage.removeItem(key!)
      }
    }
  }

  // Remove expired caches
  const now = Date.now()
  caches.forEach(({ key, lastUpdated }) => {
    if (now - lastUpdated > CACHE_EXPIRY) {
      localStorage.removeItem(key)
    }
  })

  // If still too many, remove oldest
  const remaining = caches
    .filter(({ key }) => localStorage.getItem(key) !== null)
    .sort((a, b) => a.lastUpdated - b.lastUpdated)

  if (remaining.length > MAX_CACHE_SIZE || aggressive) {
    const toRemove = remaining.slice(0, remaining.length - MAX_CACHE_SIZE)
    toRemove.forEach(({ key }) => localStorage.removeItem(key))
  }
}

