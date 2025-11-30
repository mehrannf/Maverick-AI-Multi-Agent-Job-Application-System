'use client'

import { useState, useEffect } from 'react'
import { Upload, FileText, Trash2, Download, Edit, Plus, Loader2, CheckCircle } from 'lucide-react'
import styles from './CVManagement.module.css'

export default function CVManagement() {
  const [cvs, setCvs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    loadCVs()
  }, [])

  const loadCVs = async () => {
    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/cvs`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (response.ok) {
        const data = await response.json()
        setCvs(data)
      }
    } catch (err) {
      console.error('Error loading CVs:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setError(null)
    setSuccess(null)

    try {
      const token = localStorage.getItem('maverick_token')
      const formData = new FormData()
      formData.append('file', file)
      formData.append('update_profile', 'true')

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/profile/upload-cv`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`
          },
          body: formData
        }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to upload CV')
      }

      const cvData = await response.json()
      setSuccess('CV uploaded and parsed successfully!')
      loadCVs()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload CV')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  const handleDelete = async (cvId: number) => {
    if (!confirm('Are you sure you want to delete this CV?')) return

    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/cvs/${cvId}`,
        {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (response.ok) {
        setSuccess('CV deleted successfully!')
        loadCVs()
      } else {
        throw new Error('Failed to delete CV')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete CV')
    }
  }

  const handleCreateCV = async () => {
    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/cvs`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            name: 'New CV',
            content: '# New CV\n\nStart editing your CV...',
            content_format: 'markdown',
            is_base_cv: true,
            is_active: true
          })
        }
      )

      if (response.ok) {
        setSuccess('CV created successfully!')
        loadCVs()
      } else {
        throw new Error('Failed to create CV')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create CV')
    }
  }

  if (loading) {
    return (
      <div className={styles.loading}>
        <Loader2 size={32} className={styles.spinner} />
        <p>Loading CVs...</p>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <FileText size={24} className={styles.icon} />
        <div>
          <h2>CV Management</h2>
          <p>Upload, create, and manage your CVs</p>
        </div>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          {error}
        </div>
      )}

      {success && (
        <div className={styles.successMessage}>
          <CheckCircle size={18} />
          {success}
        </div>
      )}

      <div className={styles.actions}>
        <label className={styles.uploadButton}>
          <Upload size={18} />
          Upload CV
          <input
            type="file"
            accept=".txt,.md"
            onChange={handleFileUpload}
            disabled={uploading}
            style={{ display: 'none' }}
          />
        </label>
        <button onClick={handleCreateCV} className={styles.createButton}>
          <Plus size={18} />
          Create New CV
        </button>
      </div>

      <div className={styles.cvList}>
        {cvs.length === 0 ? (
          <div className={styles.emptyState}>
            <FileText size={48} />
            <p>No CVs yet. Upload or create your first CV!</p>
          </div>
        ) : (
          cvs.map((cv) => (
            <div key={cv.id} className={styles.cvCard}>
              <div className={styles.cvHeader}>
                <div>
                  <h3>{cv.name}</h3>
                  <div className={styles.cvMeta}>
                    <span className={cv.is_base_cv ? styles.badge : ''}>
                      {cv.is_base_cv ? 'Base CV' : 'Tailored'}
                    </span>
                    {cv.is_active && <span className={styles.activeBadge}>Active</span>}
                    {cv.job_id && <span className={styles.jobBadge}>Job #{cv.job_id}</span>}
                  </div>
                </div>
                <div className={styles.cvActions}>
                  <button className={styles.actionButton} title="Edit">
                    <Edit size={16} />
                  </button>
                  <button className={styles.actionButton} title="Download">
                    <Download size={16} />
                  </button>
                  <button
                    className={styles.actionButton}
                    onClick={() => handleDelete(cv.id)}
                    title="Delete"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
              <div className={styles.cvContent}>
                <p className={styles.cvPreview}>
                  {cv.content?.substring(0, 200)}...
                </p>
                <div className={styles.cvInfo}>
                  <span>Format: {cv.content_format}</span>
                  <span>Updated: {new Date(cv.updated_at || cv.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

