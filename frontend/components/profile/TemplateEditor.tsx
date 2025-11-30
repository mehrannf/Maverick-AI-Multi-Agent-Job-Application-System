'use client'

import { useState } from 'react'
import { Save, X, Loader2 } from 'lucide-react'
import styles from './TemplateEditor.module.css'

interface TemplateEditorProps {
  template: any
  templateType: 'cv' | 'cover_letter' | 'email'
  onClose: () => void
}

export default function TemplateEditor({ template, templateType, onClose }: TemplateEditorProps) {
  const [content, setContent] = useState(template.content || '')
  const [name, setName] = useState(template.name || '')
  const [description, setDescription] = useState(template.description || '')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const handleSave = async () => {
    setSaving(true)
    setError(null)
    setSuccess(null)

    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      const endpoint = templateType === 'cv'
        ? `${apiUrl}/api/job-application/cv-templates/${template.id}`
        : `${apiUrl}/api/job-application/document-templates/${template.id}`

      const response = await fetch(endpoint, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          name,
          description,
          content
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to update template')
      }

      setSuccess('Template updated successfully!')
      setTimeout(() => {
        onClose()
      }, 1500)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update template')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div>
          <h2>Edit Template</h2>
          <p>{templateType === 'cv' ? 'CV' : templateType === 'cover_letter' ? 'Cover Letter' : 'Email'} Template</p>
        </div>
        <button onClick={onClose} className={styles.closeButton}>
          <X size={20} />
        </button>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          {error}
        </div>
      )}

      {success && (
        <div className={styles.successMessage}>
          {success}
        </div>
      )}

      <div className={styles.form}>
        <div className={styles.formGroup}>
          <label>Template Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Template name"
          />
        </div>

        <div className={styles.formGroup}>
          <label>Description</label>
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Template description"
          />
        </div>

        <div className={styles.formGroup}>
          <label>Template Content</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Template content..."
            rows={20}
            className={styles.textarea}
          />
        </div>

        <div className={styles.actions}>
          <button onClick={onClose} className={styles.cancelButton}>
            Cancel
          </button>
          <button onClick={handleSave} className={styles.saveButton} disabled={saving}>
            {saving ? (
              <>
                <Loader2 size={18} className={styles.spinner} />
                Saving...
              </>
            ) : (
              <>
                <Save size={18} />
                Save Template
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

