'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Image from 'next/image'
import { useAuth } from '@/contexts/AuthContext'
import { X } from 'lucide-react'
import Link from 'next/link'
import styles from './signup.module.css'

export default function SignupPage() {
    const router = useRouter()
    const { signup } = useAuth()
    const [name, setName] = useState('')
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const result = await signup(name, email, password)
            if (result.success) {
                router.push('/onboarding')
            } else {
                // Show user-friendly error messages for signup
                const errorMsg = result.error || 'Signup failed'
                if (errorMsg.toLowerCase().includes('email already registered') || errorMsg.toLowerCase().includes('already registered')) {
                    setError('This email is already registered. Please sign in instead or use a different email.')
                } else if (errorMsg.toLowerCase().includes('password')) {
                    setError('Password must be at least 6 characters long.')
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
                    <h1>Create your account</h1>
                    <p>Get started with Maverick AI</p>
                </div>

                {error && (
                    <div className={styles.errorMessage} style={{ 
                        color: '#ef4444', 
                        marginBottom: '1rem', 
                        padding: '0.75rem', 
                        backgroundColor: '#fee2e2', 
                        borderRadius: '0.5rem' 
                    }}>
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className={styles.form}>
                    <div className={styles.inputGroup}>
                        <label htmlFor="name">Full Name</label>
                        <input
                            type="text"
                            id="name"
                            placeholder="Enter your full name"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            required
                            disabled={loading}
                        />
                    </div>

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
                            placeholder="Enter your password (min 6 characters)"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            minLength={6}
                            disabled={loading}
                        />
                    </div>

                    <button
                        type="submit"
                        className={styles.submitBtn}
                        disabled={loading}
                    >
                        {loading ? 'Creating account...' : 'Sign Up'}
                    </button>

                    <div className={styles.footer}>
                        <p>
                            Already have an account?{' '}
                            <Link href="/login" className={styles.link}>
                                Sign in
                            </Link>
                        </p>
                    </div>
                </form>
            </div>
        </div>
    )
}
