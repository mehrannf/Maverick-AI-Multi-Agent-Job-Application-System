'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Image from 'next/image'
import { useAuth } from '@/contexts/AuthContext'
import { X } from 'lucide-react'
import Link from 'next/link'
import styles from '../signup/signup.module.css'

export default function LoginPage() {
    const router = useRouter()
    const { login } = useAuth()
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const result = await login(email, password)
            if (result.success) {
                router.push('/onboarding')
            } else {
                // Show user-friendly error messages for login
                const errorMsg = result.error || 'Login failed'
                if (errorMsg.toLowerCase().includes('incorrect') || errorMsg.toLowerCase().includes('password')) {
                    setError('Incorrect email or password. Please check your credentials and try again.')
                } else if (errorMsg.toLowerCase().includes('email already registered')) {
                    // This shouldn't happen on login, but handle it gracefully
                    setError('This email is already registered. Please sign in instead.')
                } else {
                    setError(errorMsg)
                }
            }
        } catch (err) {
            setError('Unable to connect to the server. Please check your internet connection and try again.')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className={styles.modalOverlay}>
            <div className={styles.modal}>
                <button 
                    className={styles.closeButton}
                    onClick={() => router.push('/')}
                    aria-label="Close"
                >
                    <X size={20} />
                </button>
                
                <div className={styles.header}>
                    <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem' }}>
                        <Image 
                            src="/maverick-logo.png" 
                            alt="Maverick AI" 
                            width={200} 
                            height={50}
                            priority
                            style={{ objectFit: 'contain' }}
                        />
                    </div>
                    <h1>Welcome back</h1>
                    <p>Sign in to your account</p>
                </div>

                {error && (
                    <div className={styles.errorMessage} style={{ 
                        color: '#ef4444', 
                        marginBottom: '1rem', 
                        padding: '0.75rem', 
                        backgroundColor: '#fee2e2', 
                        borderRadius: '0.5rem',
                        fontSize: '14px'
                    }}>
                        {error}
                        {error.toLowerCase().includes('incorrect') && (
                            <div style={{ marginTop: '0.5rem', fontSize: '13px', color: '#64748b' }}>
                                Don't have an account? <Link href="/signup" style={{ color: '#3b82f6', textDecoration: 'underline' }}>Sign up here</Link>
                            </div>
                        )}
                    </div>
                )}

                <form onSubmit={handleSubmit} className={styles.form}>
                    <div className={styles.inputGroup}>
                        <label htmlFor="email">Email</label>
                        <input
                            type="email"
                            id="email"
                            placeholder="Enter your email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                            disabled={loading}
                        />
                    </div>

                    <div className={styles.inputGroup}>
                        <label htmlFor="password">Password</label>
                        <input
                            type="password"
                            id="password"
                            placeholder="Enter your password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            disabled={loading}
                        />
                    </div>

                    <button
                        type="submit"
                        className={styles.submitBtn}
                        disabled={loading}
                    >
                        {loading ? 'Signing in...' : 'Sign In'}
                    </button>

                    <div className={styles.footer}>
                        <p>
                            Don't have an account?{' '}
                            <Link href="/signup" className={styles.link}>
                                Sign up
                            </Link>
                        </p>
                    </div>
                </form>
            </div>
        </div>
    )
}
