"""
VetNearMe Content Optimization API
FastAPI application for intelligent content reuse and optimization
"""
from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="VetNearMe Content API",
    version="1.0.0",
    description="Content optimization API for VetNearMe - Reduces content generation costs by 85%"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://vetnearme.ai",
        "https://make.com",
        "http://localhost:3000",
        "http://localhost:8080"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    from database.models import init_db
    try:
        init_db()
        print("✅ Database initialized on startup")
    except Exception as e:
        print(f"⚠️  Database initialization error: {str(e)}")

# Pydantic Models
class LocationRequest(BaseModel):
    """Request model for location data"""
    city: str = Field(..., description="City name")
    state: str = Field(..., description="Two-letter state code")
    lat: float = Field(..., description="Latitude")
    lng: float = Field(..., description="Longitude")

    class Config:
        json_schema_extra = {
            "example": {
                "city": "Tampa",
                "state": "FL",
                "lat": 27.9506,
                "lng": -82.4572
            }
        }

class ContentSearchRequest(BaseModel):
    """Request model for content search"""
    location: LocationRequest
    section: str = Field(..., description="Content section (emergency, seasonal, preventive)")
    category: Optional[str] = Field(None, description="Content category")
    limit: int = Field(10, ge=1, le=50, description="Maximum number of results")

    class Config:
        json_schema_extra = {
            "example": {
                "location": {
                    "city": "Tampa",
                    "state": "FL",
                    "lat": 27.9506,
                    "lng": -82.4572
                },
                "section": "emergency",
                "category": "Emergency Care",
                "limit": 10
            }
        }

class ContentStoreRequest(BaseModel):
    """Request model for storing content"""
    post_id: str = Field(..., description="WordPress post ID")
    title: str = Field(..., description="Content title")
    content: str = Field(..., description="Content body")
    category: str = Field(..., description="Content category")
    climate_zones: Optional[List[str]] = Field(default=[], description="Applicable climate zones")
    cities_used: Optional[List[str]] = Field(default=[], description="Cities using this content")

    class Config:
        json_schema_extra = {
            "example": {
                "post_id": "123",
                "title": "Emergency Pet Care in Tampa",
                "content": "When your pet faces a medical emergency...",
                "category": "emergency",
                "climate_zones": ["humid subtropical"],
                "cities_used": ["Tampa"]
            }
        }

class LocationProfileResponse(BaseModel):
    """Response model for location profile"""
    city: str
    state: str
    climate_zone: str
    climate_details: Dict[str, Any]
    geographic_features: List[str]
    seasonal_hazards: List[str]
    year_round_hazards: List[str]
    created_at: str

class ContentSearchResult(BaseModel):
    """Individual search result"""
    content_id: str
    post_id: Optional[int] = Field(None, description="WordPress post ID")
    similarity: float
    title: Optional[str]
    category: Optional[str]
    cities_used: List[str]

class ContentSearchResponse(BaseModel):
    """Response model for content search"""
    strategy: str = Field(..., description="reuse_existing, localize_content, or generate_new")
    results: List[ContentSearchResult]
    recommendation: str

class ContentStoreResponse(BaseModel):
    """Response model for content storage"""
    content_id: str
    status: str
    vector_id: str

class RefreshQueueItem(BaseModel):
    """Item in the refresh queue"""
    content_id: str
    title: str
    last_updated: str
    performance_score: float
    cities_using: List[str]
    age_days: int

class RefreshQueueResponse(BaseModel):
    """Response model for refresh queue"""
    articles: List[RefreshQueueItem]
    count: int

# API Key authentication
async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    """Verify API key for protected endpoints"""
    if not x_api_key:
        # For development, allow requests without API key
        if os.getenv("ENVIRONMENT") == "development":
            return None
        raise HTTPException(status_code=401, detail="API key required")

    expected_key = os.getenv("MAKE_API_KEY")
    if expected_key and x_api_key != expected_key:
        raise HTTPException(status_code=403, detail="Invalid API key")

    return x_api_key

# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint
    Returns the current status of the API
    """
    return {
        "status": "healthy",
        "service": "VetNearMe Content API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint with API information
    """
    return {
        "name": "VetNearMe Content Optimization API",
        "version": "1.0.0",
        "description": "Intelligent content reuse system - 85% cost reduction",
        "docs": "/docs",
        "health": "/health"
    }

@app.post("/location/profile", response_model=LocationProfileResponse, tags=["Location"])
async def create_location_profile(request: LocationRequest):
    """
    Generate comprehensive location profile

    Analyzes location to determine:
    - Climate zone classification
    - Geographic features
    - Seasonal and year-round hazards
    - Temperature and weather patterns

    This profile is used for content matching and localization.
    """
    from .location_profiler import LocationProfiler

    try:
        profiler = LocationProfiler()
        profile = profiler.create_profile(
            request.city,
            request.state,
            request.lat,
            request.lng
        )
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating location profile: {str(e)}")

@app.post("/content/search", response_model=ContentSearchResponse, tags=["Content"])
async def search_content(request: ContentSearchRequest):
    """
    Search for matching content in vector database

    Returns:
    - Strategy recommendation (reuse/localize/generate)
    - Similar content ranked by similarity
    - Confidence scores

    Thresholds:
    - >85% similarity: Reuse existing content
    - 60-85% similarity: Localize existing content
    - <60% similarity: Generate new content
    """
    from .vector_search import VectorSearcher

    try:
        searcher = VectorSearcher()
        results = searcher.search(
            location=request.location.model_dump(),
            section=request.section,
            category=request.category,
            limit=request.limit
        )

        # Determine strategy based on similarity
        strategy = "generate_new"
        recommendation = "No similar content found. Generate new content."

        if results and len(results) > 0:
            top_score = results[0]['similarity']

            if top_score > 0.85:
                strategy = "reuse_existing"
                recommendation = f"High similarity ({top_score:.1%}). Reuse existing content with minimal changes."
            elif top_score > 0.60:
                strategy = "localize_content"
                recommendation = f"Moderate similarity ({top_score:.1%}). Localize content for new location."
            else:
                strategy = "generate_new"
                recommendation = f"Low similarity ({top_score:.1%}). Generate new content."

        # Format results
        formatted_results = [
            ContentSearchResult(
                content_id=r['content_id'],
                post_id=r.get('post_id'),  # WordPress post ID for retrieval
                similarity=r['similarity'],
                title=r.get('title'),
                category=r.get('category'),
                cities_used=r.get('cities_used', [])
            )
            for r in results
        ]

        return ContentSearchResponse(
            strategy=strategy,
            results=formatted_results,
            recommendation=recommendation
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching content: {str(e)}")

@app.post("/content/store", response_model=ContentStoreResponse, tags=["Content"])
async def store_content(request: ContentStoreRequest, api_key: str = Depends(verify_api_key)):
    """
    Store new content in vector database

    Creates embeddings and stores content for future reuse.
    Tracks which cities are using this content.

    Protected endpoint - requires API key.
    """
    from .content_manager import ContentManager

    try:
        manager = ContentManager()
        content_data = request.model_dump()
        content_id = await manager.store_content(content_data)

        return ContentStoreResponse(
            content_id=content_id,
            status="stored",
            vector_id=content_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error storing content: {str(e)}")

@app.get("/content/refresh-queue", response_model=RefreshQueueResponse, tags=["Content"])
async def get_refresh_queue(limit: int = 10, api_key: str = Depends(verify_api_key)):
    """
    Get articles needing refresh for SEO

    Returns content that:
    - Is older than 60 days
    - Has lower performance scores
    - Is used by multiple cities

    Protected endpoint - requires API key.
    """
    from .content_manager import ContentManager
    from datetime import datetime, timedelta

    try:
        manager = ContentManager()
        queue = await manager.get_refresh_queue(limit)

        # Calculate age in days
        now = datetime.utcnow()
        formatted_queue = []

        for item in queue:
            last_updated = datetime.fromisoformat(item['last_updated'])
            age_days = (now - last_updated).days

            formatted_queue.append(RefreshQueueItem(
                content_id=item['content_id'],
                title=item['title'],
                last_updated=item['last_updated'],
                performance_score=item['performance_score'],
                cities_using=item['cities_using'],
                age_days=age_days
            ))

        return RefreshQueueResponse(
            articles=formatted_queue,
            count=len(formatted_queue)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting refresh queue: {str(e)}")

@app.delete("/content/{post_id}", tags=["Content"])
async def delete_content(post_id: str, api_key: str = Depends(verify_api_key)):
    """
    Delete content from vector database

    Removes content from both Pinecone and local database mapping.
    Protected endpoint - requires API key.
    """
    from .content_manager import ContentManager

    try:
        manager = ContentManager()
        success = await manager.delete_content(post_id)

        if success:
            return {"status": "deleted", "post_id": post_id}
        else:
            raise HTTPException(status_code=404, detail=f"Content not found: {post_id}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting content: {str(e)}")

@app.get("/stats", tags=["Analytics"])
async def get_stats():
    """
    Get system statistics

    Returns:
    - Total content in database
    - Reuse rate
    - Cost savings
    - Performance metrics
    """
    from database.models import SessionLocal, ContentMapping, ContentStrategy
    from sqlalchemy import func

    db = SessionLocal()
    try:
        # Get basic stats
        total_content = db.query(ContentMapping).count()
        total_strategies = db.query(ContentStrategy).count()

        # Calculate reuse rate
        reuse_count = db.query(ContentStrategy).filter(
            ContentStrategy.strategy.in_(['reuse_existing', 'localize_content'])
        ).count()

        reuse_rate = (reuse_count / total_strategies * 100) if total_strategies > 0 else 0

        # Calculate cost savings
        total_cost_saved = db.query(func.sum(ContentStrategy.cost_saved)).scalar() or 0

        # Get average similarity score
        avg_similarity = db.query(func.avg(ContentStrategy.similarity_score)).scalar() or 0

        return {
            "total_content": total_content,
            "total_decisions": total_strategies,
            "reuse_rate": round(reuse_rate, 2),
            "total_cost_saved": round(total_cost_saved, 2),
            "avg_similarity_score": round(avg_similarity, 4),
            "timestamp": datetime.utcnow().isoformat()
        }
    finally:
        db.close()

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "The requested endpoint does not exist",
            "path": str(request.url)
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "details": str(exc) if os.getenv("DEBUG") == "true" else "Contact support"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8080)),
        reload=os.getenv("API_RELOAD", "true").lower() == "true"
    )
