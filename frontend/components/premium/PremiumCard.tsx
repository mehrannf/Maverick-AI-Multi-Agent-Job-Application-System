'use client'

import { ReactNode } from 'react'
import styles from './PremiumCard.module.css'

interface PremiumCardProps {
  children: ReactNode
  className?: string
  variant?: 'default' | 'glass' | 'gradient' | 'elevated'
  hover?: boolean
  onClick?: () => void
}

export default function PremiumCard({
  children,
  className = '',
  variant = 'default',
  hover = false,
  onClick
}: PremiumCardProps) {
  return (
    <div
      className={`${styles.card} ${styles[variant]} ${hover ? styles.hover : ''} ${className}`}
      onClick={onClick}
    >
      {children}
    </div>
  )
}

