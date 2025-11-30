/**
 * @jest-environment jsdom
 */
import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import ChatInterface from '@/components/ChatInterface'

// Mock the useAuth hook
jest.mock('@/contexts/AuthContext', () => ({
  useAuth: () => ({
    isAuthenticated: true,
    user: { id: 1, name: 'Test User', email: 'test@example.com' },
    loading: false,
  }),
}))

describe('ChatInterface', () => {
  beforeEach(() => {
    // Reset fetch mock
    global.fetch = jest.fn()
    localStorage.getItem = jest.fn(() => 'mock-token')
  })

  it('renders chat interface', () => {
    render(<ChatInterface isDarkMode={false} />)
    expect(screen.getByPlaceholderText(/type your message/i)).toBeInTheDocument()
  })

  it('displays input field', () => {
    render(<ChatInterface isDarkMode={false} />)
    const input = screen.getByPlaceholderText(/type your message/i)
    expect(input).toBeInTheDocument()
  })

  it('shows send button', () => {
    render(<ChatInterface isDarkMode={false} />)
    const sendButton = screen.getByRole('button', { name: /send/i })
    expect(sendButton).toBeInTheDocument()
  })
})

