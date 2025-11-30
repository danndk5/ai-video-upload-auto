"""
Instagram Reels Uploader
Upload video Reels ke Instagram menggunakan instagrapi (unofficial)

⚠ WARNING: Unofficial API - Use at your own risk!
"""

import os
import sys
from typing import Dict, Optional
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, PleaseWaitFewMinutes, ChallengeRequired
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.utils.logger import setup_logger

logger = setup_logger("instagram_uploader", "logs/instagram_uploader.log")


class InstagramUploader:
    """
    Instagram Reels Uploader menggunakan instagrapi
    
    Features:
    - Upload Reels dengan caption & hashtags
    - Auto-detect best upload time
    - Session management untuk menghindari re-login
    
    ⚠ RISKS:
    - Unofficial API, melanggar Instagram TOS
    - Akun bisa kena action block atau banned
    - API bisa berubah kapan saja
    
    TIPS:
    - Gunakan akun testing, bukan akun utama
    - Jangan upload terlalu sering (max 5-10 video/hari)
    - Tambahkan delay antar upload
    """

    def __init__(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None
    ):
        """
        Initialize Instagram Uploader
        
        Args:
            username: Instagram username (atau dari env)
            password: Instagram password (atau dari env)
        """
        from dotenv import load_dotenv
        load_dotenv()
        
        self.username = username or os.getenv("INSTAGRAM_USERNAME")
        self.password = password or os.getenv("INSTAGRAM_PASSWORD")
        
        if not self.username or not self.password:
            raise ValueError(
                "Instagram credentials tidak ditemukan!\n"
                "Set INSTAGRAM_USERNAME dan INSTAGRAM_PASSWORD di .env"
            )
        
        self.client = Client()
        self.session_file = f"config/credentials/instagram_session_{self.username}.json"
        self.is_logged_in = False
        
        logger.info(f"Instagram Uploader initialized for @{self.username}")
    
    def login(self) -> bool:
        """
        Login ke Instagram dengan session management
        
        Returns:
            True jika berhasil login
        """
        try:
            # Try to load existing session
            if os.path.exists(self.session_file):
                logger.info("Loading existing session...")
                try:
                    self.client.load_settings(self.session_file)
                    self.client.login(self.username, self.password)
                    
                    # Verify session
                    self.client.get_timeline_feed()
                    
                    logger.info("Session loaded successfully!")
                    self.is_logged_in = True
                    return True
                
                except Exception as e:
                    logger.warning(f"Session invalid: {e}")
                    # Session expired, will login fresh
            
            # Fresh login
            logger.info("Performing fresh login...")
            self.client.login(self.username, self.password)
            
            # Save session
            os.makedirs(os.path.dirname(self.session_file), exist_ok=True)
            self.client.dump_settings(self.session_file)
            
            logger.info("Login successful! Session saved.")
            self.is_logged_in = True
            return True
        
        except ChallengeRequired as e:
            logger.error("Challenge required! Instagram needs verification.")
            logger.error("Buka Instagram di browser dan selesaikan challenge.")
            return False
        
        except PleaseWaitFewMinutes as e:
            logger.error("Rate limited! Please wait a few minutes.")
            return False
        
        except LoginRequired as e:
            logger.error(f"Login failed: {e}")
            return False
        
        except Exception as e:
            logger.error(f"Unexpected login error: {e}", exc_info=True)
            return False
    
    def upload_reel(
        self,
        video_path: str,
        caption: str = "",
        thumbnail_path: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Upload Reels ke Instagram
        
        Args:
            video_path: Path ke video file
            caption: Caption dengan hashtags
            thumbnail_path: Path ke thumbnail (opsional)
        
        Returns:
            Dictionary berisi info upload atau None jika gagal
        """
        
        if not self.is_logged_in:
            logger.error("Not logged in! Call login() first.")
            return None
        
        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return None
        
        try:
            logger.info(f"Uploading Reel: {video_path}")
            logger.info(f"Caption: {caption[:100]}...")
            
            # Upload clip (Instagram Reels)
            media = self.client.clip_upload(
                path=video_path,
                caption=caption,
                thumbnail=thumbnail_path
            )
            
            logger.info("Upload successful!")
            
            result = {
                "media_id": str(media.pk),
                "media_code": media.code,
                "url": f"https://www.instagram.com/reel/{media.code}/",
                "caption": media.caption_text,
                "like_count": media.like_count,
                "view_count": media.view_count if hasattr(media, 'view_count') else 0
            }
            
            logger.info(f"Reel URL: {result['url']}")
            
            return result
        
        except PleaseWaitFewMinutes as e:
            logger.error("Rate limited! Terlalu banyak upload. Tunggu beberapa menit.")
            return None
        
        except Exception as e:
            logger.error(f"Upload failed: {e}", exc_info=True)
            return None
    
    def upload_with_ai_content(
        self,
        video_path: str,
        ai_content: Dict,
        thumbnail_path: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Upload Reel dengan konten dari AI Generator
        
        Args:
            video_path: Path ke video
            ai_content: Dictionary dari AI Generator
            thumbnail_path: Path ke thumbnail (opsional)
        
        Returns:
            Upload result
        """
        
        # Build caption
        caption_parts = []
        
        # Main caption
        if ai_content.get('caption_long'):
            caption_parts.append(ai_content['caption_long'])
        elif ai_content.get('caption'):
            caption_parts.append(ai_content['caption'])
        
        # Hashtags (Instagram max 30)
        if ai_content.get('hashtags'):
            hashtags = ai_content['hashtags'][:30]
            hashtags_text = '\n.\n' + ' '.join([f'#{tag}' for tag in hashtags])
            caption_parts.append(hashtags_text)
        
        caption = '\n\n'.join(caption_parts)
        
        # Instagram caption max 2200 characters
        if len(caption) > 2200:
            caption = caption[:2197] + "..."
        
        logger.info("Uploading with AI-generated content...")
        
        return self.upload_reel(
            video_path=video_path,
            caption=caption,
            thumbnail_path=thumbnail_path
        )
    
    def logout(self):
        """Logout dan hapus session"""
        try:
            self.client.logout()
            if os.path.exists(self.session_file):
                os.remove(self.session_file)
            logger.info("Logged out successfully")
        except Exception as e:
            logger.error(f"Logout error: {e}")


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    """
    Test Instagram Uploader
    
    ⚠ WARNING: Gunakan akun testing!
    """
    
    print("📱 Testing Instagram Reels Uploader...\n")
    print("⚠  WARNING: Unofficial API - Use test account only!\n")
    
    try:
        # Initialize
        uploader = InstagramUploader()
        
        # Login
        print("🔐 Logging in to Instagram...\n")
        if not uploader.login():
            print("❌ Login failed!")
            print("\n💡 Possible issues:")
            print("   1. Wrong username/password")
            print("   2. Instagram challenge required (open Instagram app)")
            print("   3. Account locked/restricted")
            exit(1)
        
        print("✅ Login successful!\n")
        
        # Check for processed video
        processed_dir = "uploads/processed"
        
        if not os.path.exists(processed_dir):
            print("❌ Folder uploads/processed/ tidak ada")
            exit(1)
        
        # Get Instagram optimized video
        video_files = [f for f in os.listdir(processed_dir) 
                       if f.endswith('.mp4') and 'instagram' in f.lower()]
        
        if not video_files:
            print("❌ Tidak ada video Instagram di uploads/processed/")
            print("💡 Process video dengan platform='instagram' dulu")
            exit(1)
        
        test_video = os.path.join(processed_dir, video_files[0])
        print(f"📹 Test Video: {video_files[0]}\n")
        
        # Upload
        print("📤 Uploading to Instagram Reels...\n")
        
        result = uploader.upload_reel(
            video_path=test_video,
            caption="Test upload from AI Video Auto Upload! 🤖\n\n#test #ai #automation #reels"
        )
        
        if result:
            print("\n✅ Upload berhasil!\n")
            print(f"🔗 Reel URL: {result['url']}")
            print(f"📊 Media ID: {result['media_id']}")
            
            print("\n⚠  IMPORTANT:")
            print("   - Jangan upload terlalu sering (max 5-10/hari)")
            print("   - Tunggu 5-10 menit antar upload")
            print("   - Gunakan akun testing, bukan akun utama\n")
        else:
            print("\n❌ Upload gagal! Check logs/instagram_uploader.log\n")
        
        # Logout
        uploader.logout()
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()