"""
Integrated Upload Routes - Full Automation
Upload video → AI Generate → Process → Upload to Platforms
"""

import os
import sys

# ===== TAMBAHKAN INI DI SINI - PALING ATAS =====
from src.utils.file_cleanup import cleanup_after_upload
try:
    # Attempt to load .env if python-dotenv is available
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    # python-dotenv not installed or failed to load .env; continue without failing
    pass
# ===============================================

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Optional
import uuid
from datetime import datetime
import shutil

# Import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.ai.groq_generator import GroqContentGenerator
from src.video_processor.video_optimizer import VideoProcessor
from src.uploaders.youtube_uploader import YouTubeUploader
from src.utils.logger import setup_logger

# Setup router
router = APIRouter(prefix="/api/v1/auto", tags=["auto-upload"])

# Setup logger
logger = setup_logger("auto_upload", "logs/auto_upload.log")

# Initialize modules
try:
    ai_generator = GroqContentGenerator()
    video_processor = VideoProcessor()
    youtube_uploader = YouTubeUploader()
    
    # Authenticate YouTube uploader at startup
    if youtube_uploader.authenticate():
        logger.info("YouTube uploader authenticated successfully")
    else:
        logger.warning("YouTube uploader authentication failed")
        youtube_uploader = None
    
    logger.info("All modules initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize modules: {e}", exc_info=True)
    print(f"❌ ERROR INITIALIZE: {e}")
    import traceback
    traceback.print_exc()
    ai_generator = None
    video_processor = None
    youtube_uploader = None


@router.post("/upload-and-publish")
async def upload_and_publish(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form("general"),
    platforms: str = Form("youtube"),  # youtube,tiktok,instagram,facebook atau "all"
    language: Optional[str] = Form("id"),
    tone: Optional[str] = Form("casual"),
    youtube_privacy: Optional[str] = Form("public")  # public, private, unlisted
):
    """
    🚀 FULL AUTOMATION ENDPOINT
    
    Upload video → AI generate content → Optimize video → Upload ke platform
    
    Args:
        file: Video file
        title: Judul video
        description: Deskripsi (opsional)
        category: Kategori (tutorial, gaming, vlog, dll)
        platforms: Platform target (youtube, tiktok, instagram, facebook, atau "all")
        language: Bahasa AI ('id' atau 'en')
        tone: Tone konten (casual, professional, funny, inspiring)
        youtube_privacy: Privacy YouTube (public, private, unlisted)
    
    Returns:
        JSON dengan hasil upload ke semua platform
    """
    
    video_id = str(uuid.uuid4())
    
    try:
        # ==========================================
        # 1. VALIDATE & SAVE VIDEO
        # ==========================================
        logger.info(f"[{video_id}] Starting upload process: {file.filename}")
        
        # Validate file
        allowed_extensions = [".mp4", ".mov", ".avi", ".mkv"]
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Format tidak didukung. Gunakan: {', '.join(allowed_extensions)}"
            )
        
        # Save original file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_filename = f"{timestamp}_{video_id}{file_ext}"
        original_path = os.path.join("uploads/input", original_filename)
        
        os.makedirs("uploads/input", exist_ok=True)
        
        with open(original_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"[{video_id}] Video saved: {original_path}")
        
        
        # ==========================================
        # 2. GENERATE AI CONTENT
        # ==========================================
        logger.info(f"[{video_id}] Generating AI content...")
        
        if not ai_generator:
            raise HTTPException(
                status_code=500,
                detail="AI Generator tidak tersedia"
            )
        
        video_info = {
            "title": title,
            "description": description or title,
            "category": category
        }
        
        ai_content = ai_generator.generate_content(
            video_info=video_info,
            language=language,
            tone=tone
        )
        
        logger.info(f"[{video_id}] AI content generated successfully")
        
        
        # ==========================================
        # 3. PARSE PLATFORMS
        # ==========================================
        if platforms.lower() == "all":
            target_platforms = ["youtube", "tiktok", "instagram", "facebook"]
        else:
            target_platforms = [p.strip().lower() for p in platforms.split(",")]
        
        logger.info(f"[{video_id}] Target platforms: {', '.join(target_platforms)}")
        
        
        # ==========================================
        # 4. PROCESS & UPLOAD TO PLATFORMS
        # ==========================================
        upload_results = {}
        
        # YOUTUBE
        if "youtube" in target_platforms:
            try:
                logger.info(f"[{video_id}] Processing for YouTube...")
                
                if not video_processor:
                    raise Exception("Video Processor tidak tersedia")
                
                # Optimize video for YouTube
                youtube_video = video_processor.optimize_for_platform(
                    original_path,
                    "youtube",
                    f"{timestamp}_{video_id}_youtube.mp4"
                )
                
                logger.info(f"[{video_id}] Video optimized for YouTube: {youtube_video}")
                
                # Get platform-specific content
                youtube_content = ai_generator.generate_platform_specific(
                    ai_content,
                    "youtube"
                )
                
                # Upload to YouTube
                if youtube_uploader:
                    logger.info(f"[{video_id}] Uploading to YouTube...")
                    
                    youtube_result = youtube_uploader.upload_with_ai_content(
                        video_path=youtube_video,
                        ai_content=youtube_content,
                        privacy_status=youtube_privacy
                    )
                    
                    if youtube_result:
                        upload_results["youtube"] = {
                            "status": "success",
                            "video_id": youtube_result["video_id"],
                            "url": youtube_result["video_url"],
                            "shorts_url": youtube_result["shorts_url"],
                            "privacy": youtube_result["privacy_status"]
                        }
                        logger.info(f"[{video_id}] YouTube upload successful!")
                    else:
                        upload_results["youtube"] = {
                            "status": "failed",
                            "error": "Upload failed, check logs"
                        }
                else:
                    upload_results["youtube"] = {
                        "status": "skipped",
                        "error": "YouTube uploader not authenticated"
                    }
                    
            except Exception as e:
                logger.error(f"[{video_id}] YouTube upload error: {e}")
                upload_results["youtube"] = {
                    "status": "error",
                    "error": str(e)
                }
        
        
        # TIKTOK (placeholder - akan diimplementasi nanti)
        if "tiktok" in target_platforms:
            try:
                logger.info(f"[{video_id}] Processing for TikTok...")
                
                tiktok_video = video_processor.optimize_for_platform(
                    original_path,
                    "tiktok",
                    f"{timestamp}_{video_id}_tiktok.mp4"
                )
                
                tiktok_content = ai_generator.generate_platform_specific(
                    ai_content,
                    "tiktok"
                )
                
                # TODO: Implement TikTok upload
                upload_results["tiktok"] = {
                    "status": "pending",
                    "message": "TikTok uploader coming soon",
                    "video_ready": tiktok_video,
                    "content_ready": tiktok_content
                }
                
            except Exception as e:
                logger.error(f"[{video_id}] TikTok process error: {e}")
                upload_results["tiktok"] = {
                    "status": "error",
                    "error": str(e)
                }
        
        
        # INSTAGRAM (placeholder - akan diimplementasi nanti)
        if "instagram" in target_platforms:
            try:
                logger.info(f"[{video_id}] Processing for Instagram...")
                
                instagram_video = video_processor.optimize_for_platform(
                    original_path,
                    "instagram",
                    f"{timestamp}_{video_id}_instagram.mp4"
                )
                
                instagram_content = ai_generator.generate_platform_specific(
                    ai_content,
                    "instagram"
                )
                
                # TODO: Implement Instagram upload
                upload_results["instagram"] = {
                    "status": "pending",
                    "message": "Instagram uploader coming soon",
                    "video_ready": instagram_video,
                    "content_ready": instagram_content
                }
                
            except Exception as e:
                logger.error(f"[{video_id}] Instagram process error: {e}")
                upload_results["instagram"] = {
                    "status": "error",
                    "error": str(e)
                }
        
        
        # FACEBOOK (placeholder - akan diimplementasi nanti)
        if "facebook" in target_platforms:
            try:
                logger.info(f"[{video_id}] Processing for Facebook...")
                
                facebook_video = video_processor.optimize_for_platform(
                    original_path,
                    "facebook",
                    f"{timestamp}_{video_id}_facebook.mp4"
                )
                
                facebook_content = ai_generator.generate_platform_specific(
                    ai_content,
                    "facebook"
                )
                
                # TODO: Implement Facebook upload
                upload_results["facebook"] = {
                    "status": "pending",
                    "message": "Facebook uploader coming soon",
                    "video_ready": facebook_video,
                    "content_ready": facebook_content
                }
                
            except Exception as e:
                logger.error(f"[{video_id}] Facebook process error: {e}")
                upload_results["facebook"] = {
                    "status": "error",
                    "error": str(e)
                }
        
        
        # ==========================================
        # 5. RESPONSE
        # ==========================================
        success_count = sum(1 for r in upload_results.values() if r.get("status") == "success")
        
        response = {
            "status": "success" if success_count > 0 else "partial",
            "message": f"Upload completed: {success_count}/{len(target_platforms)} platform(s) successful",
            "data": {
                "video_id": video_id,
                "original_file": original_filename,
                "title": title,
                "platforms": target_platforms,
                "ai_content": ai_content,
                "upload_results": upload_results,
                "created_at": datetime.now().isoformat()
            }
        }
        
        logger.info(f"[{video_id}] Process completed: {success_count}/{len(target_platforms)} successful")

        # Cleanup files after successful upload
        try:
            cleanup_after_upload(video_id, keep_processed=False)
            logger.info(f"[{video_id}] Files cleanup up")
        except Exception as e:
            logger.warning(f"[{video_id}] Cleanup failed: {e}")
        
        return JSONResponse(content=response, status_code=200)
    
    except HTTPException as e:
        logger.error(f"[{video_id}] HTTP Error: {e.detail}")
        raise e
    
    except Exception as e:
        logger.error(f"[{video_id}] Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/status")
async def get_integration_status():
    """
    Check status semua modules
    
    Returns:
        Status AI Generator, Video Processor, dan Uploaders
    """
    
    return {
        "status": "online",
        "modules": {
            "ai_generator": "ready" if ai_generator else "error",
            "video_processor": "ready" if video_processor else "error",
            "youtube_uploader": "ready" if youtube_uploader else "not_authenticated"
        },
        "supported_platforms": {
            "youtube": "ready" if youtube_uploader else "not_ready",
            "tiktok": "coming_soon",
            "instagram": "coming_soon",
            "facebook": "coming_soon"
        }
    }