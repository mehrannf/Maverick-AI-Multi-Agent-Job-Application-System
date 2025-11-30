'use client'

import styles from './LoadingSkeleton.module.css'

interface SkeletonProps {
  width?: string | number
  height?: string | number
  borderRadius?: string
  className?: string
  style?: React.CSSProperties
}

export function Skeleton({ width, height, borderRadius, className, style }: SkeletonProps) {
  return (
    <div
      className={`${styles.skeleton} ${className || ''}`}
      style={{
        width: width || '100%',
        height: height || '1rem',
        borderRadius: borderRadius || '4px',
        ...style,
      }}
    />
  )
}

export function MessageSkeleton() {
  return (
    <div className={styles.messageSkeleton}>
      <Skeleton width={40} height={40} borderRadius="50%" />
      <div className={styles.messageContent}>
        <Skeleton width="60%" height={16} />
        <Skeleton width="80%" height={16} className={styles.skeletonLine} />
        <Skeleton width="40%" height={16} className={styles.skeletonLine} />
      </div>
    </div>
  )
}

export function ChatListSkeleton({ count = 5 }: { count?: number }) {
  return (
    <>
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className={styles.chatItemSkeleton}>
          <Skeleton width={20} height={20} borderRadius="4px" />
          <Skeleton width="70%" height={16} />
        </div>
      ))}
    </>
  )
}

export function SidebarSkeleton() {
  return (
    <div className={styles.sidebarSkeleton}>
      <Skeleton width="80%" height={24} style={{ marginBottom: '16px' }} />
      <Skeleton width="100%" height={40} style={{ marginBottom: '24px' }} />
      <div className={styles.chatListSkeleton}>
        <ChatListSkeleton count={8} />
      </div>
    </div>
  )
}

