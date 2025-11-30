'use client'

import Link from 'next/link'
import Image from 'next/image'
import { Moon, Sun } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { useTheme } from '@/components/premium/ThemeProvider'
import UserDropdown from '@/components/premium/UserDropdown'
import styles from './Header.module.css'

interface HeaderProps {
    isDarkMode?: boolean
    toggleTheme?: () => void
    onSignupClick?: () => void
}

export default function Header({ isDarkMode, toggleTheme, onSignupClick }: HeaderProps) {
    const { theme, toggleTheme: themeToggle } = useTheme()
    const { isAuthenticated } = useAuth()
    const currentTheme = isDarkMode !== undefined ? isDarkMode : theme === 'dark'
    const handleToggle = toggleTheme || themeToggle

    return (
        <header className={`${styles.header} ${currentTheme ? styles.darkMode : ''}`}>
            <div className={styles.logoSection}>
                <Link href="/" className={styles.logoLink}>
                    <Image 
                        src="/maverick-logo.png" 
                        alt="Maverick AI" 
                        width={240} 
                        height={60}
                        priority
                        style={{ objectFit: 'contain' }}
                    />
                </Link>
            </div>

            <div className={styles.actions}>
                <button
                    onClick={handleToggle}
                    className={styles.iconButton}
                    aria-label="Toggle Dark Mode"
                >
                    {currentTheme ? <Sun size={20} /> : <Moon size={20} />}
                </button>

                <div className={styles.authButtons}>
                    {!isAuthenticated ? (
                        <>
                            <Link href="/login">
                                <button className={styles.loginButton}>
                                    Login
                                </button>
                            </Link>
                            {onSignupClick ? (
                                <button 
                                    onClick={onSignupClick}
                                    className={styles.signupButton}
                                >
                                    Sign Up
                                </button>
                            ) : (
                                <Link href="/signup">
                                    <button className={styles.signupButton}>
                                        Sign Up
                                    </button>
                                </Link>
                            )}
                        </>
                    ) : (
                        <UserDropdown />
                    )}
                </div>
            </div>
        </header>
    )
}
