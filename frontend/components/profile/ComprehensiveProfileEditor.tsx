'use client'

import { useState, useEffect } from 'react'
import { Save, Loader2, CheckCircle, XCircle } from 'lucide-react'
import TemplatePreview from './TemplatePreview'
import styles from './ComprehensiveProfileEditor.module.css'

interface ComprehensiveProfileEditorProps {
  profile: any
  onProfileUpdate: (profile: any) => void
}

export default function ComprehensiveProfileEditor({ profile, onProfileUpdate }: ComprehensiveProfileEditorProps) {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['documents', 'profile']))
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  // Profile Information
  const [profileInfo, setProfileInfo] = useState({
    name: '',
    surname: '',
    mobilePhone: '',
    email: '',
    dateOfBirth: '',
    about: ''
  })

  // Previous Jobs
  const [previousJobs, setPreviousJobs] = useState<Array<{
    companyName: string
    titleRole: string
    contractType: string
    from: string
    end: string
    description: string
  }>>([])

  // Education
  const [education, setEducation] = useState<Array<{
    universityName: string
    degree: string
    areaOfStudy: string
    from: string
    end: string
  }>>([])

  // Projects
  const [projects, setProjects] = useState<Array<{
    name: string
    description: string
  }>>([])

  // Skills
  const [skills, setSkills] = useState<Array<{
    name: string
    description: string
  }>>([])

  // Certifications
  const [certifications, setCertifications] = useState<Array<{
    name: string
    issuer: string
    date: string
    description: string
  }>>([])

  // Load profile data
  useEffect(() => {
    if (profile) {
      // Profile Information
      setProfileInfo({
        name: profile.first_name || profile.name || '',
        surname: profile.last_name || profile.surname || '',
        mobilePhone: profile.mobile_phone || profile.phone || '',
        email: profile.email || '',
        dateOfBirth: profile.date_of_birth || '',
        about: profile.about || profile.professional_summary || ''
      })

      // Previous Jobs
      if (profile.experience_summary && Array.isArray(profile.experience_summary)) {
        setPreviousJobs(profile.experience_summary.map((exp: any) => ({
          companyName: exp.company_name || exp.company || '',
          titleRole: exp.title_role || exp.title || '',
          contractType: exp.contract_type || exp.type || '',
          from: exp.from || '',
          end: exp.end || '',
          description: exp.description || ''
        })))
      }

      // Education
      if (profile.education_summary && Array.isArray(profile.education_summary)) {
        setEducation(profile.education_summary.map((edu: any) => ({
          universityName: edu.university_name || edu.university || '',
          degree: edu.degree || '',
          areaOfStudy: edu.area_of_study || edu.field || '',
          from: edu.from || '',
          end: edu.end || ''
        })))
      }

      // Projects
      if (profile.projects && Array.isArray(profile.projects)) {
        setProjects(profile.projects.map((proj: any) => ({
          name: proj.name || '',
          description: proj.description || ''
        })))
      }

      // Skills
      if (profile.skills) {
        if (Array.isArray(profile.skills)) {
          // Check if skills are objects or strings
          if (profile.skills.length > 0 && typeof profile.skills[0] === 'object') {
            setSkills(profile.skills.map((skill: any) => ({
              name: skill.name || skill || '',
              description: skill.description || ''
            })))
          } else {
            // Convert string array to object array
            setSkills(profile.skills.map((skill: string) => ({
              name: skill,
              description: ''
            })))
          }
        }
      }

      // Certifications
      if (profile.certifications) {
        try {
          // Try to parse as JSON if it's a string
          const certs = typeof profile.certifications === 'string' 
            ? JSON.parse(profile.certifications) 
            : profile.certifications
          
          if (Array.isArray(certs)) {
            setCertifications(certs.map((cert: any) => ({
              name: cert.name || '',
              issuer: cert.issuer || '',
              date: cert.date || '',
              description: cert.description || ''
            })))
          }
        } catch (e) {
          // If parsing fails, treat as empty
          console.error('Error parsing certifications:', e)
        }
      }
    }
  }, [profile])

  const toggleSection = (section: string) => {
    setExpandedSections(prev => {
      const newSet = new Set(prev)
      if (newSet.has(section)) {
        newSet.delete(section)
      } else {
        newSet.add(section)
      }
      return newSet
    })
  }

  const expandAll = () => {
    setExpandedSections(new Set(['documents', 'profile', 'jobs', 'education', 'projects', 'skills', 'certifications']))
  }

  const collapseAll = () => {
    setExpandedSections(new Set())
  }

  const handleSave = async () => {
    setSaving(true)
    setError(null)
    setSuccess(null)

    try {
      const token = localStorage.getItem('maverick_token')
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/onboarding/step2`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            name: profileInfo.name,
            surname: profileInfo.surname,
            mobile_phone: profileInfo.mobilePhone,
            email: profileInfo.email,
            date_of_birth: profileInfo.dateOfBirth,
            about: profileInfo.about,
            previous_jobs: previousJobs.map(job => ({
              company_name: job.companyName,
              title_role: job.titleRole,
              contract_type: job.contractType,
              from: job.from,
              end: job.end,
              description: job.description
            })),
            education: education.map(edu => ({
              university_name: edu.universityName,
              degree: edu.degree,
              area_of_study: edu.areaOfStudy,
              from: edu.from,
              end: edu.end
            })),
            projects: projects.map(proj => ({
              name: proj.name,
              description: proj.description
            })),
            skills: skills.map(skill => ({
              name: skill.name,
              description: skill.description
            })),
            certifications: certifications.map(cert => ({
              name: cert.name,
              issuer: cert.issuer,
              date: cert.date,
              description: cert.description
            }))
          })
        }
      )

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: 'Failed to save profile' }))
        throw new Error(errorData.detail || 'Failed to save profile')
      }

      const data = await response.json()
      onProfileUpdate(data.profile || data)
      setSuccess('Profile updated successfully!')
      setTimeout(() => setSuccess(null), 3000)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save profile')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Edit Your Profile</h2>
        <p>Update your information to help AI agents create better CVs and cover letters</p>
      </div>

      {error && (
        <div className={styles.alertError}>
          <XCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className={styles.alertSuccess}>
          <CheckCircle size={18} />
          <span>{success}</span>
        </div>
      )}

      <div className={styles.sectionControls}>
        <button
          type="button"
          className={styles.expandButton}
          onClick={expandAll}
        >
          + Expand all sections
        </button>
        <button
          type="button"
          className={styles.expandButton}
          onClick={collapseAll}
        >
          - Collapse all sections
        </button>
      </div>

      {/* My Documents Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('documents')}
        >
          <span>{expandedSections.has('documents') ? '▼' : '▶'}</span>
          <span>My documents</span>
        </button>
        {expandedSections.has('documents') && (
          <div className={styles.accordionContent}>
            <p className={styles.sectionNote}>
              Upload your CV and cover letter templates. The AI will analyze and understand the structure to use them consistently for all your job applications.
            </p>
            
            <div className={styles.templateUploadSection}>
              <div className={styles.uploadCard}>
                <h4>CV Template</h4>
                <p>Upload a CV template file (.txt, .md, or .pdf format)</p>
                <input
                  type="file"
                  id="cvTemplateUpload"
                  accept=".txt,.md,.pdf"
                  onChange={async (e) => {
                    const file = e.target.files?.[0]
                    if (!file) return
                    
                    try {
                      const token = localStorage.getItem('maverick_token')
                      const formData = new FormData()
                      formData.append('file', file)
                      formData.append('is_default', 'true')
                      
                      const response = await fetch(
                        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/cv-templates/upload`,
                        {
                          method: 'POST',
                          headers: {
                            'Authorization': `Bearer ${token}`
                          },
                          body: formData
                        }
                      )
                      
                      if (response.ok) {
                        setSuccess('CV template uploaded and analyzed successfully!')
                        setTimeout(() => setSuccess(null), 5000)
                      } else {
                        const error = await response.json()
                        setError(error.detail || 'Failed to upload template')
                        setTimeout(() => setError(null), 5000)
                      }
                    } catch (error) {
                      setError('Failed to upload CV template')
                      setTimeout(() => setError(null), 5000)
                    }
                    e.target.value = ''
                  }}
                  style={{display: 'none'}}
                />
                <label htmlFor="cvTemplateUpload" className={styles.uploadButton}>
                  📄 Upload CV Template
                </label>
              </div>
              
              <div className={styles.uploadCard}>
                <h4>Cover Letter Template</h4>
                <p>Upload a cover letter template file (.txt, .md, or .pdf format)</p>
                <input
                  type="file"
                  id="coverLetterTemplateUpload"
                  accept=".txt,.md,.pdf"
                  onChange={async (e) => {
                    const file = e.target.files?.[0]
                    if (!file) return
                    
                    try {
                      const token = localStorage.getItem('maverick_token')
                      const formData = new FormData()
                      formData.append('file', file)
                      formData.append('template_type', 'cover_letter')
                      formData.append('is_default', 'true')
                      
                      const response = await fetch(
                        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/document-templates/upload`,
                        {
                          method: 'POST',
                          headers: {
                            'Authorization': `Bearer ${token}`
                          },
                          body: formData
                        }
                      )
                      
                      if (response.ok) {
                        setSuccess('Cover letter template uploaded and analyzed successfully!')
                        setTimeout(() => setSuccess(null), 5000)
                      } else {
                        const error = await response.json()
                        setError(error.detail || 'Failed to upload template')
                        setTimeout(() => setError(null), 5000)
                      }
                    } catch (error) {
                      setError('Failed to upload cover letter template')
                      setTimeout(() => setError(null), 5000)
                    }
                    e.target.value = ''
                  }}
                  style={{display: 'none'}}
                />
                <label htmlFor="coverLetterTemplateUpload" className={styles.uploadButton}>
                  📝 Upload Cover Letter Template
                </label>
              </div>
            </div>
            
            <div className={styles.templateInfo}>
              <p><strong>How it works:</strong></p>
              <ul>
                <li>Upload your template files (text, markdown, or PDF format)</li>
                <li>AI analyzes the structure, sections, and placeholders</li>
                <li>Templates are saved and used for all future CV/cover letter generation</li>
                <li>You can set one template as default for automatic use</li>
                <li>Generated CVs and cover letters are automatically saved as PDF files</li>
              </ul>
            </div>
          </div>
        )}
      </div>

      {/* Profile Information Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('profile')}
        >
          <span>{expandedSections.has('profile') ? '▼' : '▶'}</span>
          <span>Profile information</span>
        </button>
        {expandedSections.has('profile') && (
          <div className={styles.accordionContent}>
            <div className={styles.formGrid}>
              <div className={styles.inputGroup}>
                <label>Name <span className={styles.required}>*</span></label>
                <input
                  type="text"
                  value={profileInfo.name}
                  onChange={(e) => setProfileInfo({...profileInfo, name: e.target.value})}
                  placeholder="Enter your name"
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Surname <span className={styles.required}>*</span></label>
                <input
                  type="text"
                  value={profileInfo.surname}
                  onChange={(e) => setProfileInfo({...profileInfo, surname: e.target.value})}
                  placeholder="Enter your surname"
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Mobile phone <span className={styles.required}>*</span></label>
                <input
                  type="tel"
                  value={profileInfo.mobilePhone}
                  onChange={(e) => setProfileInfo({...profileInfo, mobilePhone: e.target.value})}
                  placeholder="Enter your mobile phone"
                />
              </div>
              <div className={styles.inputGroup}>
                <label>E-mail <span className={styles.required}>*</span></label>
                <input
                  type="email"
                  value={profileInfo.email}
                  onChange={(e) => setProfileInfo({...profileInfo, email: e.target.value})}
                  placeholder="Enter your email"
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Date of birth</label>
                <input
                  type="text"
                  value={profileInfo.dateOfBirth}
                  onChange={(e) => setProfileInfo({...profileInfo, dateOfBirth: e.target.value})}
                  placeholder="DD/MM/YYYY"
                />
              </div>
            </div>
            <div className={styles.inputGroup} style={{marginTop: '16px'}}>
              <label>About</label>
              <textarea
                value={profileInfo.about}
                onChange={(e) => setProfileInfo({...profileInfo, about: e.target.value})}
                placeholder="Write about yourself..."
                rows={5}
                className={styles.textarea}
              />
            </div>
          </div>
        )}
      </div>

      {/* Previous Jobs Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('jobs')}
        >
          <span>{expandedSections.has('jobs') ? '▼' : '▶'}</span>
          <span>Previous job section</span>
        </button>
        {expandedSections.has('jobs') && (
          <div className={styles.accordionContent}>
            {previousJobs.map((job, index) => (
              <div key={index} className={styles.jobCard}>
                <div className={styles.formGrid}>
                  <div className={styles.inputGroup}>
                    <label>Company name</label>
                    <input
                      type="text"
                      value={job.companyName}
                      onChange={(e) => {
                        const newJobs = [...previousJobs]
                        newJobs[index].companyName = e.target.value
                        setPreviousJobs(newJobs)
                      }}
                      placeholder="Company name"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Title/Role</label>
                    <input
                      type="text"
                      value={job.titleRole}
                      onChange={(e) => {
                        const newJobs = [...previousJobs]
                        newJobs[index].titleRole = e.target.value
                        setPreviousJobs(newJobs)
                      }}
                      placeholder="Title/Role"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Type of contract</label>
                    <input
                      type="text"
                      value={job.contractType}
                      onChange={(e) => {
                        const newJobs = [...previousJobs]
                        newJobs[index].contractType = e.target.value
                        setPreviousJobs(newJobs)
                      }}
                      placeholder="Full-time, Part-time, etc."
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>From</label>
                    <input
                      type="text"
                      value={job.from}
                      onChange={(e) => {
                        const newJobs = [...previousJobs]
                        newJobs[index].from = e.target.value
                        setPreviousJobs(newJobs)
                      }}
                      placeholder="MM/YYYY"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>End</label>
                    <input
                      type="text"
                      value={job.end}
                      onChange={(e) => {
                        const newJobs = [...previousJobs]
                        newJobs[index].end = e.target.value
                        setPreviousJobs(newJobs)
                      }}
                      placeholder="MM/YYYY or Present"
                    />
                  </div>
                </div>
                <div className={styles.inputGroup} style={{marginTop: '12px'}}>
                  <label>Description</label>
                  <textarea
                    value={job.description}
                    onChange={(e) => {
                      const newJobs = [...previousJobs]
                      newJobs[index].description = e.target.value
                      setPreviousJobs(newJobs)
                    }}
                    placeholder="Job description..."
                    rows={3}
                    className={styles.textarea}
                  />
                </div>
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setPreviousJobs(previousJobs.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              type="button"
              className={styles.addButton}
              onClick={() => setPreviousJobs([...previousJobs, {
                companyName: '',
                titleRole: '',
                contractType: '',
                from: '',
                end: '',
                description: ''
              }])}
            >
              + Add Job
            </button>
          </div>
        )}
      </div>

      {/* Education Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('education')}
        >
          <span>{expandedSections.has('education') ? '▼' : '▶'}</span>
          <span>Education section</span>
        </button>
        {expandedSections.has('education') && (
          <div className={styles.accordionContent}>
            {education.map((edu, index) => (
              <div key={index} className={styles.jobCard}>
                <div className={styles.formGrid}>
                  <div className={styles.inputGroup}>
                    <label>Name of university <span className={styles.required}>*</span></label>
                    <input
                      type="text"
                      value={edu.universityName}
                      onChange={(e) => {
                        const newEdu = [...education]
                        newEdu[index].universityName = e.target.value
                        setEducation(newEdu)
                      }}
                      placeholder="University name"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Degree <span className={styles.required}>*</span></label>
                    <input
                      type="text"
                      value={edu.degree}
                      onChange={(e) => {
                        const newEdu = [...education]
                        newEdu[index].degree = e.target.value
                        setEducation(newEdu)
                      }}
                      placeholder="Bachelor's, Master's, etc."
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Area of study <span className={styles.required}>*</span></label>
                    <input
                      type="text"
                      value={edu.areaOfStudy}
                      onChange={(e) => {
                        const newEdu = [...education]
                        newEdu[index].areaOfStudy = e.target.value
                        setEducation(newEdu)
                      }}
                      placeholder="Field of study"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>From</label>
                    <input
                      type="text"
                      value={edu.from}
                      onChange={(e) => {
                        const newEdu = [...education]
                        newEdu[index].from = e.target.value
                        setEducation(newEdu)
                      }}
                      placeholder="MM/YYYY"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>End</label>
                    <input
                      type="text"
                      value={edu.end}
                      onChange={(e) => {
                        const newEdu = [...education]
                        newEdu[index].end = e.target.value
                        setEducation(newEdu)
                      }}
                      placeholder="MM/YYYY or Present"
                    />
                  </div>
                </div>
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setEducation(education.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              type="button"
              className={styles.addButton}
              onClick={() => setEducation([...education, {
                universityName: '',
                degree: '',
                areaOfStudy: '',
                from: '',
                end: ''
              }])}
            >
              + Add Education
            </button>
          </div>
        )}
      </div>

      {/* Projects Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('projects')}
        >
          <span>{expandedSections.has('projects') ? '▼' : '▶'}</span>
          <span>Projects</span>
        </button>
        {expandedSections.has('projects') && (
          <div className={styles.accordionContent}>
            {projects.map((project, index) => (
              <div key={index} className={styles.jobCard}>
                <div className={styles.inputGroup}>
                  <label>Name of project</label>
                  <input
                    type="text"
                    value={project.name}
                    onChange={(e) => {
                      const newProjects = [...projects]
                      newProjects[index].name = e.target.value
                      setProjects(newProjects)
                    }}
                    placeholder="Project name"
                  />
                </div>
                <div className={styles.inputGroup} style={{marginTop: '12px'}}>
                  <label>Description</label>
                  <textarea
                    value={project.description}
                    onChange={(e) => {
                      const newProjects = [...projects]
                      newProjects[index].description = e.target.value
                      setProjects(newProjects)
                    }}
                    placeholder="Project description..."
                    rows={3}
                    className={styles.textarea}
                  />
                </div>
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setProjects(projects.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              type="button"
              className={styles.addButton}
              onClick={() => setProjects([...projects, {
                name: '',
                description: ''
              }])}
            >
              + Add Project
            </button>
          </div>
        )}
      </div>

      {/* Skills Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('skills')}
        >
          <span>{expandedSections.has('skills') ? '▼' : '▶'}</span>
          <span>Skills</span>
        </button>
        {expandedSections.has('skills') && (
          <div className={styles.accordionContent}>
            {skills.map((skill, index) => (
              <div key={index} className={styles.jobCard}>
                <div className={styles.formGrid}>
                  <div className={styles.inputGroup}>
                    <label>Name of skill</label>
                    <input
                      type="text"
                      value={skill.name}
                      onChange={(e) => {
                        const newSkills = [...skills]
                        newSkills[index].name = e.target.value
                        setSkills(newSkills)
                      }}
                      placeholder="Skill name"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Description</label>
                    <input
                      type="text"
                      value={skill.description}
                      onChange={(e) => {
                        const newSkills = [...skills]
                        newSkills[index].description = e.target.value
                        setSkills(newSkills)
                      }}
                      placeholder="Skill description"
                    />
                  </div>
                </div>
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setSkills(skills.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              type="button"
              className={styles.addButton}
              onClick={() => setSkills([...skills, {
                name: '',
                description: ''
              }])}
            >
              + Add Skill
            </button>
          </div>
        )}
      </div>

      {/* Certifications Section */}
      <div className={styles.accordionSection}>
        <button
          type="button"
          className={styles.accordionHeader}
          onClick={() => toggleSection('certifications')}
        >
          <span>{expandedSections.has('certifications') ? '▼' : '▶'}</span>
          <span>Certifications</span>
        </button>
        {expandedSections.has('certifications') && (
          <div className={styles.accordionContent}>
            {certifications.map((cert, index) => (
              <div key={index} className={styles.jobCard}>
                <div className={styles.formGrid}>
                  <div className={styles.inputGroup}>
                    <label>Certification Name</label>
                    <input
                      type="text"
                      value={cert.name}
                      onChange={(e) => {
                        const newCerts = [...certifications]
                        newCerts[index].name = e.target.value
                        setCertifications(newCerts)
                      }}
                      placeholder="e.g., AWS Certified Solutions Architect"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Issuing Organization</label>
                    <input
                      type="text"
                      value={cert.issuer}
                      onChange={(e) => {
                        const newCerts = [...certifications]
                        newCerts[index].issuer = e.target.value
                        setCertifications(newCerts)
                      }}
                      placeholder="e.g., Amazon Web Services"
                    />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Date</label>
                    <input
                      type="text"
                      value={cert.date}
                      onChange={(e) => {
                        const newCerts = [...certifications]
                        newCerts[index].date = e.target.value
                        setCertifications(newCerts)
                      }}
                      placeholder="MM/YYYY"
                    />
                  </div>
                </div>
                <div className={styles.inputGroup} style={{marginTop: '12px'}}>
                  <label>Description (Optional)</label>
                  <textarea
                    value={cert.description}
                    onChange={(e) => {
                      const newCerts = [...certifications]
                      newCerts[index].description = e.target.value
                      setCertifications(newCerts)
                    }}
                    placeholder="Additional details about this certification..."
                    rows={2}
                    className={styles.textarea}
                  />
                </div>
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setCertifications(certifications.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              type="button"
              className={styles.addButton}
              onClick={() => setCertifications([...certifications, {
                name: '',
                issuer: '',
                date: '',
                description: ''
              }])}
            >
              + Add Certification
            </button>
          </div>
        )}
      </div>

      <div className={styles.saveButtonContainer}>
        <button
          type="button"
          className={styles.saveButton}
          onClick={handleSave}
          disabled={saving}
        >
          {saving ? (
            <>
              <Loader2 size={18} className={styles.spinner} />
              Saving...
            </>
          ) : (
            <>
              <Save size={18} />
              Save Profile
            </>
          )}
        </button>
      </div>

      {/* Template Preview Section */}
      <div style={{ marginTop: '48px' }}>
        <TemplatePreview profile={profile} />
      </div>
    </div>
  )
}

