'use client'

import { useState, useEffect } from 'react'
import { History, Clock, FileText, Download, Eye } from 'lucide-react'
import styles from './VersionHistory.module.css'

export default function VersionHistory() {
  const [history, setHistory] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedItem, setSelectedItem] = useState<any | null>(null)

  useEffect(() => {
    loadHistory()
  }, [])

  const loadHistory = async () => {
    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      // Load CVs with version history
      const cvsResponse = await fetch(
        `${apiUrl}/api/job-application/cvs`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      // Load generated documents
      const docsResponse = await fetch(
        `${apiUrl}/api/job-application/documents`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      const cvs = cvsResponse.ok ? await cvsResponse.json() : []
      const docs = docsResponse.ok ? await docsResponse.json() : []

      // Combine and sort by date
      const allItems = [
        ...cvs.map((cv: any) => ({
          ...cv,
          type: 'cv',
          date: cv.updated_at || cv.created_at
        })),
        ...docs.map((doc: any) => ({
          ...doc,
          type: doc.document_type,
          date: doc.updated_at || doc.created_at
        }))
      ].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())

      setHistory(allItems)
    } catch (err) {
      console.error('Error loading history:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className={styles.loading}>
        <div className={styles.spinner} />
        <p>Loading version history...</p>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <History size={24} className={styles.icon} />
        <div>
          <h2>Version History</h2>
          <p>View and manage versions of your CVs and documents</p>
        </div>
      </div>

      {history.length === 0 ? (
        <div className={styles.emptyState}>
          <FileText size={48} />
          <p>No version history yet. Create your first document!</p>
        </div>
      ) : (
        <div className={styles.historyList}>
          {history.map((item) => (
            <div key={`${item.type}-${item.id}`} className={styles.historyItem}>
              <div className={styles.historyHeader}>
                <div className={styles.historyInfo}>
                  <div className={styles.historyType}>
                    <FileText size={16} />
                    <span className={styles.typeLabel}>
                      {item.type === 'cv' ? 'CV' : item.type === 'cover_letter' ? 'Cover Letter' : 'Email'}
                    </span>
                  </div>
                  <h3>{item.name}</h3>
                  <div className={styles.historyMeta}>
                    <span className={styles.date}>
                      <Clock size={14} />
                      {new Date(item.date).toLocaleString()}
                    </span>
                    {item.version && (
                      <span className={styles.version}>v{item.version}</span>
                    )}
                  </div>
                </div>
                <div className={styles.historyActions}>
                  <button
                    className={styles.actionButton}
                    onClick={() => setSelectedItem(item)}
                    title="View"
                  >
                    <Eye size={16} />
                  </button>
                  <button
                    className={styles.actionButton}
                    title="Download"
                  >
                    <Download size={16} />
                  </button>
                </div>
              </div>
              {item.is_tailored && (
                <div className={styles.badge}>Tailored for Job #{item.job_id}</div>
              )}
            </div>
          ))}
        </div>
      )}

      {selectedItem && (
        <div className={styles.modal}>
          <div className={styles.modalContent}>
            <div className={styles.modalHeader}>
              <h3>{selectedItem.name}</h3>
              <button onClick={() => setSelectedItem(null)} className={styles.closeButton}>
                ×
              </button>
            </div>
            <div className={styles.modalBody}>
              <pre className={styles.contentPreview}>
                {selectedItem.content?.substring(0, 1000)}
                {selectedItem.content?.length > 1000 && '...'}
              </pre>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

