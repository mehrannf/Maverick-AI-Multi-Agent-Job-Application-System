'use client'

import { useState, useRef, useEffect } from 'react'
import Link from 'next/link'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { atomDark, oneLight } from 'react-syntax-highlighter/dist/esm/styles/prism'
import remarkGfm from 'remark-gfm'
import TextareaAutosize from 'react-textarea-autosize'
import { Send, Paperclip, X, Loader2, Mic, MicOff } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { getAuthHeaders } from '@/utils/api'
import { getCachedMessages, cacheMessages, addMessageToCache, updateLastMessageInCache, clearSessionCache } from '@/utils/messageCache'
import { optimizeImage, validateImageFile, getFileSize } from '@/utils/imageOptimizer'
import { MessageSkeleton } from './LoadingSkeleton'
import styles from './ChatInterface.module.css'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

interface ChatInterfaceProps {
  isDarkMode: boolean
  isDemo?: boolean
  sessionId?: number | null
  onSessionCreated?: (sessionId: number) => void
}

export default function ChatInterface({ isDarkMode, isDemo = false, sessionId, onSessionCreated }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [currentSessionId, setCurrentSessionId] = useState<number | null>(sessionId || null)
  const [selectedImage, setSelectedImage] = useState<string | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [mimeType, setMimeType] = useState<string | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  
  // Voice features state
  const [isRecording, setIsRecording] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [speechSupported, setSpeechSupported] = useState(false)
  const [recognition, setRecognition] = useState<any>(null)
  
  const { user, getToken } = useAuth()

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Get API URL from environment variable
  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  // Check browser support for Speech APIs
  useEffect(() => {
    if (typeof window !== 'undefined') {
      // Check Speech Recognition (STT)
      const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
      if (SpeechRecognition) {
        setSpeechSupported(true)
        const recognitionInstance = new SpeechRecognition()
        recognitionInstance.continuous = false
        recognitionInstance.interimResults = true
        recognitionInstance.lang = 'en-US'
        
        recognitionInstance.onstart = () => {
          setIsListening(true)
        }
        
        recognitionInstance.onresult = (event: any) => {
          const transcript = Array.from(event.results)
            .map((result: any) => result[0].transcript)
            .join('')
          setInput(transcript)
        }
        
        recognitionInstance.onerror = (event: any) => {
          console.error('Speech recognition error:', event.error)
          setIsRecording(false)
          setIsListening(false)
          if (event.error === 'not-allowed') {
            alert('Microphone permission denied. Please enable microphone access in your browser settings.')
          }
        }
        
        recognitionInstance.onend = () => {
          setIsRecording(false)
          setIsListening(false)
        }
        
        setRecognition(recognitionInstance)
      }
    }
  }, [])

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])


  // Load messages when sessionId changes
  useEffect(() => {
    if (sessionId !== currentSessionId) {
      setCurrentSessionId(sessionId || null)
      if (sessionId) {
        loadSessionMessages(sessionId)
      } else {
        setMessages([])
      }
    }
  }, [sessionId])

  const loadSessionMessages = async (sid: number) => {
    if (!user || isDemo) return

    // Check cache first
    const cached = getCachedMessages(sid)
    if (cached && cached.length > 0) {
      setMessages(cached)
      setLoadingMessages(false)
      // Still fetch in background to get latest
    } else {
      setLoadingMessages(true)
    }

    try {
      const headers = getAuthHeaders()
      const response = await fetch(`${API_URL}/api/sessions/${sid}`, {
        headers
      })

      if (response.ok) {
        const data = await response.json()
        const loadedMessages: Message[] = data.messages.map((msg: any) => ({
          role: msg.role,
          content: msg.content
        }))
        setMessages(loadedMessages)
        // Cache the messages with timestamps
        const cachedMessages = loadedMessages.map(msg => ({
          ...msg,
          timestamp: Date.now()
        }))
        cacheMessages(sid, cachedMessages)
      }
    } catch (error) {
      console.error('Error loading session messages:', error)
    } finally {
      setLoadingMessages(false)
    }
  }

  const processFile = (file: File) => {
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file.')
      return
    }
    if (file.size > 5 * 1024 * 1024) { // 5MB limit
      alert('File size too large. Please select an image under 5MB.')
      return
    }

    const reader = new FileReader()
    reader.onloadend = () => {
      const base64String = reader.result as string
      setSelectedImage(base64String.split(',')[1])
      setPreviewUrl(base64String)
      setMimeType(file.type)
    }
    reader.readAsDataURL(file)
  }

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      await processFile(file)
    }
  }

  const handlePaste = async (e: React.ClipboardEvent) => {
    const items = e.clipboardData.items
    for (let i = 0; i < items.length; i++) {
      if (items[i].type.indexOf('image') !== -1) {
        const file = items[i].getAsFile()
        if (file) {
          await processFile(file)
          e.preventDefault() // Prevent pasting the image binary into text area
        }
      }
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
  }

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) {
      await processFile(file)
    }
  }

  const clearImage = () => {
    setSelectedImage(null)
    setPreviewUrl(null)
    setMimeType(null)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const sendMessage = async () => {
    if ((!input.trim() && !selectedImage) || loading) return

    const userMessage: Message = {
      role: 'user',
      content: input + (selectedImage ? ' [Image Attached]' : '')
    }
    setMessages((prev) => [...prev, userMessage])

    const currentInput = input
    const currentImage = selectedImage
    const currentMimeType = mimeType

    setInput('')
    clearImage()
    setLoading(true)

    // Create a placeholder for the assistant's message
    const assistantMessage: Message = { role: 'assistant', content: '' }
    setMessages((prev) => [...prev, assistantMessage])

    try {
      const payload: any = { message: currentInput }
      if (currentImage && currentMimeType) {
        payload.image = currentImage
        payload.mime_type = currentMimeType
      }
      if (currentSessionId) {
        payload.session_id = currentSessionId
      }

      // Get Clerk token if not in demo mode
      const token = isDemo ? null : await getToken()
      const headers = getAuthHeaders(token)
      
      // For demo mode, don't send auth token
      if (isDemo) {
        delete headers['Authorization']
      }

      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers,
        body: JSON.stringify(payload),
      })

      if (!response.ok) {
        throw new Error('Failed to get response')
      }

      if (!response.body) {
        throw new Error('No response body')
      }

      // Extract session_id from response headers if it's a new session
      const newSessionId = response.headers.get('X-Session-ID')
      if (newSessionId && !currentSessionId && onSessionCreated) {
        const sid = parseInt(newSessionId)
        setCurrentSessionId(sid)
        onSessionCreated(sid)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let done = false
      let accumulatedContent = ''

      while (!done) {
        const { value, done: doneReading } = await reader.read()
        done = doneReading
        const chunkValue = decoder.decode(value, { stream: !done })
        accumulatedContent += chunkValue

        // Update the last message (assistant's message) with new content
        setMessages((prev) => {
          const newMessages = [...prev]
          const lastMessage = newMessages[newMessages.length - 1]
          if (lastMessage.role === 'assistant') {
            lastMessage.content = accumulatedContent
          }
          return newMessages
        })
      }

    } catch (error) {
      console.error('Error sending message:', error)
      
      // Get user-friendly error message
      let errorMessage = 'Sorry, I encountered an error. Please try again.'
      
      if (error instanceof Response) {
        try {
          const errorData = await error.json()
          errorMessage = errorData.detail || errorData.message || errorMessage
        } catch {
          // If parsing fails, use default
        }
      } else if (error instanceof Error) {
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
          errorMessage = 'Network error. Please check your connection and try again.'
        } else {
          errorMessage = error.message || errorMessage
        }
      }
      
      // Update the placeholder with error message
      setMessages((prev) => {
        const newMessages = [...prev]
        const lastMessage = newMessages[newMessages.length - 1]
        if (lastMessage.role === 'assistant') {
          lastMessage.content = errorMessage
        }
        return newMessages
      })
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
    // Keyboard shortcut for voice: Ctrl/Cmd + M
    if ((e.ctrlKey || e.metaKey) && e.key === 'm') {
      e.preventDefault()
      toggleRecording()
    }
  }

  // Speech-to-Text functions
  const toggleRecording = () => {
    if (!speechSupported || !recognition) {
      alert('Speech recognition is not supported in your browser. Please use Chrome, Edge, or Safari.')
      return
    }

    if (isRecording) {
      recognition.stop()
      setIsRecording(false)
    } else {
      try {
        recognition.start()
        setIsRecording(true)
      } catch (error) {
        console.error('Error starting recognition:', error)
        setIsRecording(false)
      }
    }
  }


  return (
    <div
      className={`${styles.chatContainer} ${isDarkMode ? styles.darkMode : ''} ${isDragging ? styles.dragging : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      {/* Background Image Layer */}
      <div className={styles.backgroundImage} />

      <div className={styles.chatMessages}>
        {loadingMessages && (
          <div className={styles.welcomeMessage}>
            <Loader2 size={24} className={styles.spinner} />
            <p>Loading chat history...</p>
          </div>
        )}

        {!loadingMessages && messages.length === 0 && (
          <div className={styles.welcomeMessage}>
            <h2>👋 Welcome to Maverick!</h2>
            <p>I can help you with coding, analysis, and more.</p>
            <p>Try asking: "Write a Python script to scrape a website"</p>
            {isDemo && (
              <div className={styles.demoNotice}>
                <p>💡 <strong>Demo Mode:</strong> Your chat history won't be saved. <Link href="/signup" style={{ color: '#2563eb', textDecoration: 'underline' }}>Sign up</Link> to access full features!</p>
              </div>
            )}
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`${styles.message} ${message.role === 'user' ? styles.userMessage : styles.assistantMessage}`}
          >
            <div className={styles.messageContent}>
              <div className={styles.roleLabel}>
                {message.role === 'user' ? 'You' : 'Maverick'}
              </div>
              {message.role === 'user' ? (
                <p className={styles.userText}>{message.content}</p>
              ) : (
                <div className={styles.assistantContentWrapper}>
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    components={{
                      code({ node, inline, className, children, ...props }: any) {
                        const match = /language-(\w+)/.exec(className || '')
                        return !inline && match ? (
                          <SyntaxHighlighter
                            style={isDarkMode ? atomDark : oneLight}
                            language={match[1]}
                            PreTag="div"
                            {...props}
                          >
                            {String(children).replace(/\n$/, '')}
                          </SyntaxHighlighter>
                        ) : (
                          <code className={className} {...props}>
                            {children}
                          </code>
                        )
                      }
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className={`${styles.message} ${styles.assistantMessage}`}>
            <div className={styles.messageContent}>
              <div className={styles.roleLabel}>Maverick</div>
              <div className={styles.typingIndicator}>
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className={styles.chatInputContainer}>
        {previewUrl && (
          <div className={styles.imagePreviewContainer}>
            <img src={previewUrl} alt="Preview" className={styles.imagePreview} />
            <button onClick={clearImage} className={styles.removeImageButton} aria-label="Remove image">
              <X size={14} />
            </button>
          </div>
        )}
        <div className={styles.inputWrapper}>
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileSelect}
            accept="image/*"
            style={{ display: 'none' }}
          />
          <button
            className={styles.attachButton}
            title="Attach Image"
            onClick={() => fileInputRef.current?.click()}
            disabled={loading || isRecording}
          >
            <Paperclip size={20} />
          </button>
          
          {speechSupported && (
            <button
              className={`${styles.micButton} ${isRecording ? styles.recording : ''} ${isListening ? styles.listening : ''}`}
              title={isRecording ? "Stop recording (Ctrl/Cmd + M)" : "Start voice input (Ctrl/Cmd + M)"}
              onClick={toggleRecording}
              disabled={loading}
              aria-label={isRecording ? "Stop recording" : "Start voice input"}
            >
              {isRecording ? (
                <MicOff size={20} />
              ) : (
                <Mic size={20} />
              )}
              {isListening && <span className={styles.listeningIndicator}></span>}
            </button>
          )}
          
          <TextareaAutosize
            minRows={1}
            maxRows={5}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            onPaste={handlePaste}
            placeholder={isRecording ? "Listening..." : "Type your message..."}
            disabled={loading || isRecording}
            className={styles.chatInput}
          />
          
          <div className={styles.rightButtons}>
            <button
              onClick={sendMessage}
              disabled={loading || (!input.trim() && !selectedImage) || isRecording}
              className={styles.sendButton}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
        
        {isRecording && (
          <div className={styles.recordingIndicator} role="status" aria-live="polite">
            <div className={styles.recordingDot} aria-hidden="true"></div>
            <span>Listening... Click microphone again or press Ctrl/Cmd + M to stop</span>
          </div>
        )}
        
        {!speechSupported && (
          <div className={styles.browserWarning}>
            <span>Voice input requires Chrome, Edge, or Safari browser</span>
          </div>
        )}
      </div>
    </div>
  )
}
