'use client'

import { useState } from 'react'
import ProtectedRoute from '../../../components/ProtectedRoute'
import PremiumNav from '../../../components/premium/PremiumNav'
import { useAuth } from '@/contexts/AuthContext'
import { getAuthHeaders } from '@/utils/api'
import { Loader2, Lock, Trash2, Eye, EyeOff } from 'lucide-react'
import { useRouter } from 'next/navigation'
import { validatePassword } from '@/utils/validation'
import { handleApiError } from '@/utils/apiErrorHandler'
import styles from '../dashboard.module.css'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function SettingsPage() {
    const [isDarkMode, setIsDarkMode] = useState(false)
    const { logout } = useAuth()
    const router = useRouter()
    const [currentPassword, setCurrentPassword] = useState('')
    const [newPassword, setNewPassword] = useState('')
    const [confirmPassword, setConfirmPassword] = useState('')
    const [showPasswords, setShowPasswords] = useState(false)
    const [changingPassword, setChangingPassword] = useState(false)
    const [deletingAccount, setDeletingAccount] = useState(false)
    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    const handleChangePassword = async () => {
        setError('')
        setSuccess('')

        // Validate current password
        if (!currentPassword) {
            setError('Current password is required')
            return
        }

        // Validate new password
        const passwordValidation = validatePassword(newPassword)
        if (!passwordValidation.isValid) {
            setError(passwordValidation.error || 'Invalid password')
            return
        }

        if (newPassword !== confirmPassword) {
            setError('New passwords do not match')
            return
        }

        setChangingPassword(true)
        setError('')
        setSuccess('')

        try {
            const response = await fetch(`${API_URL}/api/auth/change-password`, {
                method: 'POST',
                headers: getAuthHeaders(),
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword
                }),
            })

            const data = await response.json()

            if (response.ok) {
                setSuccess('Password changed successfully!')
                setCurrentPassword('')
                setNewPassword('')
                setConfirmPassword('')
            } else {
                const errorMsg = await handleApiError(response, { logError: true })
                setError(errorMsg)
            }
        } catch (error: any) {
            const errorMsg = await handleApiError(error, { logError: true })
            setError(errorMsg)
        } finally {
            setChangingPassword(false)
        }
    }

    const handleDeleteAccount = async () => {
        if (!confirm('Are you sure you want to delete your account? This action cannot be undone.')) {
            return
        }

        if (!confirm('This will permanently delete all your data. Type DELETE to confirm.')) {
            return
        }

        setDeletingAccount(true)
        setError('')

        try {
            const response = await fetch(`${API_URL}/api/auth/me`, {
                method: 'DELETE',
                headers: getAuthHeaders(),
            })

            if (response.ok) {
                logout()
                router.push('/')
            } else {
                const data = await response.json()
                setError(data.detail || 'Failed to delete account')
            }
        } catch (error: any) {
            setError(error.message || 'An error occurred')
        } finally {
            setDeletingAccount(false)
        }
    }

    return (
        <ProtectedRoute>
            <div className={styles.dashboardWrapper}>
                <PremiumNav />
                <div className={styles.dashboardContainer}>
                    <main className={styles.mainContentNoSidebar}>
                        <div style={{
                            flex: 1,
                            overflow: 'auto',
                            padding: '40px',
                            display: 'flex',
                            flexDirection: 'column',
                            maxWidth: '800px',
                            margin: '0 auto',
                            width: '100%'
                        }}>
                            <h1 style={{
                                fontSize: '32px',
                                fontWeight: 800,
                                marginBottom: '8px',
                                color: isDarkMode ? '#f1f5f9' : '#1e293b'
                            }}>
                                Settings
                            </h1>
                            <p style={{
                                fontSize: '16px',
                                color: isDarkMode ? '#94a3b8' : '#64748b',
                                marginBottom: '32px'
                            }}>
                                Manage your account settings and preferences
                            </p>

                            {error && (
                                <div style={{
                                    padding: '12px 16px',
                                    background: 'rgba(239, 68, 68, 0.1)',
                                    border: '1px solid rgba(239, 68, 68, 0.3)',
                                    borderRadius: '8px',
                                    color: '#ef4444',
                                    marginBottom: '20px'
                                }}>
                                    {error}
                                </div>
                            )}

                            {success && (
                                <div style={{
                                    padding: '12px 16px',
                                    background: 'rgba(34, 197, 94, 0.1)',
                                    border: '1px solid rgba(34, 197, 94, 0.3)',
                                    borderRadius: '8px',
                                    color: '#22c55e',
                                    marginBottom: '20px'
                                }}>
                                    {success}
                                </div>
                            )}

                            {/* Change Password Section */}
                            <div style={{
                                background: isDarkMode ? 'rgba(30, 41, 59, 0.8)' : 'rgba(255, 255, 255, 0.9)',
                                backdropFilter: 'blur(10px)',
                                borderRadius: '16px',
                                padding: '32px',
                                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                                marginBottom: '24px'
                            }}>
                                <h2 style={{
                                    fontSize: '20px',
                                    fontWeight: 700,
                                    marginBottom: '20px',
                                    color: isDarkMode ? '#f1f5f9' : '#1e293b',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}>
                                    <Lock size={20} />
                                    Change Password
                                </h2>

                                <div style={{ marginBottom: '16px' }}>
                                    <label style={{
                                        display: 'block',
                                        marginBottom: '8px',
                                        fontSize: '14px',
                                        fontWeight: 600,
                                        color: isDarkMode ? '#f1f5f9' : '#1e293b'
                                    }}>
                                        Current Password
                                    </label>
                                    <div style={{ position: 'relative' }}>
                                        <input
                                            type={showPasswords ? 'text' : 'password'}
                                            value={currentPassword}
                                            onChange={(e) => setCurrentPassword(e.target.value)}
                                            style={{
                                                width: '100%',
                                                padding: '12px 16px',
                                                paddingRight: '48px',
                                                background: isDarkMode ? '#1e293b' : '#f8fafc',
                                                border: `1px solid ${isDarkMode ? '#334155' : '#e2e8f0'}`,
                                                borderRadius: '8px',
                                                fontSize: '16px',
                                                color: isDarkMode ? '#f1f5f9' : '#1e293b',
                                                outline: 'none'
                                            }}
                                            placeholder="Enter current password"
                                        />
                                        <button
                                            onClick={() => setShowPasswords(!showPasswords)}
                                            style={{
                                                position: 'absolute',
                                                right: '12px',
                                                top: '50%',
                                                transform: 'translateY(-50%)',
                                                background: 'none',
                                                border: 'none',
                                                color: isDarkMode ? '#94a3b8' : '#64748b',
                                                cursor: 'pointer'
                                            }}
                                        >
                                            {showPasswords ? <EyeOff size={20} /> : <Eye size={20} />}
                                        </button>
                                    </div>
                                </div>

                                <div style={{ marginBottom: '16px' }}>
                                    <label style={{
                                        display: 'block',
                                        marginBottom: '8px',
                                        fontSize: '14px',
                                        fontWeight: 600,
                                        color: isDarkMode ? '#f1f5f9' : '#1e293b'
                                    }}>
                                        New Password
                                    </label>
                                    <input
                                        type={showPasswords ? 'text' : 'password'}
                                        value={newPassword}
                                        onChange={(e) => setNewPassword(e.target.value)}
                                        style={{
                                            width: '100%',
                                            padding: '12px 16px',
                                            background: isDarkMode ? '#1e293b' : '#f8fafc',
                                            border: `1px solid ${isDarkMode ? '#334155' : '#e2e8f0'}`,
                                            borderRadius: '8px',
                                            fontSize: '16px',
                                            color: isDarkMode ? '#f1f5f9' : '#1e293b',
                                            outline: 'none'
                                        }}
                                        placeholder="Enter new password (min 6 characters)"
                                    />
                                </div>

                                <div style={{ marginBottom: '20px' }}>
                                    <label style={{
                                        display: 'block',
                                        marginBottom: '8px',
                                        fontSize: '14px',
                                        fontWeight: 600,
                                        color: isDarkMode ? '#f1f5f9' : '#1e293b'
                                    }}>
                                        Confirm New Password
                                    </label>
                                    <input
                                        type={showPasswords ? 'text' : 'password'}
                                        value={confirmPassword}
                                        onChange={(e) => setConfirmPassword(e.target.value)}
                                        style={{
                                            width: '100%',
                                            padding: '12px 16px',
                                            background: isDarkMode ? '#1e293b' : '#f8fafc',
                                            border: `1px solid ${isDarkMode ? '#334155' : '#e2e8f0'}`,
                                            borderRadius: '8px',
                                            fontSize: '16px',
                                            color: isDarkMode ? '#f1f5f9' : '#1e293b',
                                            outline: 'none'
                                        }}
                                        placeholder="Confirm new password"
                                    />
                                </div>

                                <button
                                    onClick={handleChangePassword}
                                    disabled={changingPassword}
                                    style={{
                                        padding: '12px 24px',
                                        background: '#2563eb',
                                        color: 'white',
                                        border: 'none',
                                        borderRadius: '8px',
                                        fontSize: '16px',
                                        fontWeight: 600,
                                        cursor: changingPassword ? 'not-allowed' : 'pointer',
                                        opacity: changingPassword ? 0.7 : 1,
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '8px'
                                    }}
                                >
                                    {changingPassword ? (
                                        <>
                                            <Loader2 size={18} className="animate-spin" />
                                            Changing Password...
                                        </>
                                    ) : (
                                        'Change Password'
                                    )}
                                </button>
                            </div>

                            {/* Danger Zone */}
                            <div style={{
                                background: isDarkMode ? 'rgba(30, 41, 59, 0.8)' : 'rgba(255, 255, 255, 0.9)',
                                backdropFilter: 'blur(10px)',
                                borderRadius: '16px',
                                padding: '32px',
                                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                                border: '2px solid rgba(239, 68, 68, 0.3)'
                            }}>
                                <h2 style={{
                                    fontSize: '20px',
                                    fontWeight: 700,
                                    marginBottom: '12px',
                                    color: '#ef4444',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}>
                                    <Trash2 size={20} />
                                    Danger Zone
                                </h2>
                                <p style={{
                                    fontSize: '14px',
                                    color: isDarkMode ? '#94a3b8' : '#64748b',
                                    marginBottom: '20px'
                                }}>
                                    Once you delete your account, there is no going back. Please be certain.
                                </p>
                                <button
                                    onClick={handleDeleteAccount}
                                    disabled={deletingAccount}
                                    style={{
                                        padding: '12px 24px',
                                        background: '#ef4444',
                                        color: 'white',
                                        border: 'none',
                                        borderRadius: '8px',
                                        fontSize: '16px',
                                        fontWeight: 600,
                                        cursor: deletingAccount ? 'not-allowed' : 'pointer',
                                        opacity: deletingAccount ? 0.7 : 1,
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '8px'
                                    }}
                                >
                                    {deletingAccount ? (
                                        <>
                                            <Loader2 size={18} className="animate-spin" />
                                            Deleting Account...
                                        </>
                                    ) : (
                                        <>
                                            <Trash2 size={18} />
                                            Delete Account
                                        </>
                                    )}
                                </button>
                            </div>
                        </div>
                    </main>
                </div>
            </div>
        </ProtectedRoute>
    )
}
