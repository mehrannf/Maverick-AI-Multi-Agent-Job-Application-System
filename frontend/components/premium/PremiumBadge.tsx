'use client'

import { ReactNode } from 'react'
import styles from './PremiumBadge.module.css'

interface PremiumBadgeProps {
  children: ReactNode
  variant?: 'default' | 'success' | 'error' | 'warning' | 'info' | 'gradient'
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

export default function PremiumBadge({
  children,
  variant = 'default',
  size = 'md',
  className = ''
}: PremiumBadgeProps) {
  return (
    <span className={`${styles.badge} ${styles[variant]} ${styles[size]} ${className}`}>
      {children}
    </span>
  )
}

