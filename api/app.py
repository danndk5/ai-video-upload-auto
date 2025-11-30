"""FastAPI main application - Updated dengan upload routes"""

import sys
import os

# Tambahkan root project ke Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.upload import router as upload_router
from api.routes.integrated_upload import router as auto_upload_router

# Initialize FastAPI app
app = FastAPI(
    title="AI Video Auto Upload API",
    description="Upload video otomatis ke multiple platform dengan AI-generated captions & hashtags",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload_router)
app.include_router(auto_upload_router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "AI Video Auto Upload API",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload_video": "POST /api/v1/upload",
            "auto_upload": "POST /api/v1/auto/upload-and-publish",
            "auto_status": "GET /api/v1/auto/status",
            "upload_status": "GET /api/v1/upload/status/{video_id}",
            "list_videos": "GET /api/v1/upload/list",
            "delete_video": "DELETE /api/v1/upload/{video_id}",
            "health": "GET /health"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Video Auto Upload"
    }


if __name__ == "__main__":
    import uvicorn
    from config.settings import API_HOST, API_PORT
    
    print(f"\n🚀 Starting AI Video Auto Upload API...")
    print(f"📍 Server: http://{API_HOST}:{API_PORT}")
    print(f"📖 Docs: http://{API_HOST}:{API_PORT}/docs")
    print(f"🔥 Press CTRL+C to stop\n")
    
    uvicorn.run(app, host=API_HOST, port=API_PORT)