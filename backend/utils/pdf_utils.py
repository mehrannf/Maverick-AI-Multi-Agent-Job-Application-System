"""
PDF utilities for parsing and generating PDF files.
"""

import io
from typing import Dict, Any, Optional
from pathlib import Path
import tempfile
import os

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text content from PDF bytes.
    
    Args:
        pdf_bytes: PDF file as bytes
    
    Returns:
        Extracted text content
    """
    if not PYPDF2_AVAILABLE and not PDFPLUMBER_AVAILABLE:
        raise ImportError("PDF parsing libraries not available. Install PyPDF2 or pdfplumber.")
    
    text_content = []
    
    # Try pdfplumber first (better text extraction)
    if PDFPLUMBER_AVAILABLE:
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            with pdfplumber.open(pdf_file) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            return "\n\n".join(text_content)
        except Exception as e:
            print(f"pdfplumber extraction failed: {e}, trying PyPDF2...")
    
    # Fallback to PyPDF2
    if PYPDF2_AVAILABLE:
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
            return "\n\n".join(text_content)
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    raise Exception("No PDF parsing library available")


def markdown_to_html(markdown_text: str) -> str:
    """
    Convert markdown text to HTML.
    
    Args:
        markdown_text: Markdown formatted text
    
    Returns:
        HTML formatted text
    """
    if not MARKDOWN_AVAILABLE:
        # Simple fallback - just return as plain text
        return markdown_text.replace('\n', '<br/>')
    
    try:
        html = markdown.markdown(markdown_text, extensions=['extra', 'nl2br'])
        return html
    except Exception as e:
        print(f"Markdown conversion failed: {e}")
        return markdown_text.replace('\n', '<br/>')


def generate_pdf_from_text(
    content: str,
    output_path: str,
    title: str = "Document",
    format_type: str = "markdown"
) -> str:
    """
    Generate a PDF file from text/markdown content.
    
    Args:
        content: Document content (markdown or plain text)
        output_path: Path where PDF will be saved
        title: Document title
        format_type: Content format ("markdown", "html", "plain")
    
    Returns:
        Path to generated PDF file
    """
    if not REPORTLAB_AVAILABLE:
        raise ImportError("ReportLab not available. Install reportlab library.")
    
    # Convert markdown to plain text for PDF
    if format_type == "markdown":
        # Simple markdown to plain text conversion
        # Remove markdown syntax
        plain_text = content
        # Remove headers
        import re
        plain_text = re.sub(r'^#+\s+(.+)$', r'\1', plain_text, flags=re.MULTILINE)
        # Remove bold/italic
        plain_text = re.sub(r'\*\*(.+?)\*\*', r'\1', plain_text)
        plain_text = re.sub(r'\*(.+?)\*', r'\1', plain_text)
        # Remove links
        plain_text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', plain_text)
    else:
        plain_text = content
    
    # Create PDF
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18
    )
    
    # Container for the 'Flowable' objects
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='black',
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Normal style
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_LEFT,
        spaceAfter=12
    )
    
    # Add title
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Split content into paragraphs and add to story
    paragraphs = plain_text.split('\n\n')
    for para in paragraphs:
        if para.strip():
            # Clean up the paragraph
            para = para.strip()
            # Replace newlines within paragraph with spaces
            para = ' '.join(para.split('\n'))
            # Escape HTML special characters
            para = para.replace('&', '&amp;')
            para = para.replace('<', '&lt;')
            para = para.replace('>', '&gt;')
            
            story.append(Paragraph(para, normal_style))
            story.append(Spacer(1, 0.1*inch))
    
    # Build PDF
    doc.build(story)
    
    return output_path


def generate_pdf_from_content(
    content: str,
    filename: str,
    format_type: str = "markdown",
    output_dir: Optional[str] = None
) -> str:
    """
    Generate a PDF file from content and return the file path.
    
    Args:
        content: Document content
        filename: Name for the PDF file (without extension)
        format_type: Content format ("markdown", "html", "plain")
        output_dir: Directory to save PDF (defaults to temp directory)
    
    Returns:
        Full path to generated PDF file
    """
    if output_dir is None:
        output_dir = tempfile.gettempdir()
    
    # Ensure output directory exists
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate PDF file path
    pdf_filename = f"{filename}.pdf"
    pdf_path = os.path.join(output_dir, pdf_filename)
    
    # Generate PDF
    generate_pdf_from_text(content, pdf_path, title=filename, format_type=format_type)
    
    return pdf_path


def save_pdf_to_storage(
    content: str,
    filename: str,
    user_id: int,
    format_type: str = "markdown",
    storage_base: str = "generated_documents"
) -> str:
    """
    Save PDF to a user-specific storage location.
    
    Args:
        content: Document content
        filename: Name for the PDF file
        user_id: User ID for organizing files
        format_type: Content format
        storage_base: Base directory for storage
    
    Returns:
        Relative path to saved PDF file
    """
    # Create user-specific directory
    user_dir = os.path.join(storage_base, f"user_{user_id}")
    Path(user_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate PDF
    pdf_path = generate_pdf_from_content(
        content=content,
        filename=filename,
        format_type=format_type,
        output_dir=user_dir
    )
    
    # Return relative path
    return os.path.join(user_dir, f"{filename}.pdf")

