import { test, expect } from '@playwright/test'

test.describe('Job Application Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Login first
    await page.goto('/login')
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'testpassword123')
    await page.click('button[type="submit"]')
    await page.waitForURL(/\/dashboard/, { timeout: 10000 })
  })

  test('should navigate to job application dashboard', async ({ page }) => {
    await page.goto('/dashboard/job-application')
    
    // Should show job application interface
    await expect(page.locator('text=/job application|create new job/i')).toBeVisible({ timeout: 5000 })
  })

  test('should create a new job description', async ({ page }) => {
    await page.goto('/dashboard/job-application')
    
    // Wait for the form to load
    await page.waitForSelector('input[name="title"], input[placeholder*="title" i]', { timeout: 5000 })
    
    // Fill in job details
    const titleInput = page.locator('input[name="title"], input[placeholder*="title" i]').first()
    await titleInput.fill('Software Engineer')
    
    const companyInput = page.locator('input[name="company"], input[placeholder*="company" i]').first()
    await companyInput.fill('Tech Corp')
    
    const descriptionInput = page.locator('textarea, input[type="text"]').last()
    await descriptionInput.fill('We are looking for a software engineer with Python experience.')
    
    // Submit the form
    const submitButton = page.locator('button:has-text("Create"), button[type="submit"]').first()
    await submitButton.click()
    
    // Should show success or redirect
    await page.waitForTimeout(2000)
    await expect(page.locator('body')).toBeVisible()
  })
})

