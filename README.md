# Ghostwriter 📝

AI-powered content generation platform built with Python + FastAPI. Generate blog posts, emails, stories, and social media content in seconds using free AI models via Groq.

![Ghostwriter Screenshot](https://via.placeholder.com/800x400/1e293b/6366f1?text=Ghostwriter+AI+Content+Platform)

## Features ✨

- **4 Content Types**: Blog Posts, Emails, Stories, Social Media Posts
- **Free AI Models**: Uses Groq's free tier (Llama 3, Mixtral)
- **No Registration Required**: Each generation is independent
- **Export Options**: Markdown, Plain Text, PDF
- **Edit Before Export**: Full content editor with live preview
- **Sub-60s Generation**: Fast AI responses
- **Dockerized**: One-command setup

## Tech Stack 🛠️

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python 3.11) |
| Frontend | Jinja2 Templates + HTMX |
| AI API | Groq (Free Tier) |
| Styling | Custom CSS (Dark Theme) |
| PDF Export | ReportLab |
| Container | Docker + Docker Compose |

## Quick Start 🚀

### Prerequisites

- Docker & Docker Compose installed
- Free Groq API key ([Get one here](https://console.groq.com/keys))

### 1. Clone and Setup

```bash
# Extract the project
cd ghostwriter

# Set your Groq API key
export GROQ_API_KEY="your_api_key_here"
```

### 2. Run with Docker

```bash
docker-compose up --build
```

### 3. Access the App

Open your browser: **http://localhost:8000**

That's it! No other setup needed. 🎉

## Project Structure 📁

```
ghostwriter/
├── app/
│   ├── main.py                 # FastAPI application entry
│   ├── models/
│   │   └── content_models.py   # Pydantic data models
│   ├── services/
│   │   ├── input_processor.py  # Input validation & normalization
│   │   ├── ai_service.py       # Groq API integration
│   │   ├── post_processor.py   # Content cleaning & formatting
│   │   └── export_service.py   # Export to MD/TXT/PDF
│   ├── templates/
│   │   ├── index.html          # Main page
│   │   └── forms/              # Content type forms
│   └── static/
│       ├── css/style.css       # Styles
│       └── js/app.js           # Frontend logic
├── prompts/                    # AI prompt templates
│   ├── blog_post.txt
│   ├── email.txt
│   ├── story.txt
│   └── social_media.txt
├── exports/                    # Generated exports (auto-created)
├── Dockerfile                  # Container definition
├── docker-compose.yml          # Orchestration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Content Types 📋

### Blog Post Generator
**Input**: Topic, target audience, word count, tone, SEO focus, expertise level  
**Output**: Structured article with title, intro, body sections, conclusion  
**Parameters**: Professional, casual, engaging, formal, humorous tones

### Email Composer
**Input**: Purpose, recipient context, key points, tone, urgency  
**Output**: Subject line + email body  
**Parameters**: Professional, casual, friendly, formal, urgent tones

### Story Writer
**Input**: Genre, characters, setting, length, style, mood  
**Output**: Complete narrative with proper structure  
**Parameters**: Descriptive, dialogue-heavy, action-packed, reflective styles

### Social Media Creator
**Input**: Product/service, platform, goal, tone  
**Output**: Platform-optimized post with hashtags  
**Parameters**: Twitter/X, LinkedIn, Instagram, Facebook

## How It Works 🔧

```
User Input → Input Processor → Prompt Template → Groq AI → Post Processor → Editor → Export
```

1. **Input Processing**: Validates and normalizes user input
2. **Prompt Engineering**: Injects parameters into content-type templates
3. **AI Generation**: Sends to Groq API (Llama 3.1 8B)
4. **Post Processing**: Cleans, structures, and validates output
5. **Export**: Converts to Markdown, Plain Text, or PDF

## Environment Variables 🔐

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Your Groq API key (free at console.groq.com) |

## Development 💻

### Run Locally (without Docker)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set API key
export GROQ_API_KEY="your_key"

# Run
uvicorn app.main:app --reload
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main application |
| `/form/{type}` | GET | Get content type form |
| `/generate/blog-post` | POST | Generate blog post |
| `/generate/email` | POST | Generate email |
| `/generate/story` | POST | Generate story |
| `/generate/social-media` | POST | Generate social post |
| `/export/markdown` | POST | Export as Markdown |
| `/export/text` | POST | Export as Plain Text |
| `/export/pdf` | POST | Export as PDF |
| `/health` | GET | Health check |

## Free Tier Limits ⚠️

Groq free tier includes:
- **Rate Limit**: 20 requests/minute
- **Daily Limit**: Generous daily quota
- **Models Available**:
  - Llama 3.1 8B Instant (fast, recommended)
  - Llama 3.1 70B Versatile (more capable)
  - Mixtral 8x7B (good for long content)

If you hit limits, wait a minute and retry.

## Troubleshooting 🔍

### "GROQ_API_KEY not set"
Set your API key: `export GROQ_API_KEY="your_key"`

### "Rate limit exceeded"
Wait 60 seconds and retry. Free tier has rate limits.

### Container won't start
Check Docker logs: `docker-compose logs ghostwriter`

### PDF export fails
Ensure ReportLab is installed: `pip install reportlab`

## Customization 🎨

### Change AI Model
Edit `app/services/ai_service.py`:
```python
self.model = "llama-3.1-70b-versatile"  # More powerful
```

### Modify Prompts
Edit files in `prompts/` directory to customize AI instructions.

### Add New Content Type
1. Create model in `app/models/content_models.py`
2. Add prompt template in `prompts/`
3. Add processor methods in `app/services/`
4. Create form template in `app/templates/forms/`
5. Add endpoint in `app/main.py`

## License 📄

MIT License - Free for educational and personal use.

## Acknowledgments 🙏

- [Groq](https://groq.com) for free AI API access
- [FastAPI](https://fastapi.tiangolo.com) for the amazing framework
- [HTMX](https://htmx.org) for seamless frontend interactions

---

**Made for educational purposes** 🎓
