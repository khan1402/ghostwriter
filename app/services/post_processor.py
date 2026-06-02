"""
Post-processing service - cleans and structures AI-generated content
"""

import re
from typing import List

from app.models.content_models import (
    ProcessedInput, ContentOutput, Section, Metadata, ExportFormats,
    ContentType
)


class PostProcessor:
    """Process and clean AI-generated content."""
    
    def __init__(self):
        pass
    
    def _clean_content(self, content: str) -> str:
        """Clean up common AI artifacts and formatting issues."""
        # Remove AI assistant prefixes
        content = re.sub(r'^(As an AI assistant|As an AI|I am an AI)[^\n]*\n?', '', content, flags=re.IGNORECASE)
        
        # Remove "Here is the..." prefixes
        content = re.sub(r'^(Here is (the|a)|Here\'s (the|a))[^\n]*\n?', '', content, flags=re.IGNORECASE)
        
        # Fix inconsistent line breaks
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # Remove trailing whitespace
        content = content.strip()
        
        return content
    
    def _extract_title(self, content: str) -> tuple:
        """Extract title from markdown content."""
        lines = content.split('\n')
        title = "Untitled"
        remaining_content = content
        
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                title = line[2:].strip()
                remaining_content = '\n'.join(lines[lines.index(line)+1:])
                break
            elif line.startswith('## '):
                title = line[3:].strip()
                remaining_content = '\n'.join(lines[lines.index(line)+1:])
                break
        
        return title, remaining_content
    
    def _parse_sections(self, content: str) -> List[Section]:
        """Parse content into sections based on markdown headers."""
        sections = []
        current_section = None
        current_content = []
        
        lines = content.split('\n')
        
        for line in lines:
            # Check for header
            header_match = re.match(r'^(#{1,3})\s+(.+)$', line)
            
            if header_match:
                # Save previous section if exists
                if current_section and current_content:
                    sections.append(Section(
                        type="body" if current_section != "Introduction" else "introduction",
                        title=current_section,
                        content='\n'.join(current_content).strip()
                    ))
                
                # Start new section
                current_section = header_match.group(2).strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Add final section
        if current_section and current_content:
            section_type = "conclusion" if any(word in current_section.lower() for word in ["conclusion", "wrap up", "final"]) else "body"
            if not sections:
                section_type = "introduction"
            sections.append(Section(
                type=section_type,
                title=current_section,
                content='\n'.join(current_content).strip()
            ))
        
        # If no sections found, treat entire content as body
        if not sections:
            sections.append(Section(
                type="body",
                content=content.strip()
            ))
        
        return sections
    
    def _count_words(self, content: str) -> int:
        """Count words in content."""
        words = re.findall(r'\b\w+\b', content)
        return len(words)
    
    def _extract_hashtags(self, content: str) -> List[str]:
        """Extract hashtags from content."""
        hashtags = re.findall(r'#\w+', content)
        return hashtags
    
    def _estimate_read_time(self, word_count: int) -> str:
        """Estimate reading time based on word count."""
        minutes = max(1, round(word_count / 200))  # Average 200 WPM
        return f"{minutes} minute{'s' if minutes > 1 else ''}"
    
    def _to_plain_text(self, content: str) -> str:
        """Convert markdown to plain text."""
        # Remove markdown headers
        text = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)
        # Remove other markdown
        text = re.sub(r'\*\*|__|\*|_|`', '', text)
        return text.strip()
    
    def process_blog_post(self, content: str, processed_input: ProcessedInput) -> ContentOutput:
        """Process blog post content."""
        cleaned = self._clean_content(content)
        title, remaining = self._extract_title(cleaned)
        sections = self._parse_sections(remaining)
        word_count = self._count_words(cleaned)
        
        # Extract SEO keywords (simple approach)
        seo_keywords = []
        if processed_input.context.topic:
            words = processed_input.context.topic.lower().split()
            seo_keywords = [w for w in words if len(w) > 3][:5]
        
        metadata = Metadata(
            word_count=word_count,
            estimated_read_time=self._estimate_read_time(word_count),
            seo_keywords=seo_keywords
        )
        
        export_formats = ExportFormats(
            markdown=cleaned,
            plain_text=self._to_plain_text(cleaned),
            pdf_ready=True
        )
        
        return ContentOutput(
            content_type=ContentType.BLOG_POST,
            title=title,
            sections=sections,
            metadata=metadata,
            export_formats=export_formats,
            raw_content=cleaned
        )
    
    def process_email(self, content: str, processed_input: ProcessedInput) -> ContentOutput:
        """Process email content."""
        cleaned = self._clean_content(content)
        
        # Extract subject line
        subject = "No Subject"
        body = cleaned
        subject_match = re.search(r'^Subject:\s*(.+)$', cleaned, re.MULTILINE | re.IGNORECASE)
        if subject_match:
            subject = subject_match.group(1).strip()
            body = re.sub(r'^Subject:.+$', '', cleaned, flags=re.MULTILINE).strip()
        
        word_count = self._count_words(body)
        
        sections = [
            Section(type="subject", content=subject),
            Section(type="body", content=body)
        ]
        
        metadata = Metadata(
            word_count=word_count,
            estimated_read_time=self._estimate_read_time(word_count)
        )
        
        export_formats = ExportFormats(
            markdown=cleaned,
            plain_text=self._to_plain_text(cleaned),
            pdf_ready=True
        )
        
        return ContentOutput(
            content_type=ContentType.EMAIL,
            title=subject,
            sections=sections,
            metadata=metadata,
            export_formats=export_formats,
            raw_content=cleaned
        )
    
    def process_story(self, content: str, processed_input: ProcessedInput) -> ContentOutput:
        """Process story content."""
        cleaned = self._clean_content(content)
        title, remaining = self._extract_title(cleaned)
        
        # For stories, we might not have clear sections, so treat as single narrative
        sections = [Section(type="narrative", content=remaining.strip())]
        
        word_count = self._count_words(cleaned)
        
        metadata = Metadata(
            word_count=word_count,
            estimated_read_time=self._estimate_read_time(word_count)
        )
        
        export_formats = ExportFormats(
            markdown=cleaned,
            plain_text=self._to_plain_text(cleaned),
            pdf_ready=True
        )
        
        return ContentOutput(
            content_type=ContentType.STORY,
            title=title,
            sections=sections,
            metadata=metadata,
            export_formats=export_formats,
            raw_content=cleaned
        )
    
    def process_social_media(self, content: str, processed_input: ProcessedInput) -> ContentOutput:
        """Process social media content."""
        cleaned = self._clean_content(content)
        
        # Extract hashtags
        hashtags = self._extract_hashtags(cleaned)
        
        # Remove hashtags from main content for word count
        content_without_tags = re.sub(r'#\w+', '', cleaned).strip()
        
        # Get character count
        char_count = len(content_without_tags)
        
        sections = [Section(type="post", content=cleaned)]
        
        metadata = Metadata(
            word_count=self._count_words(cleaned),
            character_count=char_count,
            hashtags=hashtags
        )
        
        export_formats = ExportFormats(
            markdown=cleaned,
            plain_text=self._to_plain_text(cleaned),
            pdf_ready=False  # PDF not typically needed for social media
        )
        
        return ContentOutput(
            content_type=ContentType.SOCIAL_MEDIA,
            title="Social Media Post",
            sections=sections,
            metadata=metadata,
            export_formats=export_formats,
            raw_content=cleaned
        )
