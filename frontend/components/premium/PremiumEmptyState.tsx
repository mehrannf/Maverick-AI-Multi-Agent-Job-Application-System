'use client'

import { ReactNode } from 'react'
import styles from './PremiumEmptyState.module.css'

interface PremiumEmptyStateProps {
  icon?: ReactNode
  title: string
  description?: string
  action?: ReactNode
}

export default function PremiumEmptyState({
  icon,
  title,
  description,
  action
}: PremiumEmptyStateProps) {
  return (
    <div className={styles.emptyState}>
      {icon && <div className={styles.icon}>{icon}</div>}
      <h3 className={styles.title}>{title}</h3>
      {description && <p className={styles.description}>{description}</p>}
      {action && <div className={styles.action}>{action}</div>}
    </div>
  )
}

