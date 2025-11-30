/**
 * Comprehensive form validation utilities
 */

export interface ValidationResult {
  isValid: boolean
  error?: string
}

export interface FieldValidation {
  required?: boolean
  minLength?: number
  maxLength?: number
  pattern?: RegExp
  custom?: (value: string) => ValidationResult
  errorMessages?: {
    required?: string
    minLength?: string
    maxLength?: string
    pattern?: string
    custom?: string
  }
}

/**
 * Validate email address
 */
export function validateEmail(email: string): ValidationResult {
  if (!email || email.trim() === '') {
    return { isValid: false, error: 'Email is required' }
  }

  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailPattern.test(email)) {
    return { isValid: false, error: 'Please enter a valid email address' }
  }

  // Additional validation: check for common typos
  const commonTypos = ['gmial.com', 'gmai.com', 'yahooo.com', 'hotmial.com']
  const domain = email.split('@')[1]?.toLowerCase()
  if (domain && commonTypos.includes(domain)) {
    return { isValid: false, error: 'Did you mean ' + domain.replace(/(\w)(\w*)/, (m, a, b) => a + b.replace(/o/g, 'o').replace(/i/g, 'i')) + '?' }
  }

  return { isValid: true }
}

/**
 * Validate password
 */
export function validatePassword(
  password: string,
  options: {
    minLength?: number
    maxLength?: number
    requireUppercase?: boolean
    requireLowercase?: boolean
    requireNumber?: boolean
    requireSpecial?: boolean
  } = {}
): ValidationResult {
  const {
    minLength = 6,
    maxLength = 72,
    requireUppercase = false,
    requireLowercase = false,
    requireNumber = false,
    requireSpecial = false,
  } = options

  if (!password || password.trim() === '') {
    return { isValid: false, error: 'Password is required' }
  }

  if (password.length < minLength) {
    return { isValid: false, error: `Password must be at least ${minLength} characters` }
  }

  if (password.length > maxLength) {
    return { isValid: false, error: `Password must be less than ${maxLength} characters` }
  }

  if (requireUppercase && !/[A-Z]/.test(password)) {
    return { isValid: false, error: 'Password must contain at least one uppercase letter' }
  }

  if (requireLowercase && !/[a-z]/.test(password)) {
    return { isValid: false, error: 'Password must contain at least one lowercase letter' }
  }

  if (requireNumber && !/[0-9]/.test(password)) {
    return { isValid: false, error: 'Password must contain at least one number' }
  }

  if (requireSpecial && !/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
    return { isValid: false, error: 'Password must contain at least one special character' }
  }

  return { isValid: true }
}

/**
 * Validate name
 */
export function validateName(name: string, options: { minLength?: number; maxLength?: number } = {}): ValidationResult {
  const { minLength = 2, maxLength = 100 } = options

  if (!name || name.trim() === '') {
    return { isValid: false, error: 'Name is required' }
  }

  const trimmedName = name.trim()

  if (trimmedName.length < minLength) {
    return { isValid: false, error: `Name must be at least ${minLength} characters` }
  }

  if (trimmedName.length > maxLength) {
    return { isValid: false, error: `Name must be less than ${maxLength} characters` }
  }

  // Check for valid name characters (letters, spaces, hyphens, apostrophes)
  const namePattern = /^[a-zA-Z\s'-]+$/
  if (!namePattern.test(trimmedName)) {
    return { isValid: false, error: 'Name can only contain letters, spaces, hyphens, and apostrophes' }
  }

  return { isValid: true }
}

/**
 * Generic field validator
 */
export function validateField(value: string, rules: FieldValidation): ValidationResult {
  // Required check
  if (rules.required && (!value || value.trim() === '')) {
    return {
      isValid: false,
      error: rules.errorMessages?.required || 'This field is required',
    }
  }

  // Skip other validations if field is empty and not required
  if (!value || value.trim() === '') {
    return { isValid: true }
  }

  // Min length check
  if (rules.minLength && value.length < rules.minLength) {
    return {
      isValid: false,
      error: rules.errorMessages?.minLength || `Must be at least ${rules.minLength} characters`,
    }
  }

  // Max length check
  if (rules.maxLength && value.length > rules.maxLength) {
    return {
      isValid: false,
      error: rules.errorMessages?.maxLength || `Must be less than ${rules.maxLength} characters`,
    }
  }

  // Pattern check
  if (rules.pattern && !rules.pattern.test(value)) {
    return {
      isValid: false,
      error: rules.errorMessages?.pattern || 'Invalid format',
    }
  }

  // Custom validation
  if (rules.custom) {
    const customResult = rules.custom(value)
    if (!customResult.isValid) {
      return {
        isValid: false,
        error: rules.errorMessages?.custom || customResult.error || 'Validation failed',
      }
    }
  }

  return { isValid: true }
}

/**
 * Validate multiple fields at once
 */
export function validateForm(fields: Record<string, { value: string; rules: FieldValidation }>): {
  isValid: boolean
  errors: Record<string, string>
} {
  const errors: Record<string, string> = {}
  let isValid = true

  for (const [fieldName, { value, rules }] of Object.entries(fields)) {
    const result = validateField(value, rules)
    if (!result.isValid) {
      isValid = false
      if (result.error) {
        errors[fieldName] = result.error
      }
    }
  }

  return { isValid, errors }
}

/**
 * Sanitize input to prevent XSS
 */
export function sanitizeInput(input: string): string {
  return input
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;')
}

