'use client'

import { useState } from 'react'
import { Linkedin, Loader2, CheckCircle, Upload, FileText } from 'lucide-react'
import styles from './LinkedInConnection.module.css'

interface LinkedInConnectionProps {
  profile: any
  onProfileUpdate: (profile: any) => void
}

export default function LinkedInConnection({ profile, onProfileUpdate }: LinkedInConnectionProps) {
  const [linkedinData, setLinkedinData] = useState('')
  const [parsing, setParsing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [parsedData, setParsedData] = useState<any>(null)

  const handleParseLinkedIn = async () => {
    if (!linkedinData.trim()) {
      setError('Please provide LinkedIn profile data')
      return
    }

    setParsing(true)
    setError(null)
    setSuccess(null)

    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/profile/parse-linkedin`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            linkedin_data: linkedinData,
            update_profile: true
          })
        }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to parse LinkedIn profile')
      }

      const result = await response.json()
      setParsedData(result.parsed_data)
      setSuccess('LinkedIn profile parsed successfully!')
      
      // Reload profile
      const profileResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/profile`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )
      if (profileResponse.ok) {
        const updatedProfile = await profileResponse.json()
        onProfileUpdate(updatedProfile)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to parse LinkedIn profile')
    } finally {
      setParsing(false)
    }
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <Linkedin size={24} className={styles.icon} />
        <h2>LinkedIn Connection</h2>
        <p>Import your LinkedIn profile data to automatically populate your profile</p>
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

      <div className={styles.content}>
        <div className={styles.instructions}>
          <h3>How to import your LinkedIn profile:</h3>
          <ol>
            <li>Go to your LinkedIn profile page</li>
            <li>Copy the entire page content (Ctrl+A / Cmd+A, then Ctrl+C / Cmd+C)</li>
            <li>Paste it in the text area below</li>
            <li>Click "Parse LinkedIn Profile"</li>
          </ol>
        </div>

        <div className={styles.inputSection}>
          <label>
            <FileText size={16} />
            LinkedIn Profile Data
          </label>
          <textarea
            value={linkedinData}
            onChange={(e) => setLinkedinData(e.target.value)}
            placeholder="Paste your LinkedIn profile content here..."
            rows={12}
            className={styles.textarea}
          />
        </div>

        <button
          onClick={handleParseLinkedIn}
          className={styles.parseButton}
          disabled={parsing || !linkedinData.trim()}
        >
          {parsing ? (
            <>
              <Loader2 size={18} className={styles.spinner} />
              Parsing...
            </>
          ) : (
            <>
              <Upload size={18} />
              Parse LinkedIn Profile
            </>
          )}
        </button>

        {parsedData && (
          <div className={styles.parsedData}>
            <h3>Parsed Information:</h3>
            <div className={styles.parsedContent}>
              <div className={styles.parsedItem}>
                <strong>Name:</strong> {parsedData.full_name || 'N/A'}
              </div>
              <div className={styles.parsedItem}>
                <strong>Location:</strong> {parsedData.location || 'N/A'}
              </div>
              <div className={styles.parsedItem}>
                <strong>Skills:</strong> {parsedData.skills?.length || 0} skills found
              </div>
              <div className={styles.parsedItem}>
                <strong>Experience:</strong> {parsedData.experience_summary?.length || 0} positions
              </div>
              <div className={styles.parsedItem}>
                <strong>Education:</strong> {parsedData.education_summary?.length || 0} entries
              </div>
            </div>
          </div>
        )}

        {profile?.linkedin_url && (
          <div className={styles.currentLinkedIn}>
            <h3>Current LinkedIn URL:</h3>
            <a
              href={profile.linkedin_url}
              target="_blank"
              rel="noopener noreferrer"
              className={styles.linkedinLink}
            >
              <Linkedin size={16} />
              {profile.linkedin_url}
            </a>
          </div>
        )}
      </div>
    </div>
  )
}

