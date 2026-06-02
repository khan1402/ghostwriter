"""
Pydantic models for content generation input/output validation
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Dict, Any
from enum import Enum


class ContentType(str, Enum):
    """Supported content types."""
    BLOG_POST = "blog_post"
    EMAIL = "email"
    STORY = "story"
    SOCIAL_MEDIA = "social_media"


# ============== Raw Input Models ==============

class BlogPostInput(BaseModel):
    """Raw input for blog post generation."""
    topic: str = Field(..., min_length=3, max_length=200)
    target_audience: str = Field(..., min_length=3, max_length=100)
    word_count: str = Field(..., description="Word count range or number")
    tone: Literal["professional", "casual", "engaging", "formal", "humorous"]
    seo_focus: bool = False
    expertise_level: Literal["beginner", "intermediate", "advanced"] = "beginner"


class EmailInput(BaseModel):
    """Raw input for email generation."""
    purpose: str = Field(..., min_length=5, max_length=300)
    recipient_context: str = Field(..., min_length=5, max_length=200)
    key_points: str = Field(..., min_length=10, max_length=1000)
    tone: Literal["professional", "casual", "friendly", "formal", "urgent"]
    urgency_level: Literal["low", "medium", "high"] = "medium"
    include_cta: bool = False


class StoryInput(BaseModel):
    """Raw input for story generation."""
    genre: str = Field(..., min_length=3, max_length=50)
    characters: str = Field(..., min_length=5, max_length=300)
    setting: str = Field(..., min_length=5, max_length=200)
    length: Literal["short", "medium", "long"] = "medium"
    style: Literal["descriptive", "dialogue-heavy", "action-packed", "reflective"] = "descriptive"
    target_audience: Literal["children", "young_adult", "adult", "all_ages"] = "adult"
    mood: Literal["happy", "sad", "mysterious", "thrilling", "romantic"] = "mysterious"


class SocialMediaInput(BaseModel):
    """Raw input for social media content generation."""
    product_service: str = Field(..., min_length=5, max_length=200)
    platform: Literal["twitter", "linkedin", "instagram", "facebook"]
    goal: str = Field(..., min_length=5, max_length=200)
    tone: Literal["professional", "casual", "witty", "inspirational", "promotional"]
    include_cta: bool = False
    include_hashtags: bool = True


# ============== Processed Input Models ==============

class Context(BaseModel):
    """Context information for content generation."""
    topic: Optional[str] = None
    audience: Optional[str] = None
    tone: Optional[str] = None
    purpose: Optional[str] = None
    recipient: Optional[str] = None
    genre: Optional[str] = None
    characters: Optional[str] = None
    setting: Optional[str] = None
    platform: Optional[str] = None
    product: Optional[str] = None
    goal: Optional[str] = None


class Specifications(BaseModel):
    """Content specifications."""
    word_target: Optional[int] = None
    seo_enabled: Optional[bool] = None
    expertise: Optional[str] = None
    urgency: Optional[str] = None
    cta_enabled: Optional[bool] = None
    length: Optional[str] = None
    style: Optional[str] = None
    mood: Optional[str] = None
    hashtags_enabled: Optional[bool] = None
    platform_type: Optional[str] = None


class GenerationParams(BaseModel):
    """AI generation parameters."""
    temperature: float = 0.7
    max_tokens: int = 1500
    top_p: float = 0.9


class ProcessedInput(BaseModel):
    """Processed and normalized input ready for prompt generation."""
    content_type: ContentType
    context: Context
    specifications: Specifications
    generation_params: GenerationParams
    prompt_template: str


# ============== Output Models ==============

class Section(BaseModel):
    """Content section."""
    type: str
    title: Optional[str] = None
    content: str


class Metadata(BaseModel):
    """Content metadata."""
    word_count: int
    estimated_read_time: Optional[str] = None
    seo_keywords: Optional[List[str]] = None
    character_count: Optional[int] = None
    hashtags: Optional[List[str]] = None


class ExportFormats(BaseModel):
    """Available export formats."""
    markdown: str
    plain_text: str
    pdf_ready: bool


class ContentOutput(BaseModel):
    """Final processed content output."""
    content_type: ContentType
    title: str
    sections: List[Section]
    metadata: Metadata
    export_formats: ExportFormats
    raw_content: str
