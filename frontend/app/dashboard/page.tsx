'use client'

import { useState, useEffect, Suspense } from 'react'
import { useSearchParams } from 'next/navigation'
import ProtectedRoute from '../../components/ProtectedRoute'
import Sidebar from '../../components/Sidebar'
import ChatInterface from '../../components/ChatInterface'
import PremiumNav from '../../components/premium/PremiumNav'
import PremiumLoading from '../../components/premium/PremiumLoading'
import styles from './dashboard.module.css'

function DashboardContent() {
    const [currentSessionId, setCurrentSessionId] = useState<number | null>(null)
    const searchParams = useSearchParams()

    // Check URL params for session ID on mount
    useEffect(() => {
        const sessionParam = searchParams.get('session')
        if (sessionParam) {
            const sessionId = parseInt(sessionParam)
            if (!isNaN(sessionId)) {
                setCurrentSessionId(sessionId)
            }
        }
    }, [searchParams])

    const handleNewChat = () => {
        setCurrentSessionId(null)
        window.history.replaceState({}, '', '/dashboard')
    }

    const handleSessionSelect = (sessionId: number | null) => {
        setCurrentSessionId(sessionId)
        if (sessionId) {
            window.history.replaceState({}, '', `/dashboard?session=${sessionId}`)
        } else {
            window.history.replaceState({}, '', '/dashboard')
        }
    }

    const handleSessionCreated = (sessionId: number) => {
        setCurrentSessionId(sessionId)
        window.history.replaceState({}, '', `/dashboard?session=${sessionId}`)
    }

    return (
        <ProtectedRoute>
            <div className={styles.dashboardWrapper}>
                <PremiumNav />
                <div className={styles.dashboardContainer}>
                    <Sidebar 
                        currentSessionId={currentSessionId}
                        onSessionSelect={handleSessionSelect}
                        onNewChat={handleNewChat}
                    />
                    <main className={styles.mainContent}>
                        <div className={styles.chatContainer}>
                            <ChatInterface 
                                isDarkMode={false}
                                sessionId={currentSessionId}
                                onSessionCreated={handleSessionCreated}
                            />
                        </div>
                    </main>
                </div>
            </div>
        </ProtectedRoute>
    )
}

export default function DashboardPage() {
    return (
        <Suspense fallback={<PremiumLoading fullScreen text="Loading dashboard..." />}>
            <DashboardContent />
        </Suspense>
    )
}
