from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
import os

from app.database import engine, get_db
from app import models, schemas
from app.utils import encode_base62, generate_short_code

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener",
    description="Simple URL shortening service",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

@app.post("/shorten", response_model=schemas.URLResponse)
def create_short_url(
    url_data: schemas.URLCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Shorten a URL
    
    - Auto-generated short code (base62 from ID)
    - Or custom short code
    """
    # Check if custom code already exists
    if url_data.custom_code:
        existing = db.query(models.URL).filter(
            models.URL.short_code == url_data.custom_code
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Custom code already in use"
            )
        
        short_code = url_data.custom_code
    else:
        # Auto-generate: Create temp entry to get ID
        temp_url = models.URL(
            original_url=url_data.url,
            short_code="temp"
        )
        db.add(temp_url)
        db.flush()  # Get ID without committing
        
        # Generate short code from ID
        short_code = encode_base62(temp_url.id)
        temp_url.short_code = short_code
    
    # Create URL entry
    if not url_data.custom_code:
        # Already created above
        db_url = temp_url
    else:
        db_url = models.URL(
            original_url=url_data.url,
            short_code=short_code
        )
        db.add(db_url)
    
    db.commit()
    db.refresh(db_url)
    
    # Build response manually
    return schemas.URLResponse(
        id=db_url.id,
        original_url=db_url.original_url,
        short_code=db_url.short_code,
        short_url=f"{BASE_URL}/{db_url.short_code}",  # Add short_url here
        clicks=db_url.clicks,
        created_at=db_url.created_at,
        expires_at=db_url.expires_at
    )

@app.get("/urls", response_model=list[schemas.URLResponse])
def get_all_urls(db: Session = Depends(get_db)):
    """Get all shortened URLs"""
    urls = db.query(models.URL).order_by(desc(models.URL.created_at)).all()
    
    return [
        schemas.URLResponse(
            id=url.id,
            original_url=url.original_url,
            short_code=url.short_code,
            short_url=f"{BASE_URL}/{url.short_code}",
            clicks=url.clicks,
            created_at=url.created_at,
            expires_at=url.expires_at
        )
        for url in urls
    ]


@app.get("/stats/{short_code}", response_model=schemas.URLStats)
def get_url_stats(short_code: str, db: Session = Depends(get_db)):
    """Get statistics for a short URL"""
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    recent_clicks = db.query(models.ClickLog).filter(
        models.ClickLog.url_id == url.id
    ).order_by(desc(models.ClickLog.clicked_at)).limit(10).all()
    
    return {
        **schemas.URLResponse.model_validate(url).model_dump(),
        "short_url": f"{BASE_URL}/{url.short_code}",
        "recent_clicks": [
            {
                "clicked_at": click.clicked_at.isoformat(),
                "ip_address": click.ip_address,
                "user_agent": click.user_agent,
                "referer": click.referer
            }
            for click in recent_clicks
        ]
    }

@app.delete("/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(short_code: str, db: Session = Depends(get_db)):
    """Delete a short URL"""
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    db.delete(url)
    db.commit()
    
    return None

@app.get("/{short_code}")
def redirect_to_url(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Redirect short URL to original URL
    
    This is the main feature!
    Catch-all route that handles all traffic
    """
    # Find URL
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    url.clicks += 1
    db.commit()
    
    # Log click details
    click_log = models.ClickLog(
        url_id=url.id,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        referer=request.headers.get("referer")
    )
    db.add(click_log)
    db.commit()
    
    # Redirect (302 = temporary, 301 = permanent)
    return RedirectResponse(url.original_url, status_code=302)

@app.get("/", include_in_schema=False)
def root():
    return FileResponse("frontend/index.html")