"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered nail measurement system with active learning",
    debug=settings.DEBUG,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started")
    print(f"📊 Database: {settings.DATABASE_URL.split('@')[-1]}")  # Hide credentials
    print(f"🤖 Roboflow Project: {settings.ROBOFLOW_PROJECT}")


@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG,
    }


@app.get("/api/info")
def api_info():
    """API information"""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "roboflow_project": settings.ROBOFLOW_PROJECT,
        "coin_diameter_mm": settings.COIN_DIAMETER_MM,
        "endpoints": {
            "health": "/",
            "info": "/api/info",
            "docs": "/docs",
            "redoc": "/redoc",
        }
    }


# Import and include routers (will be created later)
# from app.api import auth, upload, analysis, admin
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
# app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
# app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])
# app.include_router(admin.router, prefix="/api/admin", tags=["admin"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
