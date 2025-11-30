'use client'

import { ReactNode, useState } from 'react'
import styles from './PremiumTooltip.module.css'

interface PremiumTooltipProps {
  children: ReactNode
  content: string
  position?: 'top' | 'bottom' | 'left' | 'right'
}

export default function PremiumTooltip({
  children,
  content,
  position = 'top'
}: PremiumTooltipProps) {
  const [isVisible, setIsVisible] = useState(false)

  return (
    <div
      className={styles.tooltipWrapper}
      onMouseEnter={() => setIsVisible(true)}
      onMouseLeave={() => setIsVisible(false)}
    >
      {children}
      {isVisible && (
        <div className={`${styles.tooltip} ${styles[position]}`}>
          {content}
        </div>
      )}
    </div>
  )
}

