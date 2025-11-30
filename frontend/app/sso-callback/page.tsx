'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'

/**
 * SSO Callback page to handle OAuth redirects
 * This ensures all authentication redirects go to onboarding instead of dashboard
 */
export default function SSOCallbackPage() {
  const router = useRouter()
  const { isAuthenticated, loading } = useAuth()

  useEffect(() => {
    if (!loading) {
      if (isAuthenticated) {
        // Always redirect to onboarding after authentication
        router.replace('/onboarding')
      } else {
        // If not authenticated, redirect to signup
        router.replace('/signup')
      }
    }
  }, [isAuthenticated, loading, router])

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      height: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    }}>
      <div style={{
        textAlign: 'center',
        color: 'white',
        fontSize: '18px'
      }}>
        Redirecting...
      </div>
    </div>
  )
}
