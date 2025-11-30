'use client'

import { useState, useEffect } from 'react'
import { Save, User, MapPin, Phone, Link as LinkIcon, Github, Briefcase, GraduationCap, Loader2, Plus, X } from 'lucide-react'
import styles from './ProfileEditor.module.css'

interface ProfileEditorProps {
  profile: any
  onProfileUpdate: (profile: any) => void
}

export default function ProfileEditor({ profile, onProfileUpdate }: ProfileEditorProps) {
  const [formData, setFormData] = useState({
    full_name: '',
    phone: '',
    location: '',
    linkedin_url: '',
    portfolio_url: '',
    github_url: '',
    professional_summary: '',
    skills: [] as string[],
    preferred_job_titles: [] as string[],
    preferred_locations: [] as string[],
    preferred_salary_range: '',
    auto_generate_cv: true,
    auto_generate_cover_letter: true,
    auto_generate_email: true
  })
  const [newSkill, setNewSkill] = useState('')
  const [newJobTitle, setNewJobTitle] = useState('')
  const [newLocation, setNewLocation] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    if (profile) {
      setFormData({
        full_name: profile.full_name || '',
        phone: profile.phone || '',
        location: profile.location || '',
        linkedin_url: profile.linkedin_url || '',
        portfolio_url: profile.portfolio_url || '',
        github_url: profile.github_url || '',
        professional_summary: profile.professional_summary || '',
        skills: profile.skills || [],
        preferred_job_titles: profile.preferred_job_titles || [],
        preferred_locations: profile.preferred_locations || [],
        preferred_salary_range: profile.preferred_salary_range || '',
        auto_generate_cv: profile.auto_generate_cv ?? true,
        auto_generate_cover_letter: profile.auto_generate_cover_letter ?? true,
        auto_generate_email: profile.auto_generate_email ?? true
      })
    }
  }, [profile])

  const handleSave = async () => {
    setSaving(true)
    setError(null)
    setSuccess(null)

    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/profile`,
        {
          method: 'PUT',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(formData)
        }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to update profile')
      }

      const updatedProfile = await response.json()
      onProfileUpdate(updatedProfile)
      setSuccess('Profile updated successfully!')
      setTimeout(() => setSuccess(null), 3000)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update profile')
    } finally {
      setSaving(false)
    }
  }

  const addSkill = () => {
    if (newSkill.trim() && !formData.skills.includes(newSkill.trim())) {
      setFormData({
        ...formData,
        skills: [...formData.skills, newSkill.trim()]
      })
      setNewSkill('')
    }
  }

  const removeSkill = (skill: string) => {
    setFormData({
      ...formData,
      skills: formData.skills.filter(s => s !== skill)
    })
  }

  const addJobTitle = () => {
    if (newJobTitle.trim() && !formData.preferred_job_titles.includes(newJobTitle.trim())) {
      setFormData({
        ...formData,
        preferred_job_titles: [...formData.preferred_job_titles, newJobTitle.trim()]
      })
      setNewJobTitle('')
    }
  }

  const removeJobTitle = (title: string) => {
    setFormData({
      ...formData,
      preferred_job_titles: formData.preferred_job_titles.filter(t => t !== title)
    })
  }

  const addLocation = () => {
    if (newLocation.trim() && !formData.preferred_locations.includes(newLocation.trim())) {
      setFormData({
        ...formData,
        preferred_locations: [...formData.preferred_locations, newLocation.trim()]
      })
      setNewLocation('')
    }
  }

  const removeLocation = (location: string) => {
    setFormData({
      ...formData,
      preferred_locations: formData.preferred_locations.filter(l => l !== location)
    })
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Edit Profile</h2>
        <p>Manage your professional profile information</p>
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
        {/* Personal Information */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Personal Information</h3>
          <div className={styles.formGrid}>
            <div className={styles.formGroup}>
              <label>
                <User size={16} />
                Full Name
              </label>
              <input
                type="text"
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                placeholder="John Doe"
              />
            </div>

            <div className={styles.formGroup}>
              <label>
                <Phone size={16} />
                Phone
              </label>
              <input
                type="tel"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                placeholder="+1 (555) 123-4567"
              />
            </div>

            <div className={styles.formGroup}>
              <label>
                <MapPin size={16} />
                Location
              </label>
              <input
                type="text"
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                placeholder="San Francisco, CA"
              />
            </div>
          </div>
        </section>

        {/* Links */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Links</h3>
          <div className={styles.formGrid}>
            <div className={styles.formGroup}>
              <label>
                <LinkIcon size={16} />
                LinkedIn URL
              </label>
              <input
                type="url"
                value={formData.linkedin_url}
                onChange={(e) => setFormData({ ...formData, linkedin_url: e.target.value })}
                placeholder="https://linkedin.com/in/yourprofile"
              />
            </div>

            <div className={styles.formGroup}>
              <label>
                <LinkIcon size={16} />
                Portfolio URL
              </label>
              <input
                type="url"
                value={formData.portfolio_url}
                onChange={(e) => setFormData({ ...formData, portfolio_url: e.target.value })}
                placeholder="https://yourportfolio.com"
              />
            </div>

            <div className={styles.formGroup}>
              <label>
                <Github size={16} />
                GitHub URL
              </label>
              <input
                type="url"
                value={formData.github_url}
                onChange={(e) => setFormData({ ...formData, github_url: e.target.value })}
                placeholder="https://github.com/yourusername"
              />
            </div>
          </div>
        </section>

        {/* Professional Summary */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Professional Summary</h3>
          <div className={styles.formGroup}>
            <textarea
              value={formData.professional_summary}
              onChange={(e) => setFormData({ ...formData, professional_summary: e.target.value })}
              placeholder="Write a brief summary of your professional background and expertise..."
              rows={6}
              className={styles.textarea}
            />
          </div>
        </section>

        {/* Skills */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Skills</h3>
          <div className={styles.tagInput}>
            <input
              type="text"
              value={newSkill}
              onChange={(e) => setNewSkill(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addSkill())}
              placeholder="Add a skill and press Enter"
            />
            <button onClick={addSkill} className={styles.addButton}>
              <Plus size={16} />
            </button>
          </div>
          <div className={styles.tags}>
            {formData.skills.map((skill, idx) => (
              <span key={idx} className={styles.tag}>
                {skill}
                <button onClick={() => removeSkill(skill)} className={styles.tagRemove}>
                  <X size={14} />
                </button>
              </span>
            ))}
          </div>
        </section>

        {/* Preferences */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Job Preferences</h3>
          
          <div className={styles.formGroup}>
            <label>Preferred Job Titles</label>
            <div className={styles.tagInput}>
              <input
                type="text"
                value={newJobTitle}
                onChange={(e) => setNewJobTitle(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addJobTitle())}
                placeholder="e.g., Software Engineer"
              />
              <button onClick={addJobTitle} className={styles.addButton}>
                <Plus size={16} />
              </button>
            </div>
            <div className={styles.tags}>
              {formData.preferred_job_titles.map((title, idx) => (
                <span key={idx} className={styles.tag}>
                  {title}
                  <button onClick={() => removeJobTitle(title)} className={styles.tagRemove}>
                    <X size={14} />
                  </button>
                </span>
              ))}
            </div>
          </div>

          <div className={styles.formGroup}>
            <label>Preferred Locations</label>
            <div className={styles.tagInput}>
              <input
                type="text"
                value={newLocation}
                onChange={(e) => setNewLocation(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addLocation())}
                placeholder="e.g., Remote, San Francisco"
              />
              <button onClick={addLocation} className={styles.addButton}>
                <Plus size={16} />
              </button>
            </div>
            <div className={styles.tags}>
              {formData.preferred_locations.map((location, idx) => (
                <span key={idx} className={styles.tag}>
                  {location}
                  <button onClick={() => removeLocation(location)} className={styles.tagRemove}>
                    <X size={14} />
                  </button>
                </span>
              ))}
            </div>
          </div>

          <div className={styles.formGroup}>
            <label>Preferred Salary Range</label>
            <input
              type="text"
              value={formData.preferred_salary_range}
              onChange={(e) => setFormData({ ...formData, preferred_salary_range: e.target.value })}
              placeholder="e.g., $100k - $150k"
            />
          </div>
        </section>

        {/* Auto-Generation Settings */}
        <section className={styles.section}>
          <h3 className={styles.sectionTitle}>Auto-Generation Settings</h3>
          <div className={styles.checkboxGroup}>
            <label className={styles.checkbox}>
              <input
                type="checkbox"
                checked={formData.auto_generate_cv}
                onChange={(e) => setFormData({ ...formData, auto_generate_cv: e.target.checked })}
              />
              <span>Auto-generate CV</span>
            </label>
            <label className={styles.checkbox}>
              <input
                type="checkbox"
                checked={formData.auto_generate_cover_letter}
                onChange={(e) => setFormData({ ...formData, auto_generate_cover_letter: e.target.checked })}
              />
              <span>Auto-generate Cover Letter</span>
            </label>
            <label className={styles.checkbox}>
              <input
                type="checkbox"
                checked={formData.auto_generate_email}
                onChange={(e) => setFormData({ ...formData, auto_generate_email: e.target.checked })}
              />
              <span>Auto-generate Email</span>
            </label>
          </div>
        </section>

        <div className={styles.actions}>
          <button onClick={handleSave} className={styles.saveButton} disabled={saving}>
            {saving ? (
              <>
                <Loader2 size={18} className={styles.spinner} />
                Saving...
              </>
            ) : (
              <>
                <Save size={18} />
                Save Changes
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

