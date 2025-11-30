'use client'

import { useEffect } from 'react'
import { CheckCircle, XCircle, AlertCircle, Info, X } from 'lucide-react'
import styles from './PremiumToast.module.css'

export interface Toast {
  id: string
  message: string
  type?: 'success' | 'error' | 'warning' | 'info'
  duration?: number
}

interface PremiumToastProps {
  toast: Toast
  onClose: (id: string) => void
}

export default function PremiumToast({ toast, onClose }: PremiumToastProps) {
  useEffect(() => {
    if (toast.duration && toast.duration > 0) {
      const timer = setTimeout(() => {
        onClose(toast.id)
      }, toast.duration)
      return () => clearTimeout(timer)
    }
  }, [toast, onClose])

  const icons = {
    success: CheckCircle,
    error: XCircle,
    warning: AlertCircle,
    info: Info
  }

  const Icon = icons[toast.type || 'info']

  return (
    <div className={`${styles.toast} ${styles[toast.type || 'info']} animate-slideUp`}>
      <div className={styles.content}>
        <Icon size={20} className={styles.icon} />
        <span className={styles.message}>{toast.message}</span>
      </div>
      <button
        className={styles.closeButton}
        onClick={() => onClose(toast.id)}
        aria-label="Close"
      >
        <X size={16} />
      </button>
    </div>
  )
}

