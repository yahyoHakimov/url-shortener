from pydantic import BaseModel, HttpUrl, Field, field_validator
from datetime import datetime
from typing import Optional
import validators

class URLCreate(BaseModel):
    url: str = Field(..., description="Long URL to shorten")
    custom_code: Optional[str] = Field(None, min_length=3, max_length=10, description="Custom short code")
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, v):
        if not validators.url(v):
            raise ValueError('Invalid URL format')
        return v
    
    @field_validator('custom_code')
    @classmethod
    def validate_custom_code(cls, v):
        if v and not v.isalnum():
            raise ValueError('Custom code must be alphanumeric')
        return v

class URLResponse(BaseModel):
    id: int
    original_url: str
    short_code: str
    short_url: str
    clicks: int
    created_at: datetime
    expires_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class URLStats(BaseModel):
    id: int
    original_url: str
    short_code: str
    short_url: str
    clicks: int
    created_at: datetime
    recent_clicks: list[dict]