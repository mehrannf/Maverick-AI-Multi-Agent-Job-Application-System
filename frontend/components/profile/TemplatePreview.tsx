'use client'

import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { FileText, Download, RefreshCw, Eye, EyeOff } from 'lucide-react'
import styles from './TemplatePreview.module.css'

interface TemplatePreviewProps {
  profile: any
}

export default function TemplatePreview({ profile }: TemplatePreviewProps) {
  const [cvPreview, setCvPreview] = useState<string | null>(null)
  const [coverLetterPreview, setCoverLetterPreview] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [expanded, setExpanded] = useState({ cv: true, coverLetter: true })

  useEffect(() => {
    loadPreviews()
  }, [profile])

  const loadPreviews = async () => {
    try {
      setLoading(true)
      setError(null)
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/templates/preview`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (response.ok) {
        const data = await response.json()
        setCvPreview(data.cv?.rendered_content || null)
        setCoverLetterPreview(data.cover_letter?.rendered_content || null)
      } else {
        const errorData = await response.json().catch(() => ({ detail: 'Failed to load previews' }))
        setError(errorData.detail || 'Failed to load template previews')
      }
    } catch (err) {
      setError('Failed to load template previews')
      console.error('Error loading previews:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = (content: string, filename: string) => {
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${filename}.md`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <div className={styles.container}>
        <div className={styles.loading}>
          <RefreshCw className={styles.spinner} />
          <p>Loading template previews...</p>
        </div>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <FileText size={24} className={styles.icon} />
        <div>
          <h2>Template Previews</h2>
          <p>See how your templates look with your actual data</p>
        </div>
        <button onClick={loadPreviews} className={styles.refreshButton}>
          <RefreshCw size={18} />
          Refresh
        </button>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          {error}
        </div>
      )}

      {!cvPreview && !coverLetterPreview && !error && (
        <div className={styles.emptyState}>
          <FileText size={48} />
          <p>No templates uploaded yet. Upload templates in the "My documents" section above.</p>
        </div>
      )}

      {/* CV Preview */}
      {cvPreview && (
        <div className={styles.previewCard}>
          <div className={styles.previewHeader}>
            <h3>CV Preview</h3>
            <div className={styles.previewActions}>
              <button
                className={styles.actionButton}
                onClick={() => setExpanded({ ...expanded, cv: !expanded.cv })}
                title={expanded.cv ? 'Collapse' : 'Expand'}
              >
                {expanded.cv ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
              <button
                className={styles.actionButton}
                onClick={() => handleDownload(cvPreview, 'CV-Preview')}
                title="Download"
              >
                <Download size={18} />
              </button>
            </div>
          </div>
          {expanded.cv && (
            <div className={styles.previewContent}>
              <ReactMarkdown>{cvPreview}</ReactMarkdown>
            </div>
          )}
        </div>
      )}

      {/* Cover Letter Preview */}
      {coverLetterPreview && (
        <div className={styles.previewCard}>
          <div className={styles.previewHeader}>
            <h3>Cover Letter Preview</h3>
            <div className={styles.previewActions}>
              <button
                className={styles.actionButton}
                onClick={() => setExpanded({ ...expanded, coverLetter: !expanded.coverLetter })}
                title={expanded.coverLetter ? 'Collapse' : 'Expand'}
              >
                {expanded.coverLetter ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
              <button
                className={styles.actionButton}
                onClick={() => handleDownload(coverLetterPreview, 'CoverLetter-Preview')}
                title="Download"
              >
                <Download size={18} />
              </button>
            </div>
          </div>
          {expanded.coverLetter && (
            <div className={styles.previewContent}>
              <ReactMarkdown>{coverLetterPreview}</ReactMarkdown>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

