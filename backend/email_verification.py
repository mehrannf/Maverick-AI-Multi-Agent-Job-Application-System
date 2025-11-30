"""
Email verification utilities.
"""
import secrets
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import User
from typing import Optional

# Store verification tokens in memory (in production, use Redis or database)
verification_tokens = {}


def generate_verification_token() -> str:
    """Generate a secure verification token."""
    return secrets.token_urlsafe(32)


def create_verification_token(user_id: int, email: str) -> str:
    """Create and store a verification token for a user."""
    token = generate_verification_token()
    verification_tokens[token] = {
        "user_id": user_id,
        "email": email,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(days=7)  # Token expires in 7 days
    }
    return token


def verify_token(token: str) -> Optional[dict]:
    """Verify a token and return user info if valid."""
    if token not in verification_tokens:
        return None
    
    token_data = verification_tokens[token]
    
    # Check if token expired
    if datetime.utcnow() > token_data["expires_at"]:
        del verification_tokens[token]
        return None
    
    return token_data


def delete_verification_token(token: str):
    """Delete a verification token after use."""
    if token in verification_tokens:
        del verification_tokens[token]


def send_verification_email(email: str, token: str, base_url: str = "http://localhost:3000"):
    """
    Send verification email.
    In production, integrate with email service (SendGrid, AWS SES, etc.)
    For now, just print the verification link.
    """
    verification_url = f"{base_url}/verify-email?token={token}"
    
    # In production, send actual email here
    print(f"\n{'='*60}")
    print(f"EMAIL VERIFICATION")
    print(f"{'='*60}")
    print(f"To: {email}")
    print(f"Subject: Verify your Maverick AI account")
    print(f"\nClick this link to verify your email:")
    print(f"{verification_url}")
    print(f"{'='*60}\n")
    
    # TODO: Integrate with email service
    # Example with SendGrid:
    # import sendgrid
    # sg = sendgrid.SendGridAPIClient(api_key=os.environ.get('SENDGRID_API_KEY'))
    # message = Mail(
    #     from_email='noreply@maverick.ai',
    #     to_emails=email,
    #     subject='Verify your Maverick AI account',
    #     html_content=f'<a href="{verification_url}">Click here to verify</a>'
    # )
    # sg.send(message)

