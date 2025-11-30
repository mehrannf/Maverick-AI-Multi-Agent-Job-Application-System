'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Image from 'next/image'
import { useAuth } from '@/contexts/AuthContext'
import PremiumLoading from '@/components/premium/PremiumLoading'
import styles from './onboarding.module.css'

export default function OnboardingPage() {
    const [step, setStep] = useState(1)
    const [firstName, setFirstName] = useState('')
    const [lastName, setLastName] = useState('')
    const [phoneNumber, setPhoneNumber] = useState('')
    const [preferredLanguage, setPreferredLanguage] = useState('English')
    const [isSubmitting, setIsSubmitting] = useState(false)
    const { isAuthenticated, loading } = useAuth()
    const router = useRouter()

    // Redirect if not authenticated (only after auth is loaded)
    useEffect(() => {
        if (!loading && !isAuthenticated) {
            // Use replace instead of push to avoid adding to history
            router.replace('/signup')
        }
    }, [isAuthenticated, loading, router])

    // Check if onboarding is already completed
    useEffect(() => {
        if (!loading && isAuthenticated) {
            const onboardingCompleted = localStorage.getItem('onboarding_completed') === 'true'
            if (onboardingCompleted) {
                // If already completed, redirect to dashboard
                router.replace('/dashboard')
            }
        }
    }, [loading, isAuthenticated, router])

    // Load onboarding data from sessionStorage
    useEffect(() => {
        const onboardingData = sessionStorage.getItem('onboarding_data')
        if (onboardingData) {
            try {
                const data = JSON.parse(onboardingData)
                if (data.firstName) setFirstName(data.firstName)
                if (data.lastName) setLastName(data.lastName)
            } catch (e) {
                console.error('Error parsing onboarding data:', e)
            }
        }
    }, [])

    // Step 2 state
    const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set())
    const [profileInfo, setProfileInfo] = useState({
        name: '',
        surname: '',
        mobilePhone: '',
        email: '',
        dateOfBirth: '',
        about: ''
    })
    const [previousJobs, setPreviousJobs] = useState<Array<{
        companyName: string
        titleRole: string
        contractType: string
        from: string
        end: string
        description: string
    }>>([])
    const [education, setEducation] = useState<Array<{
        universityName: string
        degree: string
        areaOfStudy: string
        from: string
        end: string
    }>>([])
    const [projects, setProjects] = useState<Array<{
        name: string
        description: string
    }>>([])
    const [skills, setSkills] = useState<Array<{
        name: string
        description: string
    }>>([])
    const [certifications, setCertifications] = useState<Array<{
        name: string
        issuer: string
        date: string
        description: string
    }>>([])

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

    const handleContinue = async () => {
        if (step === 1) {
            // Validate step 1 fields
            if (!firstName.trim() || !lastName.trim() || !phoneNumber.trim()) {
                alert('Please fill in all fields')
                return
            }
            
            // Save step 1 to backend
            setIsSubmitting(true)
            try {
                const token = localStorage.getItem('maverick_token')
                const response = await fetch(
                    `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/job-application/onboarding/step1`,
                    {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({
                            first_name: firstName,
                            last_name: lastName,
                            phone_number: phoneNumber,
                            preferred_language: preferredLanguage
                        })
                    }
                )
                
                if (!response.ok) {
                    const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }))
                    throw new Error(errorData.detail || `HTTP ${response.status}: Failed to save step 1`)
                }
                
                const data = await response.json()
                console.log('Step 1 saved successfully:', data)
            setStep(2)
            } catch (error) {
                console.error('Error saving step 1:', error)
                const errorMessage = error instanceof Error ? error.message : 'Failed to save. Please try again.'
                alert(`Error: ${errorMessage}`)
            } finally {
                setIsSubmitting(false)
            }
        } else {
            // Step 2 - Complete onboarding
            setIsSubmitting(true)
            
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
                    throw new Error('Failed to save step 2')
                }
                
                localStorage.setItem('onboarding_completed', 'true')
                
                // Redirect to dashboard
                router.replace('/dashboard')
            } catch (error) {
                console.error('Error saving step 2:', error)
                alert('Failed to save. Please try again.')
                setIsSubmitting(false)
            }
        }
    }

    // Show loading while checking auth
    if (loading) {
        return <PremiumLoading fullScreen text="Loading..." />
    }

    // Don't render if not authenticated (will redirect)
    if (!isAuthenticated) {
        return null
    }

    return (
        <div className={styles.container}>
            <div className={styles.content}>
                {/* Progress Indicator */}
                <div className={styles.progress}>
                    <div className={`${styles.progressStep} ${step >= 1 ? styles.active : ''}`}>
                        <div className={styles.progressCircle}>1</div>
                    </div>
                    <div className={`${styles.progressLine} ${step >= 2 ? styles.active : ''}`}></div>
                    <div className={`${styles.progressStep} ${step >= 2 ? styles.active : ''}`}>
                        <div className={styles.progressCircle}>2</div>
                    </div>
                </div>

                {/* Title and Subtitle */}
                <div className={styles.header}>
                    <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem' }}>
                        <Image 
                            src="/maverick-logo.png" 
                            alt="Maverick AI" 
                            width={200} 
                            height={50}
                            priority
                            style={{ objectFit: 'contain' }}
                        />
                    </div>
                    <h1>Welcome to Maverick!</h1>
                    <p>Let's set up your profile</p>
                </div>

                {/* Step 1 Form */}
                {step === 1 && (
                    <div className={styles.form}>
                        <div className={styles.nameRow}>
                            <div className={styles.inputGroup}>
                                <label htmlFor="firstName">First Name</label>
                                <input
                                    type="text"
                                    id="firstName"
                                    placeholder="Enter your first name"
                                    value={firstName}
                                    onChange={(e) => setFirstName(e.target.value)}
                                    required
                                />
                            </div>
                            <div className={styles.inputGroup}>
                                <label htmlFor="lastName">Last Name</label>
                                <input
                                    type="text"
                                    id="lastName"
                                    placeholder="Enter your last name"
                                    value={lastName}
                                    onChange={(e) => setLastName(e.target.value)}
                                    required
                                />
                            </div>
                        </div>

                        <div className={styles.inputGroup}>
                            <label htmlFor="phoneNumber">Phone Number</label>
                            <input
                                type="tel"
                                id="phoneNumber"
                                placeholder="Enter your phone number"
                                value={phoneNumber}
                                onChange={(e) => setPhoneNumber(e.target.value)}
                                required
                            />
                        </div>

                        <div className={styles.inputGroup}>
                            <label htmlFor="language">Preferred Language</label>
                            <select
                                id="language"
                                value={preferredLanguage}
                                onChange={(e) => setPreferredLanguage(e.target.value)}
                                className={styles.select}
                            >
                                <option value="English">English</option>
                                <option value="Spanish">Spanish</option>
                                <option value="French">French</option>
                                <option value="German">German</option>
                                <option value="Italian">Italian</option>
                                <option value="Portuguese">Portuguese</option>
                                <option value="Chinese">Chinese</option>
                                <option value="Japanese">Japanese</option>
                                <option value="Korean">Korean</option>
                                <option value="Arabic">Arabic</option>
                                <option value="Russian">Russian</option>
                            </select>
                        </div>

                        <button
                            type="button"
                            className={styles.continueButton}
                            onClick={handleContinue}
                            disabled={isSubmitting}
                        >
                            {isSubmitting ? 'Loading...' : 'Continue'}
                        </button>
                    </div>
                )}

                {/* Step 2 - Candidate Profile */}
                {step === 2 && (
                    <div className={styles.step2Container}>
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
                                                            alert('CV template uploaded and analyzed successfully!')
                                                        } else {
                                                            const error = await response.json()
                                                            alert(`Error: ${error.detail || 'Failed to upload template'}`)
                                                        }
                                                    } catch (error) {
                                                        alert('Failed to upload CV template')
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
                                                            alert('Cover letter template uploaded and analyzed successfully!')
                                                        } else {
                                                            const error = await response.json()
                                                            alert(`Error: ${error.detail || 'Failed to upload template'}`)
                                                        }
                                                    } catch (error) {
                                                        alert('Failed to upload cover letter template')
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

                        <button
                            type="button"
                            className={styles.continueButton}
                            onClick={handleContinue}
                            disabled={isSubmitting}
                        >
                            {isSubmitting ? 'Saving...' : 'Save & Continue'}
                        </button>
                    </div>
                )}
            </div>
        </div>
    )
}
