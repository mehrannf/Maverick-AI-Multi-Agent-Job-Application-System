'use client'

import { useState, useEffect, useRef } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { User, Settings, LogOut, ChevronUp, Shield, Crown } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { getAuthHeaders } from '@/utils/api'
import styles from './UserDropdown.module.css'

interface UserProfile {
  full_name?: string
  preferred_job_titles?: string[]
  skills?: Array<{
    name?: string
    description?: string
    [key: string]: any
  }>
  experience_summary?: Array<{
    role?: string
    company?: string
    [key: string]: any
  }>
  linkedin_data?: {
    profile_picture?: string
    headline?: string
    [key: string]: any
  }
}

export default function UserDropdown() {
  const [isOpen, setIsOpen] = useState(false)
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)
  const { user, logout } = useAuth()
  const router = useRouter()

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  // Fetch user profile data
  useEffect(() => {
    if (user && isOpen) {
      fetchProfile()
    }
  }, [user, isOpen])

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        dropdownRef.current && 
        triggerRef.current &&
        !dropdownRef.current.contains(event.target as Node) &&
        !triggerRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false)
      }
    }

    if (isOpen) {
      // Use setTimeout to avoid immediate closure
      setTimeout(() => {
        document.addEventListener('mousedown', handleClickOutside)
      }, 0)
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [isOpen])

  const fetchProfile = async () => {
    if (!user) return
    
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/api/job-application/profile`, {
        headers: getAuthHeaders()
      })
      
      if (response.ok) {
        const data = await response.json()
        setProfile(data)
      }
    } catch (error) {
      console.error('Error fetching profile:', error)
    } finally {
      setLoading(false)
    }
  }

  const getUserInitials = () => {
    if (!user) return 'U'
    const nameToUse = profile?.full_name || user.name
    const names = nameToUse.split(' ')
    if (names.length >= 2) {
      return (names[0][0] + names[1][0]).toUpperCase()
    }
    return nameToUse.substring(0, 2).toUpperCase()
  }

  const getUserName = () => {
    if (profile?.full_name) {
      return profile.full_name
    }
    return user?.name || 'User'
  }

  const getUserProfession = () => {
    // Try to get from current experience
    if (profile?.experience_summary && profile.experience_summary.length > 0) {
      const latestExperience = profile.experience_summary[0]
      if (latestExperience.role) {
        return latestExperience.role
      }
    }
    
    // Try to get from preferred job titles
    if (profile?.preferred_job_titles && profile.preferred_job_titles.length > 0) {
      return profile.preferred_job_titles[0]
    }
    
    // Try to get from LinkedIn headline
    if (profile?.linkedin_data?.headline) {
      return profile.linkedin_data.headline
    }
    
    return 'Professional'
  }

  const getUserSpecialties = () => {
    if (profile?.skills && profile.skills.length > 0) {
      const skillNames = profile.skills
        .map(skill => (typeof skill === 'string' ? skill : skill?.name))
        .filter(Boolean)
        .slice(0, 2)
      return skillNames.length > 0 ? skillNames.join(' & ') : null
    }
    return null
  }

  const getProfilePicture = () => {
    if (profile?.linkedin_data?.profile_picture) {
      return profile.linkedin_data.profile_picture
    }
    return null
  }

  const handleSignOut = () => {
    setIsOpen(false)
    logout()
    router.push('/')
  }

  const handleViewProfile = () => {
    setIsOpen(false)
    router.push('/dashboard/profile')
  }

  if (!user) return null

  const profilePicture = getProfilePicture()
  const userName = getUserName()
  const profession = getUserProfession()
  const specialties = getUserSpecialties()

  return (
    <div className={styles.dropdownContainer}>
      <button
        ref={triggerRef}
        className={styles.triggerButton}
        onClick={(e) => {
          e.preventDefault()
          e.stopPropagation()
          setIsOpen(prev => !prev)
        }}
        aria-label="User menu"
        aria-expanded={isOpen}
        type="button"
      >
        <div className={styles.avatar}>
          {profilePicture ? (
            <img src={profilePicture} alt={userName} className={styles.avatarImage} />
          ) : (
            <span>{getUserInitials()}</span>
          )}
        </div>
        <span className={styles.userName}>{user.name}</span>
        <ChevronUp 
          size={16} 
          className={`${styles.chevron} ${isOpen ? styles.chevronOpen : ''}`}
        />
      </button>

      {isOpen && (
        <div 
          ref={dropdownRef}
          className={styles.dropdown} 
          onClick={(e) => e.stopPropagation()}
        >
          {/* User Profile Section */}
          <div className={styles.profileSection}>
            <div className={styles.profilePicture}>
              {profilePicture ? (
                <img src={profilePicture} alt={userName} className={styles.profileImage} />
              ) : (
                <div className={styles.profileAvatar}>
                  {getUserInitials()}
                </div>
              )}
            </div>
            <div className={styles.profileInfo}>
              <div className={styles.profileName}>
                {userName}
                <Shield size={14} className={styles.verifiedBadge} />
              </div>
              <div className={styles.profileProfession}>{profession}</div>
              {specialties && (
                <div className={styles.profileSpecialties}>{specialties}</div>
              )}
            </div>
            <button
              className={styles.viewProfileButton}
              onClick={handleViewProfile}
            >
              View profile
            </button>
          </div>

          {/* Divider */}
          <div className={styles.divider}></div>

          {/* Account Section */}
          <div className={styles.menuSection}>
            <div className={styles.sectionTitle}>Account</div>
            <Link
              href="/dashboard/profile"
              className={styles.menuItem}
              onClick={() => setIsOpen(false)}
            >
              <User size={18} />
              <span>Profile</span>
            </Link>
            <Link
              href="/dashboard/settings"
              className={styles.menuItem}
              onClick={() => setIsOpen(false)}
            >
              <Settings size={18} />
              <span>Settings & Privacy</span>
            </Link>
          </div>

          {/* Divider */}
          <div className={styles.divider}></div>

          {/* Upgrade Section */}
          <div className={styles.menuSection}>
            <Link
              href="/dashboard/settings?tab=plan"
              className={styles.menuItem}
              onClick={() => setIsOpen(false)}
            >
              <Crown size={18} />
              <span>Upgrade Plan</span>
            </Link>
          </div>

          {/* Divider */}
          <div className={styles.divider}></div>

          {/* Sign Out */}
          <button
            className={styles.signOutButton}
            onClick={handleSignOut}
          >
            <LogOut size={18} />
            <span>Sign Out</span>
          </button>
        </div>
      )}
    </div>
  )
}

