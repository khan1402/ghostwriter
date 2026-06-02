"""
Ghostwriter - AI Content Generation Platform
FastAPI Backend Application
"""

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Literal
from datetime import datetime

# ✅ FIXED IMPORTS (now using app.)
from app.models.content_models import (
    BlogPostInput,
    EmailInput,
    StoryInput,
    SocialMediaInput,
    ContentType,
)

from app.services.input_processor import InputProcessor
from app.services.ai_service import AIService
from app.services.post_processor import PostProcessor
from app.services.export_service import ExportService


# Initialize FastAPI app
app = FastAPI(
    title="Ghostwriter",
    description="AI-powered content generation platform",
    version="1.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Initialize services
input_processor = InputProcessor()
ai_service = AIService()
post_processor = PostProcessor()
export_service = ExportService()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/form/{content_type}", response_class=HTMLResponse)
async def get_form(request: Request, content_type: ContentType):
    return templates.TemplateResponse(
        f"forms/{content_type.value}.html",
        {"request": request, "content_type": content_type}
    )


@app.post("/generate/blog-post")
async def generate_blog_post(
    topic: str = Form(...),
    target_audience: str = Form(...),
    word_count: str = Form(...),
    tone: Literal["professional", "casual", "engaging", "formal", "humorous"] = Form(...),
    seo_focus: bool = Form(False),
    expertise_level: Literal["beginner", "intermediate", "advanced"] = Form("beginner")
):
    try:
        raw_input = BlogPostInput(
            topic=topic,
            target_audience=target_audience,
            word_count=word_count,
            tone=tone,
            seo_focus=seo_focus,
            expertise_level=expertise_level
        )

        processed = input_processor.process_blog_post(raw_input)
        content = await ai_service.generate_content(processed)
        output = post_processor.process_blog_post(content, processed)

        return JSONResponse(content=output.dict())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate/email")
async def generate_email(
    purpose: str = Form(...),
    recipient_context: str = Form(...),
    key_points: str = Form(...),
    tone: Literal["professional", "casual", "friendly", "formal", "urgent"] = Form(...),
    urgency_level: Literal["low", "medium", "high"] = Form("medium"),
    include_cta: bool = Form(False)
):
    try:
        raw_input = EmailInput(
            purpose=purpose,
            recipient_context=recipient_context,
            key_points=key_points,
            tone=tone,
            urgency_level=urgency_level,
            include_cta=include_cta
        )

        processed = input_processor.process_email(raw_input)
        content = await ai_service.generate_content(processed)
        output = post_processor.process_email(content, processed)

        return JSONResponse(content=output.dict())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate/story")
async def generate_story(
    genre: str = Form(...),
    characters: str = Form(...),
    setting: str = Form(...),
    length: Literal["short", "medium", "long"] = Form("medium"),
    style: Literal["descriptive", "dialogue-heavy", "action-packed", "reflective"] = Form("descriptive"),
    target_audience: Literal["children", "young_adult", "adult", "all_ages"] = Form("adult"),
    mood: Literal["happy", "sad", "mysterious", "thrilling", "romantic"] = Form("mysterious")
):
    try:
        raw_input = StoryInput(
            genre=genre,
            characters=characters,
            setting=setting,
            length=length,
            style=style,
            target_audience=target_audience,
            mood=mood
        )

        processed = input_processor.process_story(raw_input)
        content = await ai_service.generate_content(processed)
        output = post_processor.process_story(content, processed)

        return JSONResponse(content=output.dict())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate/social-media")
async def generate_social_media(
    product_service: str = Form(...),
    platform: Literal["twitter", "linkedin", "instagram", "facebook"] = Form(...),
    goal: str = Form(...),
    tone: Literal["professional", "casual", "witty", "inspirational", "promotional"] = Form(...),
    include_cta: bool = Form(False),
    include_hashtags: bool = Form(True)
):
    try:
        raw_input = SocialMediaInput(
            product_service=product_service,
            platform=platform,
            goal=goal,
            tone=tone,
            include_cta=include_cta,
            include_hashtags=include_hashtags
        )

        processed = input_processor.process_social_media(raw_input)
        content = await ai_service.generate_content(processed)
        output = post_processor.process_social_media(content, processed)

        return JSONResponse(content=output.dict())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export/markdown")
async def export_markdown(content: str = Form(...), title: str = Form(...)):
    try:
        file_path = export_service.to_markdown(content, title)
        return FileResponse(
            file_path,
            media_type="text/markdown",
            filename=f"{title.replace(' ', '_')}.md"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export/text")
async def export_text(content: str = Form(...), title: str = Form(...)):
    try:
        file_path = export_service.to_plain_text(content, title)
        return FileResponse(
            file_path,
            media_type="text/plain",
            filename=f"{title.replace(' ', '_')}.txt"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export/pdf")
async def export_pdf(content: str = Form(...), title: str = Form(...)):
    try:
        file_path = export_service.to_pdf(content, title)
        return FileResponse(
            file_path,
            media_type="application/pdf",
            filename=f"{title.replace(' ', '_')}.pdf"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
