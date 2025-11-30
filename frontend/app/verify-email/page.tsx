'use client'

import { useState, useEffect, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { CheckCircle, XCircle, Loader2 } from 'lucide-react'
import styles from './verify-email.module.css'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

function VerifyEmailContent() {
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading')
  const [message, setMessage] = useState('')
  const router = useRouter()
  const searchParams = useSearchParams()

  useEffect(() => {
    const token = searchParams.get('token')
    
    if (!token) {
      setStatus('error')
      setMessage('No verification token provided')
      return
    }

    verifyEmail(token)
  }, [searchParams])

  const verifyEmail = async (token: string) => {
    try {
      const response = await fetch(`${API_URL}/api/auth/verify-email?token=${token}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      const data = await response.json()

      if (response.ok) {
        setStatus('success')
        setMessage('Your email has been verified successfully!')
        // Redirect to dashboard after 2 seconds
        setTimeout(() => {
          router.push('/dashboard')
        }, 2000)
      } else {
        setStatus('error')
        setMessage(data.detail || 'Verification failed. The token may be invalid or expired.')
      }
    } catch (error: any) {
      setStatus('error')
      setMessage('An error occurred while verifying your email. Please try again.')
    }
  }

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        {status === 'loading' && (
          <>
            <Loader2 className={styles.icon} size={48} />
            <h1 className={styles.title}>Verifying your email...</h1>
            <p className={styles.text}>Please wait while we verify your email address.</p>
          </>
        )}

        {status === 'success' && (
          <>
            <CheckCircle className={styles.iconSuccess} size={48} />
            <h1 className={styles.title}>Email Verified!</h1>
            <p className={styles.text}>{message}</p>
            <p className={styles.redirect}>Redirecting to dashboard...</p>
            <Link href="/dashboard" className={styles.button}>
              Go to Dashboard
            </Link>
          </>
        )}

        {status === 'error' && (
          <>
            <XCircle className={styles.iconError} size={48} />
            <h1 className={styles.title}>Verification Failed</h1>
            <p className={styles.text}>{message}</p>
            <div className={styles.actions}>
              <Link href="/login" className={styles.button}>
                Go to Login
              </Link>
              <Link href="/signup" className={styles.link}>
                Create New Account
              </Link>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={
      <div className={styles.container}>
        <div className={styles.card}>
          <Loader2 className={styles.icon} size={48} />
          <h1 className={styles.title}>Loading...</h1>
        </div>
      </div>
    }>
      <VerifyEmailContent />
    </Suspense>
  )
}

