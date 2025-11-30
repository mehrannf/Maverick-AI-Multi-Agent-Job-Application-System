'use client'

import { ReactNode, useState } from 'react'
import { X, Menu } from 'lucide-react'
import styles from './PremiumSidebar.module.css'

interface PremiumSidebarProps {
  children: ReactNode
  isOpen?: boolean
  onClose?: () => void
  title?: string
  variant?: 'default' | 'glass'
}

export default function PremiumSidebar({
  children,
  isOpen = true,
  onClose,
  title,
  variant = 'default'
}: PremiumSidebarProps) {
  return (
    <>
      <aside className={`${styles.sidebar} ${styles[variant]} ${isOpen ? styles.open : styles.closed}`}>
        {title && (
          <div className={styles.header}>
            <h2 className={styles.title}>{title}</h2>
            {onClose && (
              <button className={styles.closeButton} onClick={onClose}>
                <X size={20} />
              </button>
            )}
          </div>
        )}
        <div className={styles.content}>
          {children}
        </div>
      </aside>
      {isOpen && onClose && <div className={styles.overlay} onClick={onClose} />}
    </>
  )
}

