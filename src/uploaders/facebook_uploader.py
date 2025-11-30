"""
Facebook Reels Uploader
Upload video ke Facebook menggunakan Meta Graph API (Official)

✅ Official API - Aman & Legal
"""

import os
import sys
import requests
from typing import Dict, Optional
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.utils.logger import setup_logger

logger = setup_logger("facebook_uploader", "logs/facebook_uploader.log")


class FacebookUploader:
    """
    Facebook Reels Uploader menggunakan Meta Graph API
    
    Features:
    - Upload video/Reels ke Facebook Page
    - Official API (aman & legal)
    - Support scheduled posts
    
    Requirements:
    - Facebook Page (bukan personal profile)
    - Facebook App dengan permissions
    - Page Access Token
    
    Setup Guide:
    1. Buat app di https://developers.facebook.com
    2. Add "pages_manage_posts" dan "pages_read_engagement" permissions
    3. Generate Page Access Token
    4. Save token ke .env
    """
    
    # Graph API version
    API_VERSION = "v18.0"
    BASE_URL = f"https://graph.facebook.com/{API_VERSION}"
    
    def __init__(
        self,
        access_token: Optional[str] = None,
        page_id: Optional[str] = None
    ):
        """
        Initialize Facebook Uploader
        
        Args:
            access_token: Facebook Page Access Token (atau dari env)
            page_id: Facebook Page ID (atau dari env)
        """
        from dotenv import load_dotenv
        load_dotenv()
        
        self.access_token = access_token or os.getenv("FACEBOOK_ACCESS_TOKEN")
        self.page_id = page_id or os.getenv("FACEBOOK_PAGE_ID")
        
        if not self.access_token:
            raise ValueError(
                "Facebook Access Token tidak ditemukan!\n"
                "Set FACEBOOK_ACCESS_TOKEN di .env"
            )
        
        if not self.page_id:
            logger.warning("Facebook Page ID tidak diset. Akan try auto-detect.")
        
        logger.info("Facebook Uploader initialized")
    
    def get_page_info(self) -> Optional[Dict]:
        """
        Get info Facebook Page
        
        Returns:
            Dictionary berisi info page
        """
        
        if not self.page_id:
            logger.error("Page ID tidak ada")
            return None
        
        try:
            url = f"{self.BASE_URL}/{self.page_id}"
            params = {
                'fields': 'id,name,username,followers_count',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Page: {data.get('name')} (@{data.get('username')})")
            
            return data
        
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error getting page info: {e}")
            if e.response.status_code == 400:
                logger.error("Invalid Access Token atau Page ID")
            return None
        
        except Exception as e:
            logger.error(f"Error getting page info: {e}")
            return None
    
    def upload_video(
        self,
        video_path: str,
        title: str,
        description: str = "",
        published: bool = True
    ) -> Optional[Dict]:
        """
        Upload video ke Facebook Page
        
        Args:
            video_path: Path ke video file
            title: Judul video
            description: Deskripsi video
            published: True = publish langsung, False = draft
        
        Returns:
            Dictionary berisi info upload atau None jika gagal
        """
        
        if not self.page_id:
            logger.error("Page ID tidak ada. Set FACEBOOK_PAGE_ID di .env")
            return None
        
        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return None
        
        try:
            logger.info(f"Uploading video to Facebook Page: {video_path}")
            
            # Step 1: Initialize upload session
            init_url = f"{self.BASE_URL}/{self.page_id}/videos"
            
            file_size = os.path.getsize(video_path)
            
            init_params = {
                'access_token': self.access_token,
                'upload_phase': 'start',
                'file_size': file_size
            }
            
            logger.info("Step 1: Initializing upload session...")
            init_response = requests.post(init_url, data=init_params)
            init_response.raise_for_status()
            init_data = init_response.json()
            
            upload_session_id = init_data.get('upload_session_id')
            video_id = init_data.get('video_id')
            
            logger.info(f"Upload session ID: {upload_session_id}")
            
            
            # Step 2: Upload video file
            logger.info("Step 2: Uploading video file...")
            
            with open(video_path, 'rb') as video_file:
                transfer_params = {
                    'access_token': self.access_token,
                    'upload_phase': 'transfer',
                    'upload_session_id': upload_session_id
                }
                
                files = {
                    'video_file_chunk': video_file
                }
                
                transfer_response = requests.post(
                    init_url, 
                    data=transfer_params, 
                    files=files
                )
                transfer_response.raise_for_status()
            
            logger.info("Video file uploaded successfully")
            
            
            # Step 3: Finish upload & publish
            logger.info("Step 3: Publishing video...")
            
            finish_params = {
                'access_token': self.access_token,
                'upload_phase': 'finish',
                'upload_session_id': upload_session_id,
                'title': title,
                'description': description,
                'published': published
            }
            
            finish_response = requests.post(init_url, data=finish_params)
            finish_response.raise_for_status()
            finish_data = finish_response.json()
            
            logger.info("Upload completed!")
            
            # Get video URL
            video_url = f"https://www.facebook.com/{self.page_id}/videos/{video_id}/"
            
            result = {
                'success': finish_data.get('success', False),
                'video_id': video_id,
                'url': video_url,
                'title': title,
                'published': published
            }
            
            logger.info(f"Video URL: {video_url}")
            
            return result
        
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error during upload: {e}")
            
            try:
                error_data = e.response.json()
                error_message = error_data.get('error', {}).get('message', 'Unknown error')
                logger.error(f"Facebook API Error: {error_message}")
            except:
                pass
            
            return None
        
        except Exception as e:
            logger.error(f"Unexpected error during upload: {e}", exc_info=True)
            return None
    
    def upload_with_ai_content(
        self,
        video_path: str,
        ai_content: Dict,
        published: bool = True
    ) -> Optional[Dict]:
        """
        Upload video dengan konten dari AI Generator
        
        Args:
            video_path: Path ke video
            ai_content: Dictionary dari AI Generator
            published: Publish langsung atau draft
        
        Returns:
            Upload result
        """
        
        # Extract title & description
        title = ai_content.get('caption', 'Untitled')[:100]
        
        # Build description
        description_parts = []
        
        if ai_content.get('caption_long'):
            description_parts.append(ai_content['caption_long'])
        
        # Add hashtags
        if ai_content.get('hashtags'):
            hashtags = ai_content['hashtags'][:7]  # Facebook: 3-7 hashtags optimal
            hashtags_text = '\n\n' + ' '.join([f'#{tag}' for tag in hashtags])
            description_parts.append(hashtags_text)
        
        description = '\n\n'.join(description_parts)
        
        logger.info("Uploading with AI-generated content...")
        
        return self.upload_video(
            video_path=video_path,
            title=title,
            description=description,
            published=published
        )


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    """
    Test Facebook Uploader
    """
    
    print("📘 Testing Facebook Uploader...\n")
    
    try:
        # Check credentials
        from dotenv import load_dotenv
        load_dotenv()
        
        access_token = os.getenv("FACEBOOK_ACCESS_TOKEN")
        page_id = os.getenv("FACEBOOK_PAGE_ID")
        
        if not access_token or access_token == "your_facebook_access_token":
            print("❌ Facebook Access Token belum diset!\n")
            print("📖 Setup Guide:")
            print("   1. Buat app di https://developers.facebook.com")
            print("   2. Add permissions: pages_manage_posts, pages_read_engagement")
            print("   3. Generate Page Access Token")
            print("   4. Set FACEBOOK_ACCESS_TOKEN di .env")
            print("   5. Set FACEBOOK_PAGE_ID di .env\n")
            exit(1)
        
        if not page_id or page_id == "your_facebook_page_id":
            print("❌ Facebook Page ID belum diset!\n")
            print("💡 Cara dapatkan Page ID:")
            print("   1. Buka Facebook Page kamu")
            print("   2. Klik 'About'")
            print("   3. Scroll ke bawah, lihat 'Page ID'\n")
            exit(1)
        
        # Initialize
        uploader = FacebookUploader()
        
        # Get page info
        print("📄 Getting Page Info...\n")
        page_info = uploader.get_page_info()
        
        if not page_info:
            print("❌ Failed to get page info!")
            print("💡 Check access token dan page ID\n")
            exit(1)
        
        print(f"✅ Page: {page_info['name']}")
        print(f"   Username: @{page_info.get('username', 'N/A')}")
        print(f"   Followers: {page_info.get('followers_count', 0)}\n")
        
        # Check for processed video
        processed_dir = "uploads/processed"
        
        if not os.path.exists(processed_dir):
            print("❌ Folder uploads/processed/ tidak ada")
            exit(1)
        
        # Get Facebook optimized video
        video_files = [f for f in os.listdir(processed_dir) 
                       if f.endswith('.mp4') and 'facebook' in f.lower()]
        
        if not video_files:
            print("❌ Tidak ada video Facebook di uploads/processed/")
            print("💡 Process video dengan platform='facebook' dulu")
            exit(1)
        
        test_video = os.path.join(processed_dir, video_files[0])
        print(f"📹 Test Video: {video_files[0]}\n")
        
        # Upload
        print("📤 Uploading to Facebook...\n")
        print("⏳ This may take 1-3 minutes...\n")
        
        result = uploader.upload_video(
            video_path=test_video,
            title="Test Upload - AI Video Auto Upload",
            description="Test video uploaded automatically using AI Video Auto Upload system.\n\n#test #ai #automation",
            published=True
        )
        
        if result and result.get('success'):
            print("\n✅ Upload berhasil!\n")
            print(f"🔗 Video URL: {result['url']}")
            print(f"📊 Video ID: {result['video_id']}")
            print(f"📢 Published: {result['published']}\n")
        else:
            print("\n❌ Upload gagal! Check logs/facebook_uploader.log\n")
    
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()