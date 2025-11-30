'use client'

import { useState } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { MessageSquare, Settings, User, LogOut, Menu, X } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import styles from './DashboardNav.module.css'

interface DashboardNavProps {
  currentSection?: string
}

export default function DashboardNav({ currentSection = 'chat' }: DashboardNavProps) {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const { user, logout } = useAuth()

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

  const navItems = [
    { id: 'chat', label: 'AI Chat', icon: MessageSquare, path: '/dashboard' },
    { id: 'settings', label: 'Settings', icon: Settings, path: '/dashboard/settings' },
    { id: 'profile', label: 'Profile', icon: User, path: '/dashboard/profile' },
  ]

  return (
    <nav className={styles.nav}>
      <div className={styles.navContainer}>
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

        <div className={styles.navItems}>
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = currentSection === item.id
            return (
              <Link
                key={item.id}
                href={item.path}
                className={`${styles.navItem} ${isActive ? styles.active : ''}`}
              >
                <Icon size={20} />
                <span>{item.label}</span>
              </Link>
            )
          })}
        </div>

        <div className={styles.userSection}>
          <button className={styles.userButton}>
            <div className={styles.avatar}>{getUserInitials()}</div>
            <span className={styles.userName}>{user?.name || 'User'}</span>
          </button>
          <button onClick={handleLogout} className={styles.logoutButton} title="Logout">
            <LogOut size={18} />
          </button>
        </div>

        <button
          className={styles.mobileMenuButton}
          onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
        >
          {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {/* Mobile Menu */}
      {isMobileMenuOpen && (
        <div className={styles.mobileMenu}>
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = currentSection === item.id
            return (
              <Link
                key={item.id}
                href={item.path}
                className={`${styles.mobileNavItem} ${isActive ? styles.active : ''}`}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                <Icon size={20} />
                <span>{item.label}</span>
              </Link>
            )
          })}
          <div className={styles.mobileUserSection}>
            <div className={styles.mobileUserInfo}>
              <div className={styles.avatar}>{getUserInitials()}</div>
              <span className={styles.userName}>{user?.name || 'User'}</span>
            </div>
            <button onClick={handleLogout} className={styles.mobileLogoutButton}>
              <LogOut size={18} />
              <span>Logout</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  )
}

