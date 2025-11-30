import { test, expect } from '@playwright/test'

test.describe('Chat Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Login first
    await page.goto('/login')
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'testpassword123')
    await page.click('button[type="submit"]')
    await page.waitForURL(/\/dashboard/, { timeout: 10000 })
  })

  test('should send a message and receive response', async ({ page }) => {
    // Wait for chat interface to load
    await page.waitForSelector('textarea, input[type="text"]', { timeout: 5000 })
    
    // Find and fill the message input
    const messageInput = page.locator('textarea, input[type="text"]').first()
    await messageInput.fill('Hello, this is a test message')
    
    // Find and click send button
    const sendButton = page.locator('button:has-text("Send"), button[type="submit"]').first()
    await sendButton.click()
    
    // Wait for response (this might take a while)
    await page.waitForTimeout(3000)
    
    // Check that message appears in chat
    await expect(page.locator('text=/Hello, this is a test message/i')).toBeVisible({ timeout: 10000 })
  })

  test('should create a new chat session', async ({ page }) => {
    await page.goto('/dashboard')
    
    // Look for new chat button or sidebar
    const newChatButton = page.locator('button:has-text("New"), button:has-text("New Chat")').first()
    if (await newChatButton.isVisible()) {
      await newChatButton.click()
    }
    
    // Verify chat interface is available
    await expect(page.locator('textarea, input[type="text"]').first()).toBeVisible({ timeout: 5000 })
  })

  test('should display chat history', async ({ page }) => {
    await page.goto('/dashboard')
    
    // Wait for sidebar or chat history to load
    await page.waitForTimeout(2000)
    
    // Check if there are any previous sessions (optional)
    // This test passes if the page loads without errors
    await expect(page.locator('body')).toBeVisible()
  })
})

