'use client'

import { InputHTMLAttributes, TextareaHTMLAttributes, ReactNode } from 'react'
import styles from './PremiumInput.module.css'

interface PremiumInputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  helperText?: string
  icon?: ReactNode
  fullWidth?: boolean
}

export function PremiumInput({
  label,
  error,
  helperText,
  icon,
  fullWidth = false,
  className = '',
  ...props
}: PremiumInputProps) {
  return (
    <div className={`${styles.inputGroup} ${fullWidth ? styles.fullWidth : ''}`}>
      {label && (
        <label className={styles.label}>
          {label}
        </label>
      )}
      <div className={styles.inputWrapper}>
        {icon && <span className={styles.icon}>{icon}</span>}
        <input
          className={`${styles.input} ${error ? styles.error : ''} ${icon ? styles.withIcon : ''} ${className}`}
          {...props}
        />
      </div>
      {error && <span className={styles.errorText}>{error}</span>}
      {helperText && !error && <span className={styles.helperText}>{helperText}</span>}
    </div>
  )
}

interface PremiumTextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string
  error?: string
  helperText?: string
  fullWidth?: boolean
}

export function PremiumTextarea({
  label,
  error,
  helperText,
  fullWidth = false,
  className = '',
  ...props
}: PremiumTextareaProps) {
  return (
    <div className={`${styles.inputGroup} ${fullWidth ? styles.fullWidth : ''}`}>
      {label && (
        <label className={styles.label}>
          {label}
        </label>
      )}
      <textarea
        className={`${styles.textarea} ${error ? styles.error : ''} ${className}`}
        {...props}
      />
      {error && <span className={styles.errorText}>{error}</span>}
      {helperText && !error && <span className={styles.helperText}>{helperText}</span>}
    </div>
  )
}

