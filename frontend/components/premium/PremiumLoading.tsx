'use client'

import { Loader2 } from 'lucide-react'
import styles from './PremiumLoading.module.css'

interface PremiumLoadingProps {
  size?: 'sm' | 'md' | 'lg'
  text?: string
  fullScreen?: boolean
}

export default function PremiumLoading({
  size = 'md',
  text,
  fullScreen = false
}: PremiumLoadingProps) {
  const sizeMap = {
    sm: 24,
    md: 32,
    lg: 48
  }

  if (fullScreen) {
    return (
      <div className={styles.fullScreen}>
        <div className={styles.content}>
          <Loader2 size={sizeMap[size]} className={styles.spinner} />
          {text && <p className={styles.text}>{text}</p>}
        </div>
      </div>
    )
  }

  return (
    <div className={styles.inline}>
      <Loader2 size={sizeMap[size]} className={styles.spinner} />
      {text && <span className={styles.text}>{text}</span>}
    </div>
  )
}

