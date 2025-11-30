'use client'

import { createContext, useContext, ReactNode, useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { getAuthToken, getAuthHeaders } from '@/utils/api'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface User {
  id: string | number
  email: string
  name: string
  avatar?: string
  is_verified?: boolean
}

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<{ success: boolean; error?: string }>
  signup: (name: string, email: string, password: string) => Promise<{ success: boolean; error?: string }>
  logout: () => void
  socialLogin: (provider: 'google' | 'apple' | 'linkedin') => Promise<{ success: boolean; error?: string }>
  isAuthenticated: boolean
  getToken: () => Promise<string | null>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const router = useRouter()

  // Check if user is authenticated on mount
  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    const token = getAuthToken()
    if (!token) {
      setLoading(false)
      return
    }

    try {
      const response = await fetch(`${API_URL}/api/auth/me`, {
        headers: getAuthHeaders(token),
      })

      if (response.ok) {
        const userData = await response.json()
        setUser({
          id: userData.id,
          email: userData.email,
          name: userData.name,
          is_verified: userData.is_verified,
        })
      } else {
        // Token is invalid, clear it
        localStorage.removeItem('maverick_token')
        setUser(null)
      }
    } catch (error) {
      console.error('Error checking auth:', error)
      localStorage.removeItem('maverick_token')
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  const login = async (email: string, password: string): Promise<{ success: boolean; error?: string }> => {
    try {
      const response = await fetch(`${API_URL}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
        return {
          success: false,
          error: data.detail || 'Login failed',
        }
      }

      // Store token
      localStorage.setItem('maverick_token', data.access_token)
      
      // Set user
      setUser({
        id: data.user.id,
        email: data.user.email,
        name: data.user.name,
        is_verified: data.user.is_verified,
      })

      return { success: true }
    } catch (error) {
      console.error('Login error:', error)
    return { 
      success: false, 
        error: 'Network error. Please check your connection.',
      }
    }
  }

  const signup = async (name: string, email: string, password: string): Promise<{ success: boolean; error?: string }> => {
    try {
      const response = await fetch(`${API_URL}/api/auth/signup`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name, email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
    return { 
      success: false, 
          error: data.detail || 'Signup failed',
    }
  }

      // Store token
      localStorage.setItem('maverick_token', data.access_token)
      
      // Set user
      setUser({
        id: data.user.id,
        email: data.user.email,
        name: data.user.name,
        is_verified: data.user.is_verified,
      })

      return { success: true }
    } catch (error) {
      console.error('Signup error:', error)
      return {
        success: false,
        error: 'Network error. Please check your connection.',
      }
    }
  }

  const logout = () => {
    localStorage.removeItem('maverick_token')
    setUser(null)
    router.push('/')
  }

  const socialLogin = async (provider: 'google' | 'apple' | 'linkedin'): Promise<{ success: boolean; error?: string }> => {
    // TODO: Implement OAuth social login
    return { 
      success: false, 
      error: 'Social login not yet implemented',
    }
  }

  const getAuthTokenAsync = async (): Promise<string | null> => {
    return getAuthToken()
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        signup,
        logout,
        socialLogin,
        isAuthenticated: !!user,
        getToken: getAuthTokenAsync,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
