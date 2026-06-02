"""
Export service - handles content export to various formats
"""

import os
import re
from datetime import datetime

# For PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


class ExportService:
    """Service for exporting content to various formats."""
    
    def __init__(self):
        self.exports_dir = os.path.join(os.path.dirname(__file__), "..", "..", "exports")
        os.makedirs(self.exports_dir, exist_ok=True)
    
    def _sanitize_filename(self, title: str) -> str:
        """Sanitize title for use as filename."""
        sanitized = re.sub(r'[^\w\s-]', '', title)
        sanitized = re.sub(r'[-\s]+', '_', sanitized)
        return sanitized[:50]  # Limit length
    
    def _generate_filepath(self, title: str, extension: str) -> str:
        """Generate unique filepath for export."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self._sanitize_filename(title)}_{timestamp}.{extension}"
        return os.path.join(self.exports_dir, filename)
    
    def to_markdown(self, content: str, title: str) -> str:
        """
        Export content as Markdown file.
        
        Args:
            content: Markdown content to export
            title: Document title
            
        Returns:
            Path to exported file
        """
        filepath = self._generate_filepath(title, "md")
        
        # Add metadata header
        header = f"""---
title: {title}
created: {datetime.now().isoformat()}
---

"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(header + content)
        
        return filepath
    
    def to_plain_text(self, content: str, title: str) -> str:
        """
        Export content as plain text file.
        
        Args:
            content: Content to export (will be stripped of markdown)
            title: Document title
            
        Returns:
            Path to exported file
        """
        filepath = self._generate_filepath(title, "txt")
        
        # Convert markdown to plain text
        text = self._markdown_to_text(content)
        
        # Add simple header
        header = f"{title}\n{'=' * len(title)}\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(header + text)
        
        return filepath
    
    def _markdown_to_text(self, markdown: str) -> str:
        """Convert markdown to plain text."""
        text = markdown
        
        # Remove headers but keep the text
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
        
        # Remove bold/italic markers
        text = re.sub(r'\*\*|__', '', text)
        text = re.sub(r'\*|_', '', text)
        
        # Remove code blocks
        text = re.sub(r'```[\s\S]*?```', '', text)
        text = re.sub(r'`([^`]+)`', r'\1', text)
        
        # Remove links but keep text
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Clean up extra whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()
    
    def to_pdf(self, content: str, title: str) -> str:
        """
        Export content as PDF file.
        
        Args:
            content: Markdown content to export
            title: Document title
            
        Returns:
            Path to exported PDF file
            
        Raises:
            Exception: If PDF generation fails or dependencies not available
        """
        if not PDF_AVAILABLE:
            raise Exception("PDF generation not available. Install reportlab: pip install reportlab")
        
        filepath = self._generate_filepath(title, "pdf")
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Container for elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor='#1a1a1a',
            spaceAfter=30,
            alignment=TA_CENTER
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor='#333333',
            spaceAfter=12,
            spaceBefore=12
        )
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            leading=14,
            spaceAfter=10
        )
        
        # Add title
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Parse and add content
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                elements.append(Spacer(1, 0.1 * inch))
                continue
            
            # Handle headers
            if line.startswith('# '):
                # Skip main title as it's already added
                continue
            elif line.startswith('## '):
                elements.append(Paragraph(line[3:], heading_style))
            elif line.startswith('### '):
                elements.append(Paragraph(line[4:], styles['Heading3']))
            else:
                # Regular paragraph
                # Convert markdown bold/italic to HTML-like tags for ReportLab
                line = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line)
                line = re.sub(r'\*(.+?)\*', r'<i>\1</i>', line)
                elements.append(Paragraph(line, body_style))
        
        # Build PDF
        doc.build(elements)
        
        return filepath
    
    def cleanup_old_exports(self, max_age_hours: int = 24):
        """
        Clean up old export files.
        
        Args:
            max_age_hours: Maximum age of files to keep
        """
        import time
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for filename in os.listdir(self.exports_dir):
            filepath = os.path.join(self.exports_dir, filename)
            if os.path.isfile(filepath):
                file_age = current_time - os.path.getmtime(filepath)
                if file_age > max_age_seconds:
                    os.remove(filepath)
