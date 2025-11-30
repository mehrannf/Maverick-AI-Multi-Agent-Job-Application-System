'use client'

import { useState, useEffect } from 'react'
import ProtectedRoute from '../../../components/ProtectedRoute'
import PremiumNav from '../../../components/premium/PremiumNav'
import ComprehensiveProfileEditor from '@/components/profile/ComprehensiveProfileEditor'
import { Loader2 } from 'lucide-react'
import styles from '../dashboard.module.css'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function ProfilePage() {
    const [isDarkMode, setIsDarkMode] = useState(false)
    const [profile, setProfile] = useState<any>(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        loadProfile()
    }, [])

    const loadProfile = async () => {
        try {
            const token = localStorage.getItem('maverick_token')
            const response = await fetch(
                `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/profile`,
                {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                }
            )

            if (response.ok) {
                const data = await response.json()
                setProfile(data)
            }
        } catch (err) {
            console.error('Error loading profile:', err)
        } finally {
            setLoading(false)
        }
    }

    const handleProfileUpdate = (updatedProfile: any) => {
        setProfile(updatedProfile)
    }

    if (loading) {
        return (
            <ProtectedRoute>
                <div style={{
                    height: '100vh',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    background: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)'
                }}>
                    <Loader2 size={32} className="animate-spin" style={{ color: 'white' }} />
                </div>
            </ProtectedRoute>
        )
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
                            maxWidth: '1200px',
                            margin: '0 auto',
                            width: '100%'
                        }}>
                            {profile && (
                                <ComprehensiveProfileEditor 
                                    profile={profile} 
                                    onProfileUpdate={handleProfileUpdate} 
                                />
                            )}
                        </div>
                    </main>
                </div>
            </div>
        </ProtectedRoute>
    )
}
