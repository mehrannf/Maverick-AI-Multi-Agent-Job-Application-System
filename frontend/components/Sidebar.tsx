'use client'

import { useState, useEffect, useCallback } from 'react'
import {
    MessageSquare,
    Plus,
    Settings,
    LogOut,
    Menu,
    X,
    Search,
    Trash2,
    Loader2,
    Book,
    Folder
} from 'lucide-react'
import { ChatListSkeleton } from './LoadingSkeleton'
import { useAuth } from '@/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import { getAuthHeaders } from '@/utils/api'
import Link from 'next/link'
import styles from './Sidebar.module.css'

interface Session {
    id: number
    user_id: number
    title: string | null
    created_at: string
    updated_at: string | null
    message_count: number
}

interface SidebarProps {
    currentSessionId?: number | null
    onSessionSelect?: (sessionId: number | null) => void
    onNewChat?: () => void
}

export default function Sidebar({ currentSessionId, onSessionSelect, onNewChat }: SidebarProps) {
    const [isOpen, setIsOpen] = useState(true)
    const [sessions, setSessions] = useState<Session[]>([])
    const [loading, setLoading] = useState(true)
    const [searchQuery, setSearchQuery] = useState('')
    const [deletingId, setDeletingId] = useState<number | null>(null)
    const [page, setPage] = useState(0)
    const [pageSize] = useState(20)
    const [hasMore, setHasMore] = useState(false)
    const [loadingMore, setLoadingMore] = useState(false)
    const { user, logout, getToken } = useAuth()
    const router = useRouter()

    const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

    const fetchSessions = useCallback(async (reset: boolean = false) => {
        if (!user) return

        try {
            if (reset) {
                setLoading(true)
                setPage(0)
            } else {
                setLoadingMore(true)
            }

            const currentPage = reset ? 0 : page
            const skip = currentPage * pageSize
            const token = await getToken()
            const headers = getAuthHeaders(token)
            const response = await fetch(`${API_URL}/api/sessions?skip=${skip}&limit=${pageSize}`, {
                headers
            })

            if (response.ok) {
                const data = await response.json()
            if (reset) {
                setSessions(data.sessions || [])
                setPage(1)
            } else {
                setSessions(prev => [...prev, ...(data.sessions || [])])
                setPage(prev => prev + 1)
            }
            setHasMore(data.has_more || false)
        } else if (response.status === 401) {
            // Unauthorized - token might be invalid
            console.error('Unauthorized: Token may be invalid')
            // Don't clear sessions, just log the error
        } else {
            console.error('Failed to fetch sessions:', response.status, response.statusText)
            }
        } catch (error) {
            console.error('Error fetching sessions:', error)
        } finally {
            setLoading(false)
            setLoadingMore(false)
        }
    }, [user, getToken, API_URL, page, pageSize])

    useEffect(() => {
        fetchSessions(true)
    }, [user])

    const loadMore = () => {
        if (!loadingMore && hasMore) {
            fetchSessions(false)
        }
    }

    const toggleSidebar = () => setIsOpen(!isOpen)

    const getUserInitials = () => {
        if (!user) return 'U'
        const names = user.name.split(' ')
        if (names.length >= 2) {
            return (names[0][0] + names[1][0]).toUpperCase()
        }
        return user.name.substring(0, 2).toUpperCase()
    }

    const handleLogout = () => {
        logout()
    }

    const handleNewChat = () => {
        if (onNewChat) {
            onNewChat()
        } else {
            router.push('/dashboard')
        }
    }

    const handleSessionClick = (sessionId: number) => {
        if (onSessionSelect) {
            onSessionSelect(sessionId)
        } else {
            router.push(`/dashboard?session=${sessionId}`)
        }
    }

    const handleDeleteSession = async (e: React.MouseEvent, sessionId: number) => {
        e.stopPropagation()
        
        if (!confirm('Are you sure you want to delete this chat?')) {
            return
        }

        try {
            setDeletingId(sessionId)
            const headers = getAuthHeaders()
            const response = await fetch(`${API_URL}/api/sessions/${sessionId}`, {
                method: 'DELETE',
                headers
            })

            if (response.ok) {
                setSessions(sessions.filter(s => s.id !== sessionId))
                // If deleted session was current, switch to new chat
                if (currentSessionId === sessionId && onSessionSelect) {
                    onSessionSelect(null)
                }
            }
        } catch (error) {
            console.error('Error deleting session:', error)
            alert('Failed to delete session')
        } finally {
            setDeletingId(null)
        }
    }

    const filteredSessions = sessions.filter(session =>
        session.title?.toLowerCase().includes(searchQuery.toLowerCase())
    )

    return (
        <>
            <button
                className={`${styles.mobileToggle} ${isOpen ? styles.hidden : ''}`}
                onClick={toggleSidebar}
            >
                <Menu size={24} />
            </button>

            <div className={`${styles.sidebar} ${isOpen ? styles.open : styles.closed}`}>
                <button className={styles.menuButton} onClick={toggleSidebar}>
                    <Menu size={20} />
                </button>

                <button className={styles.newChatBtn} onClick={handleNewChat}>
                    <Plus size={16} />
                    <span>New chat</span>
                </button>

                <div className={styles.searchWrapper}>
                    <Search size={16} className={styles.searchIcon} />
                    <input
                        type="text"
                        placeholder="Search chats"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        className={styles.searchInput}
                    />
                </div>

                <div className={styles.navItems}>
                    <button className={styles.navItem}>
                        <Book size={16} />
                        <span>Library</span>
                    </button>
                    <button className={styles.navItem}>
                        <Folder size={16} />
                        <span>Projects</span>
                    </button>
                </div>

                <div className={styles.section}>
                    <h3 className={styles.sectionTitle}>Your chats</h3>
                    {loading ? (
                        <div className={styles.loadingState}>
                            <ChatListSkeleton count={5} />
                        </div>
                    ) : filteredSessions.length === 0 ? (
                        <div className={styles.emptyState}>
                            {searchQuery ? 'No chats found' : 'No chat history yet'}
                        </div>
                    ) : (
                        <div className={styles.chatList}>
                            {filteredSessions.map((session) => (
                                <div
                                    key={session.id}
                                    className={`${styles.chatItemWrapper} ${
                                        currentSessionId === session.id ? styles.active : ''
                                    }`}
                                >
                                    <button
                                        className={styles.chatItem}
                                        onClick={() => handleSessionClick(session.id)}
                                    >
                                        <span title={session.title || 'Untitled Chat'}>
                                            {session.title || 'New Chat'}
                                        </span>
                                    </button>
                                    <button
                                        className={styles.deleteBtn}
                                        onClick={(e) => handleDeleteSession(e, session.id)}
                                        disabled={deletingId === session.id}
                                        title="Delete chat"
                                    >
                                        {deletingId === session.id ? (
                                            <Loader2 size={14} className={styles.spinner} />
                                        ) : (
                                            <Trash2 size={14} />
                                        )}
                                    </button>
                                </div>
                            ))}
                            {hasMore && (
                                <button
                                    onClick={loadMore}
                                    disabled={loadingMore}
                                    className={styles.loadMoreBtn}
                                >
                                    {loadingMore ? (
                                        <>
                                            <Loader2 size={14} className={styles.spinner} />
                                            Loading...
                                        </>
                                    ) : (
                                        'Load More'
                                    )}
                                </button>
                            )}
                        </div>
                    )}
                </div>

                <div className={styles.footer}>
                    <div className={styles.userProfile}>
                        <div className={styles.avatar}>{getUserInitials()}</div>
                        <div className={styles.userInfo}>
                            <span className={styles.userName}>{user?.name || 'User'}</span>
                            <span className={styles.userPlan}>Free</span>
                        </div>
                    </div>
                    <button className={styles.upgradeBtn}>
                        Upgrade
                        <span className={styles.dropdownIcon}>▼</span>
                    </button>
                </div>
            </div>
        </>
    )
}

