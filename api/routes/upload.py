"""
API Routes untuk Upload Video
Endpoint untuk terima video dari web app dan generate AI content
"""

import os
import sys
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import List, Optional
import uuid
from datetime import datetime
import shutil

# Import AI Generator
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.ai.groq_generator import GroqContentGenerator
from src.utils.logger import setup_logger

# Setup router
router = APIRouter(prefix="/api/v1", tags=["upload"])

# Setup logger
logger = setup_logger("upload", "logs/upload.log")

# Initialize AI Generator
try:
    ai_generator = GroqContentGenerator()
    logger.info("AI Generator initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize AI Generator: {e}")
    ai_generator = None


@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form("general"),
    platforms: str = Form("all"),  # Comma-separated: "youtube,tiktok,instagram" atau "all"
    language: Optional[str] = Form("id"),
    tone: Optional[str] = Form("casual")
):
    """
    Upload video dan generate AI content
    
    Args:
        file: Video file (mp4, mov, avi, mkv)
        title: Judul video
        description: Deskripsi singkat (opsional)
        category: Kategori (tutorial, gaming, vlog, comedy, etc)
        platforms: Platform target (youtube,tiktok,instagram,facebook atau "all")
        language: Bahasa ('id' atau 'en')
        tone: Tone konten (casual, professional, funny, inspiring)
    
    Returns:
        JSON dengan:
        - video_id: ID unik video
        - filename: Nama file yang disimpan
        - ai_content: Caption, hashtags, dll hasil AI
        - platforms: List platform yang akan diupload
        - status: success/error
    """
    
    try:
        # 1. VALIDASI FILE
        logger.info(f"Receiving upload: {file.filename}")
        
        # Check file extension
        allowed_extensions = [".mp4", ".mov", ".avi", ".mkv"]
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Format tidak didukung. Gunakan: {', '.join(allowed_extensions)}"
            )
        
        # Check file size (max 500MB default)
        MAX_SIZE = 500 * 1024 * 1024  # 500MB in bytes
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if file_size > MAX_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File terlalu besar. Max: {MAX_SIZE / (1024*1024)}MB"
            )
        
        logger.info(f"File validation passed: {file.filename} ({file_size / (1024*1024):.2f}MB)")
        
        
        # 2. SIMPAN FILE
        # Generate unique ID
        video_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create filename
        safe_filename = f"{timestamp}_{video_id}{file_ext}"
        
        # Ensure upload directory exists
        upload_dir = "uploads/input"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_dir, safe_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File saved: {file_path}")
        
        
        # 3. GENERATE AI CONTENT
        if not ai_generator:
            raise HTTPException(
                status_code=500,
                detail="AI Generator tidak tersedia. Cek GROQ_API_KEY di .env"
            )
        
        logger.info("Generating AI content...")
        
        # Prepare video info for AI
        video_info = {
            "title": title,
            "description": description or title,
            "category": category,
            "duration": "auto-detect"  # TODO: extract real duration
        }
        
        # Generate content
        ai_content = ai_generator.generate_content(
            video_info=video_info,
            language=language,
            tone=tone
        )
        
        logger.info("AI content generated successfully")
        
        
        # 4. PARSE PLATFORMS
        if platforms.lower() == "all":
            target_platforms = ["youtube", "tiktok", "instagram", "facebook"]
        else:
            target_platforms = [p.strip().lower() for p in platforms.split(",")]
        
        # Generate platform-specific content
        platform_content = {}
        for platform in target_platforms:
            platform_content[platform] = ai_generator.generate_platform_specific(
                ai_content, 
                platform
            )
        
        logger.info(f"Platform-specific content generated for: {', '.join(target_platforms)}")
        
        
        # 5. RESPONSE
        response = {
            "status": "success",
            "message": "Video uploaded dan AI content berhasil digenerate",
            "data": {
                "video_id": video_id,
                "filename": safe_filename,
                "file_path": file_path,
                "file_size_mb": round(file_size / (1024*1024), 2),
                "title": title,
                "category": category,
                "platforms": target_platforms,
                "ai_content": {
                    "base": ai_content,  # Universal content
                    "platform_specific": platform_content  # Per-platform optimized
                },
                "created_at": datetime.now().isoformat()
            }
        }
        
        logger.info(f"Upload successful: {video_id}")
        
        return JSONResponse(content=response, status_code=200)
    
    except HTTPException as e:
        # HTTP errors (validasi, dll)
        logger.error(f"HTTP Error: {e.detail}")
        raise e
    
    except Exception as e:
        # Unexpected errors
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/upload/status/{video_id}")
async def get_upload_status(video_id: str):
    """
    Get status upload video (future feature untuk tracking upload progress)
    
    Args:
        video_id: Video ID dari response upload
    
    Returns:
        Status upload ke berbagai platform
    """
    
    # TODO: Implement database untuk tracking status
    # Sementara return dummy response
    
    return {
        "status": "success",
        "data": {
            "video_id": video_id,
            "upload_status": {
                "youtube": "pending",
                "tiktok": "pending",
                "instagram": "pending",
                "facebook": "pending"
            },
            "message": "Feature coming soon - akan integrate dengan database"
        }
    }


@router.delete("/upload/{video_id}")
async def delete_video(video_id: str):
    """
    Delete video file
    
    Args:
        video_id: Video ID
    
    Returns:
        Success/error message
    """
    
    try:
        # Find file with video_id in filename
        upload_dir = "uploads/input"
        
        for filename in os.listdir(upload_dir):
            if video_id in filename:
                file_path = os.path.join(upload_dir, filename)
                os.remove(file_path)
                logger.info(f"Video deleted: {video_id}")
                
                return {
                    "status": "success",
                    "message": f"Video {video_id} berhasil dihapus"
                }
        
        raise HTTPException(
            status_code=404,
            detail=f"Video {video_id} tidak ditemukan"
        )
    
    except HTTPException as e:
        raise e
    
    except Exception as e:
        logger.error(f"Error deleting video: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error menghapus video: {str(e)}"
        )


@router.get("/upload/list")
async def list_uploaded_videos():
    """
    List semua video yang sudah diupload
    
    Returns:
        List video files dengan info basic
    """
    
    try:
        upload_dir = "uploads/input"
        
        if not os.path.exists(upload_dir):
            return {
                "status": "success",
                "data": {
                    "videos": [],
                    "total": 0
                }
            }
        
        videos = []
        for filename in os.listdir(upload_dir):
            if filename.endswith(('.mp4', '.mov', '.avi', '.mkv')):
                file_path = os.path.join(upload_dir, filename)
                file_size = os.path.getsize(file_path)
                
                # Extract video_id from filename
                video_id = filename.split('')[1] if '' in filename else "unknown"
                
                videos.append({
                    "filename": filename,
                    "video_id": video_id,
                    "file_size_mb": round(file_size / (1024*1024), 2),
                    "created_at": datetime.fromtimestamp(
                        os.path.getctime(file_path)
                    ).isoformat()
                })
        
        return {
            "status": "success",
            "data": {
                "videos": videos,
                "total": len(videos)
            }
        }
    
    except Exception as e:
        logger.error(f"Error listing videos: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error mengambil list video: {str(e)}"
        )