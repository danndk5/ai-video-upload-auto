"""
Video Processor - Optimize video untuk berbagai platform
Resize, compress, format conversion, thumbnail generation
"""

import os
import sys
from typing import Dict, Tuple, Optional
from moviepy.editor import VideoFileClip, ImageClip
from PIL import Image
import cv2

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.utils.logger import setup_logger

logger = setup_logger("video_processor", "logs/video_processor.log")


class VideoProcessor:
    """
    Video Processor untuk optimize video sesuai requirement platform
    
    Platform Requirements:
    - TikTok: 9:16, max 60s, max 287MB, H.264
    - Instagram Reels: 9:16, 15-90s, max 4GB, H.264
    - YouTube Shorts: 9:16, max 60s, max 128GB, H.264/H.265
    - Facebook: flexible, max 10GB
    """
    
    # Platform specifications
    PLATFORM_SPECS = {
        "tiktok": {
            "aspect_ratio": (9, 16),  # Portrait
            "resolution": (1080, 1920),
            "max_duration": 60,  # seconds
            "max_size_mb": 287,
            "fps": 30,
            "codec": "libx264",
            "audio_codec": "aac"
        },
        "instagram": {
            "aspect_ratio": (9, 16),
            "resolution": (1080, 1920),
            "max_duration": 90,
            "max_size_mb": 4096,  # 4GB
            "fps": 30,
            "codec": "libx264",
            "audio_codec": "aac"
        },
        "youtube": {
            "aspect_ratio": (9, 16),
            "resolution": (1080, 1920),
            "max_duration": 60,
            "max_size_mb": 128000,  # 128GB (praktis unlimited)
            "fps": 30,
            "codec": "libx264",
            "audio_codec": "aac"
        },
        "facebook": {
            "aspect_ratio": (9, 16),
            "resolution": (1080, 1920),
            "max_duration": 240,  # 4 minutes
            "max_size_mb": 10240,  # 10GB
            "fps": 30,
            "codec": "libx264",
            "audio_codec": "aac"
        }
    }

    def __init__(self):
        """Initialize Video Processor"""
        self.output_dir = "uploads/processed"
        self.thumbnail_dir = "uploads/thumbnails"
        
        # Create directories if not exist
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.thumbnail_dir, exist_ok=True)
        
        logger.info("Video Processor initialized")
    
    def get_video_info(self, video_path: str) -> Dict:
        """
        Extract informasi dari video
        
        Args:
            video_path: Path ke video file
        
        Returns:
            Dictionary berisi info video
        """
        try:
            clip = VideoFileClip(video_path)
            
            info = {
                "duration": clip.duration,
                "fps": clip.fps,
                "size": clip.size,  # (width, height)
                "width": clip.w,
                "height": clip.h,
                "aspect_ratio": clip.w / clip.h,
                "file_size_mb": os.path.getsize(video_path) / (1024 * 1024),
                "has_audio": clip.audio is not None
            }
            
            clip.close()
            
            logger.info(f"Video info extracted: {video_path}")
            return info
            
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            raise
    
    def optimize_for_platform(
        self, 
        input_path: str, 
        platform: str,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Optimize video untuk platform tertentu
        
        Args:
            input_path: Path video input
            platform: Platform target (tiktok, instagram, youtube, facebook)
            output_filename: Nama file output (opsional)
        
        Returns:
            Path ke video yang sudah dioptimasi
        """
        
        if platform not in self.PLATFORM_SPECS:
            raise ValueError(f"Platform tidak dikenal: {platform}")
        
        logger.info(f"Optimizing video for {platform}...")
        
        specs = self.PLATFORM_SPECS[platform]
        
        try:
            # Load video
            clip = VideoFileClip(input_path)
            
            # Get current info
            current_info = self.get_video_info(input_path)
            logger.info(f"Original: {current_info['width']}x{current_info['height']}, "
                       f"{current_info['duration']:.1f}s, {current_info['file_size_mb']:.1f}MB")
            
            # 1. TRIM DURATION (jika terlalu panjang)
            if clip.duration > specs["max_duration"]:
                logger.info(f"Trimming video from {clip.duration:.1f}s to {specs['max_duration']}s")
                clip = clip.subclip(0, specs["max_duration"])
            
            # 2. RESIZE (jika perlu)
            target_width, target_height = specs["resolution"]
            
            if clip.w != target_width or clip.h != target_height:
                logger.info(f"Resizing video to {target_width}x{target_height}")
                
                # Calculate resize maintaining aspect ratio
                current_aspect = clip.w / clip.h
                target_aspect = target_width / target_height
                
                if current_aspect > target_aspect:
                    # Video lebih lebar, crop kiri-kanan
                    new_width = int(clip.h * target_aspect)
                    x_center = clip.w / 2
                    x1 = int(x_center - new_width / 2)
                    clip = clip.crop(x1=x1, width=new_width)
                else:
                    # Video lebih tinggi, crop atas-bawah
                    new_height = int(clip.w / target_aspect)
                    y_center = clip.h / 2
                    y1 = int(y_center - new_height / 2)
                    clip = clip.crop(y1=y1, height=new_height)
                
                # Resize to target resolution
                clip = clip.resize((target_width, target_height))
            
            # 3. ADJUST FPS
            if clip.fps != specs["fps"]:
                logger.info(f"Adjusting FPS from {clip.fps} to {specs['fps']}")
                clip = clip.set_fps(specs["fps"])
            
            # 4. GENERATE OUTPUT FILENAME
            if not output_filename:
                base_name = os.path.basename(input_path)
                name_without_ext = os.path.splitext(base_name)[0]
                output_filename = f"{name_without_ext}_{platform}_optimized.mp4"
            
            output_path = os.path.join(self.output_dir, output_filename)
            
            # 5. WRITE VIDEO dengan compression
            logger.info(f"Writing optimized video to {output_path}...")
            
            # Calculate bitrate untuk target file size
            target_size_mb = specs["max_size_mb"] * 0.8  # 80% dari max untuk safety
            target_bitrate = self._calculate_bitrate(
                clip.duration, 
                target_size_mb
            )
            
            clip.write_videofile(
                output_path,
                codec=specs["codec"],
                audio_codec=specs["audio_codec"],
                bitrate=target_bitrate,
                fps=specs["fps"],
                preset='medium',  # Balance antara speed & quality
                threads=4,
                logger=None  # Suppress moviepy logging
            )
            
            clip.close()
            
            # Verify output
            output_info = self.get_video_info(output_path)
            logger.info(f"Optimized: {output_info['width']}x{output_info['height']}, "
                       f"{output_info['duration']:.1f}s, {output_info['file_size_mb']:.1f}MB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error optimizing video: {e}")
            raise
    
    def _calculate_bitrate(self, duration: float, target_size_mb: float) -> str:
        """
        Calculate bitrate untuk mencapai target file size
        
        Args:
            duration: Durasi video (detik)
            target_size_mb: Target ukuran file (MB)
        
        Returns:
            Bitrate string (e.g., "2000k")
        """
        # Convert MB to bits
        target_bits = target_size_mb * 8 * 1024 * 1024
        
        # Calculate bitrate (bits per second)
        bitrate_bps = int(target_bits / duration)
        
        # Convert to kbps
        bitrate_kbps = bitrate_bps // 1000
        
        # Reserve 20% for audio
        video_bitrate_kbps = int(bitrate_kbps * 0.8)
        
        return f"{video_bitrate_kbps}k"
    
    def generate_thumbnail(
        self, 
        video_path: str, 
        timestamp: float = 1.0,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate thumbnail dari video
        
        Args:
            video_path: Path ke video
            timestamp: Waktu dalam detik untuk ambil frame (default: 1s)
            output_filename: Nama file thumbnail (opsional)
        
        Returns:
            Path ke thumbnail image
        """
        
        try:
            clip = VideoFileClip(video_path)
            
            # Ambil frame pada timestamp
            if timestamp > clip.duration:
                timestamp = clip.duration / 2  # Ambil dari tengah
            
            frame = clip.get_frame(timestamp)
            
            # Generate filename
            if not output_filename:
                base_name = os.path.basename(video_path)
                name_without_ext = os.path.splitext(base_name)[0]
                output_filename = f"{name_without_ext}_thumbnail.jpg"
            
            output_path = os.path.join(self.thumbnail_dir, output_filename)
            
            # Save thumbnail
            img = Image.fromarray(frame)
            img.save(output_path, quality=85)
            
            clip.close()
            
            logger.info(f"Thumbnail generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating thumbnail: {e}")
            raise
    
    def optimize_for_all_platforms(
        self, 
        input_path: str,
        platforms: list = None
    ) -> Dict[str, str]:
        """
        Optimize video untuk semua platform sekaligus
        
        Args:
            input_path: Path video input
            platforms: List platform (default: semua)
        
        Returns:
            Dictionary: {platform: output_path}
        """
        
        if platforms is None:
            platforms = ["tiktok", "instagram", "youtube", "facebook"]
        
        results = {}
        
        for platform in platforms:
            try:
                logger.info(f"Processing for {platform}...")
                output_path = self.optimize_for_platform(input_path, platform)
                results[platform] = output_path
            except Exception as e:
                logger.error(f"Failed to optimize for {platform}: {e}")
                results[platform] = None
        
        return results


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    """
    Test Video Processor
    """
    
    print("🎬 Testing Video Processor...\n")
    
    # Check if test video exists
    test_video = "uploads/input"
    
    if not os.path.exists(test_video) or not os.listdir(test_video):
        print("❌ Tidak ada video di folder uploads/input/")
        print("💡 Upload video dulu via API endpoint /api/v1/upload\n")
        exit(1)
    
    # Get first video in folder
    video_files = [f for f in os.listdir(test_video) 
                   if f.endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    
    if not video_files:
        print("❌ Tidak ada video yang valid di folder uploads/input/")
        exit(1)
    
    test_video_path = os.path.join(test_video, video_files[0])
    
    print(f"📹 Test Video: {video_files[0]}\n")
    
    try:
        # Initialize processor
        processor = VideoProcessor()
        
        # Get video info
        print("📊 Video Info:")
        info = processor.get_video_info(test_video_path)
        print(f"   Duration: {info['duration']:.1f}s")
        print(f"   Resolution: {info['width']}x{info['height']}")
        print(f"   FPS: {info['fps']}")
        print(f"   File Size: {info['file_size_mb']:.1f}MB")
        print(f"   Has Audio: {info['has_audio']}\n")
        
        # Generate thumbnail
        print("🖼  Generating thumbnail...")
        thumbnail_path = processor.generate_thumbnail(test_video_path)
        print(f"   ✅ Thumbnail saved: {thumbnail_path}\n")
        
        # Optimize for one platform (TikTok as example)
        print("⚙  Optimizing for TikTok...")
        optimized_path = processor.optimize_for_platform(
            test_video_path, 
            "tiktok"
        )
        print(f"   ✅ Optimized video: {optimized_path}\n")
        
        # Get optimized video info
        optimized_info = processor.get_video_info(optimized_path)
        print("📊 Optimized Video Info:")
        print(f"   Duration: {optimized_info['duration']:.1f}s")
        print(f"   Resolution: {optimized_info['width']}x{optimized_info['height']}")
        print(f"   File Size: {optimized_info['file_size_mb']:.1f}MB\n")
        
        print("✅ Video Processor test berhasil!")
        print(f"\n📁 Hasil tersimpan di:")
        print(f"   - Processed: uploads/processed/")
        print(f"   - Thumbnails: uploads/thumbnails/")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Pastikan:")
        print("   1. Ada video di uploads/input/")
        print("   2. Library moviepy dan opencv-python terinstall")
        print("   3. ffmpeg terinstall di system")