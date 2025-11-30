'use client'

import { useState } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { usePathname } from 'next/navigation'
import { LogOut, Menu, X, Moon, Sun } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { useTheme } from './ThemeProvider'
import UserDropdown from './UserDropdown'
import styles from './PremiumNav.module.css'

interface NavItem {
  id: string
  label: string
  icon: React.ComponentType<any>
  path: string
}

export default function PremiumNav() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const { user, logout } = useAuth()
  const { theme, toggleTheme } = useTheme()
  const pathname = usePathname()

  // Navigation items removed - Profile and Settings are available in UserDropdown
  const navItems: NavItem[] = []

  const getUserInitials = () => {
    if (!user) return 'U'
    const names = user.name.split(' ')
    if (names.length >= 2) {
      return (names[0][0] + names[1][0]).toUpperCase()
    }
    return user.name.substring(0, 2).toUpperCase()
  }

  const isActive = (path: string) => {
    if (path === '/dashboard') {
      return pathname === '/dashboard'
    }
    return pathname?.startsWith(path)
  }

  return (
    <nav className={styles.nav}>
      <div className={styles.container}>
        <div className={styles.logoSection}>
          <Link href="/dashboard" className={styles.logo}>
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

        {/* Navigation items removed - accessible via logo (AI Chat) and UserDropdown (Profile/Settings) */}

        <div className={styles.userSection}>
          <button
            onClick={toggleTheme}
            className={styles.themeButton}
            title={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
          >
            {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
          </button>
          <UserDropdown />
        </div>

        <button
          className={styles.mobileMenuButton}
          onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
        >
          {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {isMobileMenuOpen && (
        <div className={styles.mobileMenu}>
          {/* Navigation items removed - accessible via logo (AI Chat) and UserDropdown (Profile/Settings) */}
          <div className={styles.mobileUserSection}>
            <button
              onClick={toggleTheme}
              className={styles.mobileThemeButton}
            >
              {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
              <span>Toggle Theme</span>
            </button>
            <div className={styles.mobileUserInfo}>
              <div className={styles.avatar}>{getUserInitials()}</div>
              <span className={styles.userName}>{user?.name || 'User'}</span>
            </div>
            <button onClick={logout} className={styles.mobileLogoutButton}>
              <LogOut size={18} />
              <span>Logout</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  )
}

