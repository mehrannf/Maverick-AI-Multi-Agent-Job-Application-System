'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { X } from 'lucide-react'
import ChatInterface from '@/components/ChatInterface'
import Header from '@/components/Header'
import { useAuth as useAppAuth } from '@/contexts/AuthContext'
import { useTheme } from '@/components/premium/ThemeProvider'
import PremiumLoading from '@/components/premium/PremiumLoading'
import styles from './home.module.css'
import signupStyles from './signup/signup.module.css'

export default function Home() {
  const [showDemoBanner, setShowDemoBanner] = useState(true)
  const [showSignupModal, setShowSignupModal] = useState(false)
  const { isAuthenticated, loading } = useAppAuth()
  const { theme } = useTheme()
  const router = useRouter()

  // Redirect logged-in users - check if onboarding is completed
  useEffect(() => {
    if (!loading && isAuthenticated) {
      // Check if onboarding has been completed
      const onboardingCompleted = localStorage.getItem('onboarding_completed') === 'true'
      if (onboardingCompleted) {
        // If onboarding is done, go to dashboard
        router.replace('/dashboard')
      } else {
        // If not completed, go to onboarding
        router.replace('/onboarding')
      }
    }
  }, [isAuthenticated, loading, router])

  // Show loading state while checking auth
  if (loading) {
    return <PremiumLoading fullScreen text="Loading Maverick AI..." />
  }

  return (
    <main className={styles.mainContainer}>
      <Header 
        isDarkMode={theme === 'dark'} 
        toggleTheme={() => {}} 
        onSignupClick={() => setShowSignupModal(true)}
      />
      
      {showDemoBanner && (
        <div className={styles.demoBanner}>
          <div className={styles.demoBannerContent}>
            <div className={styles.demoBannerText}>
              <strong>🎯 Demo Mode</strong>
              <span>Try Maverick AI for free! Sign up to access chat history, document analysis, and more.</span>
            </div>
            <div className={styles.demoBannerActions}>
              <button 
                onClick={() => setShowSignupModal(true)} 
                className={styles.signupLink}
              >
                Get Started
              </button>
              <Link href="/login" className={styles.loginLink}>
                Login
              </Link>
              <button
                className={styles.closeBanner}
                onClick={() => setShowDemoBanner(false)}
                aria-label="Close banner"
              >
                ×
              </button>
            </div>
          </div>
        </div>
      )}

      <div className={styles.contentArea}>
        <ChatInterface isDarkMode={theme === 'dark'} isDemo={true} />
      </div>

      {/* Signup Modal - Redirect to signup page */}
      {showSignupModal && (
        <div className={signupStyles.modalOverlay} onClick={() => setShowSignupModal(false)}>
          <div className={signupStyles.modal} onClick={(e) => e.stopPropagation()}>
            <button 
              className={signupStyles.closeButton}
              onClick={() => setShowSignupModal(false)}
              aria-label="Close"
            >
              <X size={20} />
            </button>
            <div style={{ textAlign: 'center', padding: '2rem' }}>
              <h2 style={{ marginBottom: '1rem' }}>Get Started</h2>
              <p style={{ marginBottom: '2rem', color: '#64748b' }}>
                Create your account to access all features
              </p>
              <Link 
                href="/signup" 
                style={{
                  display: 'inline-block',
                  padding: '0.75rem 2rem',
                  backgroundColor: '#3b82f6',
                  color: 'white',
                  borderRadius: '0.5rem',
                  textDecoration: 'none',
                  fontWeight: 500,
              }}
                onClick={() => setShowSignupModal(false)}
              >
                Sign Up Now
              </Link>
            </div>
          </div>
        </div>
      )}
    </main>
  )
}
