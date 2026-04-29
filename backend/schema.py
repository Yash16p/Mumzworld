from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal


class PDPSchema(BaseModel):
    """Structured PDP output schema with bilingual support"""
    
    title_en: str = Field(..., description="Product title in English")
    title_ar: str = Field(..., description="Product title in Arabic")
    
    bullets_en: List[str] = Field(..., min_length=4, max_length=5, description="4-5 bullet points in English")
    bullets_ar: List[str] = Field(..., min_length=4, max_length=5, description="4-5 bullet points in Arabic")
    
    age_range: str = Field(..., description="Age range (e.g., '0-6 months', '3-5 years')")
    category: str = Field(..., description="Product category")
    
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0-1")
    uncertainty_flags: List[str] = Field(default_factory=list, description="List of uncertain attributes")
    rag_sources: List[str] = Field(default_factory=list, description="RAG: Retrieved product titles for transparency")
    
    @field_validator('bullets_en', 'bullets_ar')
    @classmethod
    def validate_bullets(cls, v):
        if len(v) < 4 or len(v) > 5:
            raise ValueError('Must have 4-5 bullet points')
        return v
    
    @field_validator('confidence_score')
    @classmethod
    def validate_confidence(cls, v):
        if v < 0.6:
            # Return null if confidence too low
            return None
        return v


class PDPRequest(BaseModel):
    """Request model for PDP generation"""
    image_base64: str = Field(..., description="Base64 encoded product image")
    optional_title: Optional[str] = Field(None, description="Optional product title hint")


class PDPResponse(BaseModel):
    """Response model with bilingual PDP data"""
    success: bool
    data: Optional[PDPSchema] = None
    error: Optional[str] = None
    processing_time_ms: float