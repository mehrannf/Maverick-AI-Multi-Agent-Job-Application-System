'use client'

import { ReactNode } from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'
import PremiumCard from './PremiumCard'
import styles from './PremiumStatsCard.module.css'

interface PremiumStatsCardProps {
  title: string
  value: string | number
  change?: {
    value: number
    isPositive: boolean
  }
  icon?: ReactNode
  variant?: 'default' | 'gradient'
}

export default function PremiumStatsCard({
  title,
  value,
  change,
  icon,
  variant = 'default'
}: PremiumStatsCardProps) {
  return (
    <PremiumCard variant={variant} hover className={styles.statsCard}>
      {icon && <div className={styles.icon}>{icon}</div>}
      <div className={styles.content}>
        <h3 className={styles.title}>{title}</h3>
        <div className={styles.value}>{value}</div>
        {change && (
          <div className={`${styles.change} ${change.isPositive ? styles.positive : styles.negative}`}>
            {change.isPositive ? (
              <TrendingUp size={16} />
            ) : (
              <TrendingDown size={16} />
            )}
            <span>{Math.abs(change.value)}%</span>
          </div>
        )}
      </div>
    </PremiumCard>
  )
}

