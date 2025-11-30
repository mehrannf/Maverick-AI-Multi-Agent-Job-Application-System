'use client'

import { useState, useEffect } from 'react'
import { FileText, Plus, Edit, Trash2, Sparkles, Loader2, CheckCircle } from 'lucide-react'
import TemplateEditor from './TemplateEditor'
import styles from './TemplateManagement.module.css'

export default function TemplateManagement() {
  const [activeTab, setActiveTab] = useState<'cv' | 'cover_letter' | 'email'>('cv')
  const [cvTemplates, setCvTemplates] = useState<any[]>([])
  const [documentTemplates, setDocumentTemplates] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [editingTemplate, setEditingTemplate] = useState<any | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    loadTemplates()
  }, [activeTab])

  const loadTemplates = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      if (activeTab === 'cv') {
        const response = await fetch(
          `${apiUrl}/api/job-application/cv-templates`,
          {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        )
        if (response.ok) {
          const data = await response.json()
          setCvTemplates(data)
        }
      } else {
        const response = await fetch(
          `${apiUrl}/api/job-application/document-templates?template_type=${activeTab === 'cover_letter' ? 'cover_letter' : 'email'}`,
          {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        )
        if (response.ok) {
          const data = await response.json()
          setDocumentTemplates(data)
        }
      }
    } catch (err) {
      console.error('Error loading templates:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateTemplate = async () => {
    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      let endpoint = ''
      let body: any = {}

      if (activeTab === 'cv') {
        endpoint = `${apiUrl}/api/job-application/cv-templates/generate`
        body = {
          style: 'modern',
          sections: ['summary', 'experience', 'education', 'skills']
        }
      } else if (activeTab === 'cover_letter') {
        endpoint = `${apiUrl}/api/job-application/document-templates/generate-cover-letter`
        body = {
          style: 'professional',
          tone: 'formal'
        }
      } else {
        endpoint = `${apiUrl}/api/job-application/document-templates/generate-email`
        body = {
          style: 'professional',
          tone: 'friendly'
        }
      }

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(body)
      })

      if (!response.ok) {
        throw new Error('Failed to generate template')
      }

      setSuccess('Template generated successfully!')
      loadTemplates()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate template')
    }
  }

  const handleDelete = async (templateId: number) => {
    if (!confirm('Are you sure you want to delete this template?')) return

    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      const endpoint = activeTab === 'cv'
        ? `${apiUrl}/api/job-application/cv-templates/${templateId}`
        : `${apiUrl}/api/job-application/document-templates/${templateId}`

      const response = await fetch(endpoint, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })

      if (response.ok) {
        setSuccess('Template deleted successfully!')
        loadTemplates()
      } else {
        throw new Error('Failed to delete template')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete template')
    }
  }

  const templates = activeTab === 'cv' ? cvTemplates : documentTemplates

  if (editingTemplate) {
    return (
      <TemplateEditor
        template={editingTemplate}
        templateType={activeTab}
        onClose={() => {
          setEditingTemplate(null)
          loadTemplates()
        }}
      />
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <FileText size={24} className={styles.icon} />
        <div>
          <h2>Template Management</h2>
          <p>Create and manage templates for CVs, cover letters, and emails</p>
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

      <div className={styles.tabs}>
        <button
          className={`${styles.tab} ${activeTab === 'cv' ? styles.active : ''}`}
          onClick={() => setActiveTab('cv')}
        >
          CV Templates
        </button>
        <button
          className={`${styles.tab} ${activeTab === 'cover_letter' ? styles.active : ''}`}
          onClick={() => setActiveTab('cover_letter')}
        >
          Cover Letter Templates
        </button>
        <button
          className={`${styles.tab} ${activeTab === 'email' ? styles.active : ''}`}
          onClick={() => setActiveTab('email')}
        >
          Email Templates
        </button>
      </div>

      <div className={styles.actions}>
        <button onClick={handleGenerateTemplate} className={styles.generateButton}>
          <Sparkles size={18} />
          Generate AI Template
        </button>
      </div>

      {loading ? (
        <div className={styles.loading}>
          <Loader2 size={32} className={styles.spinner} />
          <p>Loading templates...</p>
        </div>
      ) : templates.length === 0 ? (
        <div className={styles.emptyState}>
          <FileText size={48} />
          <p>No templates yet. Generate your first template!</p>
        </div>
      ) : (
        <div className={styles.templateList}>
          {templates.map((template) => (
            <div key={template.id} className={styles.templateCard}>
              <div className={styles.templateHeader}>
                <div>
                  <h3>{template.name}</h3>
                  <p className={styles.templateDescription}>{template.description || 'No description'}</p>
                </div>
                <div className={styles.templateActions}>
                  <button
                    className={styles.actionButton}
                    onClick={() => setEditingTemplate(template)}
                    title="Edit"
                  >
                    <Edit size={16} />
                  </button>
                  <button
                    className={styles.actionButton}
                    onClick={() => handleDelete(template.id)}
                    title="Delete"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
              <div className={styles.templateMeta}>
                <span>Type: {template.template_type || 'CV'}</span>
                <span>Version: {template.version || '1.0'}</span>
                <span>Updated: {new Date(template.updated_at || template.created_at).toLocaleDateString()}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

