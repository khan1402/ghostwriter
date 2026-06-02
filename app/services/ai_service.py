"""
AI Service - Integration with Groq API (Free Tier)
Uses Llama 3 and other open-source models
"""

import os
import httpx

from app.models.content_models import ProcessedInput


class AIService:
    """Service for AI content generation using Groq API."""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.1-8b-instant"  # Free tier model, fast and capable
        # Alternative models available on Groq free tier:
        # - "llama-3.1-70b-versatile" (more capable, still free)
        # - "mixtral-8x7b-32768" (good for longer content)
        # - "gemma-7b-it" (lightweight)
    
    async def generate_content(self, processed_input: ProcessedInput) -> str:
        """
        Generate content using Groq API.
        
        Args:
            processed_input: Processed and normalized input with prompt template
            
        Returns:
            Generated content as string
            
        Raises:
            Exception: If API call fails or returns invalid response
        """
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not set. Please set your Groq API key in environment variables. "
                "Get a free API key at: https://console.groq.com/keys"
            )
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional content creator. Generate high-quality, well-structured content based on the user's request. Follow the format instructions carefully."
                },
                {
                    "role": "user",
                    "content": processed_input.prompt_template
                }
            ],
            "temperature": processed_input.generation_params.temperature,
            "max_tokens": processed_input.generation_params.max_tokens,
            "top_p": processed_input.generation_params.top_p,
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if "choices" in data and len(data["choices"]) > 0:
                        content = data["choices"][0]["message"]["content"]
                        return content
                    else:
                        raise Exception("Invalid response structure from AI API")
                elif response.status_code == 401:
                    raise Exception("Invalid API key. Please check your GROQ_API_KEY.")
                elif response.status_code == 429:
                    raise Exception("Rate limit exceeded. Please wait a moment and try again.")
                else:
                    error_data = response.json() if response.text else {"error": "Unknown error"}
                    raise Exception(f"API Error {response.status_code}: {error_data}")
                    
        except httpx.TimeoutException:
            raise Exception("Request timed out. The AI service is taking too long to respond.")
        except httpx.ConnectError:
            raise Exception("Failed to connect to AI service. Please check your internet connection.")
        except Exception as e:
            raise Exception(f"Failed to generate content: {str(e)}")
    
    def get_available_models(self) -> list:
        """Get list of available models on Groq free tier."""
        return [
            {
                "id": "llama-3.1-8b-instant",
                "name": "Llama 3.1 8B Instant",
                "description": "Fast, efficient model great for most content generation tasks",
                "context_window": 128000
            },
            {
                "id": "llama-3.1-70b-versatile",
                "name": "Llama 3.1 70B Versatile",
                "description": "More powerful model for complex content generation",
                "context_window": 128000
            },
            {
                "id": "mixtral-8x7b-32768",
                "name": "Mixtral 8x7B",
                "description": "Good for longer content and creative writing",
                "context_window": 32768
            },
            {
                "id": "gemma-7b-it",
                "name": "Gemma 7B",
                "description": "Lightweight model for quick generation",
                "context_window": 8192
            }
        ]
