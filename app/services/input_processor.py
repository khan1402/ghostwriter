"""
Input processing service - validates and normalizes user input
"""

import os
from jinja2 import Template

from app.models.content_models import (
    BlogPostInput, EmailInput, StoryInput, SocialMediaInput,
    ProcessedInput, Context, Specifications, GenerationParams,
    ContentType
)


class InputProcessor:
    """Process and normalize user input for content generation."""
    
    def __init__(self):
        self.prompts_dir = os.path.join(os.path.dirname(__file__), "..", "..", "prompts")
    
    def _load_template(self, content_type: str) -> str:
        """Load prompt template from file."""
        template_path = os.path.join(self.prompts_dir, f"{content_type}.txt")
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _parse_word_count(self, word_count_str: str) -> int:
        """Parse word count from various formats."""
        # Handle ranges like "800-1000"
        if '-' in word_count_str:
            parts = word_count_str.split('-')
            return (int(parts[0]) + int(parts[1])) // 2
        # Handle single numbers
        return int(word_count_str)
    
    def _get_tone_instructions(self, tone: str, content_type: str) -> str:
        """Get detailed tone instructions based on tone type."""
        tone_map = {
            "professional": "professional and authoritative, suitable for business contexts",
            "casual": "casual and conversational, like talking to a friend",
            "engaging": "engaging and captivating, keeping the reader interested",
            "formal": "formal and academic, with precise language",
            "humorous": "light-hearted and humorous, with appropriate wit",
            "friendly": "warm and friendly, building rapport",
            "urgent": "urgent and compelling, driving immediate action",
            "witty": "clever and witty, with smart wordplay",
            "inspirational": "inspirational and motivational, uplifting the reader",
            "promotional": "promotional and persuasive, highlighting benefits",
            "descriptive": "richly descriptive, painting vivid pictures",
            "dialogue-heavy": "dialogue-focused, with natural conversation",
            "action-packed": "fast-paced and action-oriented",
            "reflective": "thoughtful and reflective, encouraging contemplation"
        }
        return tone_map.get(tone, tone)
    
    def _calculate_tokens(self, word_target: int) -> int:
        """Calculate max tokens based on word target (approximate)."""
        # Average 1.3 tokens per word + buffer for formatting
        return int(word_target * 1.5) + 200
    
    def process_blog_post(self, input_data: BlogPostInput) -> ProcessedInput:
        """Process blog post input."""
        word_target = self._parse_word_count(input_data.word_count)
        
        context = Context(
            topic=input_data.topic,
            audience=input_data.target_audience,
            tone=input_data.tone
        )
        
        specifications = Specifications(
            word_target=word_target,
            seo_enabled=input_data.seo_focus,
            expertise=input_data.expertise_level
        )
        
        generation_params = GenerationParams(
            temperature=0.7,
            max_tokens=self._calculate_tokens(word_target),
            top_p=0.9
        )
        
        # Load and render template
        template_str = self._load_template("blog_post")
        template = Template(template_str)
        
        prompt_template = template.render(
            content_type="blog posts",
            topic=input_data.topic,
            audience=input_data.target_audience,
            tone=input_data.tone,
            tone_instructions=self._get_tone_instructions(input_data.tone, "blog_post"),
            word_target=word_target,
            expertise=input_data.expertise_level,
            section_count=max(3, word_target // 300),
            seo_enabled=input_data.seo_focus
        )
        
        return ProcessedInput(
            content_type=ContentType.BLOG_POST,
            context=context,
            specifications=specifications,
            generation_params=generation_params,
            prompt_template=prompt_template
        )
    
    def process_email(self, input_data: EmailInput) -> ProcessedInput:
        """Process email input."""
        context = Context(
            purpose=input_data.purpose,
            recipient=input_data.recipient_context,
            tone=input_data.tone
        )
        
        specifications = Specifications(
            urgency=input_data.urgency_level,
            cta_enabled=input_data.include_cta
        )
        
        generation_params = GenerationParams(
            temperature=0.6,
            max_tokens=800,
            top_p=0.85
        )
        
        template_str = self._load_template("email")
        template = Template(template_str)
        
        prompt_template = template.render(
            tone=input_data.tone,
            tone_instructions=self._get_tone_instructions(input_data.tone, "email"),
            urgency=input_data.urgency_level,
            purpose=input_data.purpose,
            recipient=input_data.recipient_context,
            key_points=input_data.key_points,
            cta_enabled=input_data.include_cta
        )
        
        return ProcessedInput(
            content_type=ContentType.EMAIL,
            context=context,
            specifications=specifications,
            generation_params=generation_params,
            prompt_template=prompt_template
        )
    
    def process_story(self, input_data: StoryInput) -> ProcessedInput:
        """Process story input."""
        length_words = {"short": 500, "medium": 1000, "long": 2000}
        word_target = length_words.get(input_data.length, 1000)
        
        context = Context(
            genre=input_data.genre,
            characters=input_data.characters,
            setting=input_data.setting
        )
        
        specifications = Specifications(
            length=input_data.length,
            style=input_data.style,
            mood=input_data.mood,
            word_target=word_target
        )
        
        generation_params = GenerationParams(
            temperature=0.8,  # Higher for creativity
            max_tokens=self._calculate_tokens(word_target),
            top_p=0.92
        )
        
        template_str = self._load_template("story")
        template = Template(template_str)
        
        prompt_template = template.render(
            genre=input_data.genre,
            audience=input_data.target_audience,
            mood=input_data.mood,
            style=input_data.style,
            style_instructions=self._get_tone_instructions(input_data.style, "story"),
            characters=input_data.characters,
            setting=input_data.setting,
            length=input_data.length,
            word_target=word_target
        )
        
        return ProcessedInput(
            content_type=ContentType.STORY,
            context=context,
            specifications=specifications,
            generation_params=generation_params,
            prompt_template=prompt_template
        )
    
    def process_social_media(self, input_data: SocialMediaInput) -> ProcessedInput:
        """Process social media input."""
        context = Context(
            product=input_data.product_service,
            platform=input_data.platform,
            goal=input_data.goal
        )
        
        specifications = Specifications(
            platform_type=input_data.platform,
            cta_enabled=input_data.include_cta,
            hashtags_enabled=input_data.include_hashtags
        )
        
        generation_params = GenerationParams(
            temperature=0.75,
            max_tokens=600,
            top_p=0.88
        )
        
        template_str = self._load_template("social_media")
        template = Template(template_str)
        
        prompt_template = template.render(
            platform=input_data.platform,
            tone=input_data.tone,
            tone_instructions=self._get_tone_instructions(input_data.tone, "social_media"),
            product=input_data.product_service,
            goal=input_data.goal,
            cta_enabled=input_data.include_cta,
            hashtags_enabled=input_data.include_hashtags
        )
        
        return ProcessedInput(
            content_type=ContentType.SOCIAL_MEDIA,
            context=context,
            specifications=specifications,
            generation_params=generation_params,
            prompt_template=prompt_template
        )
