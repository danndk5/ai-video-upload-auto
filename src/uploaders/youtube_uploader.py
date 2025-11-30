"""
YouTube Shorts Uploader
Upload video ke YouTube menggunakan YouTube Data API v3
"""

import os
import sys
import pickle
from typing import Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.utils.logger import setup_logger

logger = setup_logger("youtube_uploader", "logs/youtube_uploader.log")


class YouTubeUploader:
    """
    YouTube Shorts Uploader menggunakan YouTube Data API v3
    
    Features:
    - OAuth2 authentication
    - Upload video dengan metadata
    - Support YouTube Shorts format
    - Auto-detect Shorts (video vertikal, <60s)
    """
    
    # OAuth2 scopes
    SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
    
    def __init__(self, credentials_path: str = "config/credentials/youtube_client_secret.json"):
        """
        Initialize YouTube Uploader
        
        Args:
            credentials_path: Path ke OAuth2 credentials JSON
        """
        self.credentials_path = credentials_path
        self.token_path = "config/credentials/youtube_token.pickle"
        self.youtube = None
        
        logger.info("YouTube Uploader initialized")
    
    def authenticate(self) -> bool:
        """
        Authenticate dengan Google OAuth2
        
        Returns:
            True jika berhasil, False jika gagal
        """
        
        creds = None
        
        # Check if token already exists
        if os.path.exists(self.token_path):
            logger.info("Loading saved credentials...")
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                logger.info("Starting OAuth2 flow...")
                
                if not os.path.exists(self.credentials_path):
                    logger.error(f"Credentials file not found: {self.credentials_path}")
                    raise FileNotFoundError(
                        f"File {self.credentials_path} tidak ditemukan!\n"
                        "Download dari Google Cloud Console dan simpan di folder config/credentials/"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, 
                    self.SCOPES
                )
                
                # Run local server untuk OAuth callback
                creds = flow.run_local_server(port=0)
                
                logger.info("OAuth2 authentication successful!")
            
            # Save credentials for next time
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)
                logger.info(f"Credentials saved to {self.token_path}")
        
        # Build YouTube service
        try:
            self.youtube = build('youtube', 'v3', credentials=creds)
            logger.info("YouTube API service created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create YouTube service: {e}")
            return False
    
    def upload_video(
        self,
        video_path: str,
        title: str,
        description: str = "",
        tags: list = None,
        category_id: str = "22",  # People & Blogs
        privacy_status: str = "public"  # public, private, unlisted
    ) -> Optional[Dict]:
        """
        Upload video ke YouTube
        
        Args:
            video_path: Path ke video file
            title: Judul video (max 100 karakter)
            description: Deskripsi video
            tags: List tags (max 500 karakter total)
            category_id: YouTube category ID (22 = People & Blogs)
            privacy_status: public, private, atau unlisted
        
        Returns:
            Dictionary berisi info video yang diupload atau None jika gagal
        """
        
        if not self.youtube:
            logger.error("YouTube service not authenticated. Call authenticate() first.")
            return None
        
        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return None
        
        # Validate title length
        if len(title) > 100:
            logger.warning(f"Title too long ({len(title)} chars), truncating to 100 chars")
            title = title[:97] + "..."
        
        # Prepare metadata
        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags or [],
                'categoryId': category_id
            },
            'status': {
                'privacyStatus': privacy_status,
                'selfDeclaredMadeForKids': False  # Required field
            }
        }
        
        # Check if it's a Short (vertical video < 60s)
        # YouTube Shorts will be auto-detected by YouTube if:
        # - Vertical (aspect ratio 9:16 or similar)
        # - Duration <= 60 seconds
        
        logger.info(f"Uploading video: {video_path}")
        logger.info(f"Title: {title}")
        logger.info(f"Privacy: {privacy_status}")
        
        try:
            # Create media upload
            media = MediaFileUpload(
                video_path,
                chunksize=-1,  # Upload in single request
                resumable=True
            )
            
            # Execute upload
            request = self.youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = None
            logger.info("Starting upload...")
            
            # Upload with progress
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    logger.info(f"Upload progress: {progress}%")
            
            logger.info("Upload completed!")
            
            # Extract info from response
            video_id = response.get('id')
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            shorts_url = f"https://www.youtube.com/shorts/{video_id}"
            
            result = {
                'video_id': video_id,
                'video_url': video_url,
                'shorts_url': shorts_url,  # Shorts URL
                'title': response['snippet']['title'],
                'description': response['snippet']['description'],
                'privacy_status': response['status']['privacyStatus'],
                'upload_status': response['status']['uploadStatus']
            }
            
            logger.info(f"Video uploaded successfully! ID: {video_id}")
            logger.info(f"URL: {video_url}")
            logger.info(f"Shorts URL: {shorts_url}")
            
            return result
        
        except HttpError as e:
            logger.error(f"HTTP Error during upload: {e}")
            
            # Parse error
            if e.resp.status == 403:
                logger.error("Permission denied. Check API quota or OAuth scopes.")
            elif e.resp.status == 400:
                logger.error("Bad request. Check video format or metadata.")
            
            return None
        
        except Exception as e:
            logger.error(f"Unexpected error during upload: {e}", exc_info=True)
            return None
    
    def upload_with_ai_content(
        self,
        video_path: str,
        ai_content: Dict,
        privacy_status: str = "public"
    ) -> Optional[Dict]:
        """
        Upload video dengan konten dari AI Generator
        
        Args:
            video_path: Path ke video
            ai_content: Dictionary dari AI Generator (hasil generate_content)
            privacy_status: public, private, unlisted
        
        Returns:
            Upload result
        """
        
        # Extract data dari AI content
        title = ai_content.get('caption', 'Untitled')[:100]
        
        # Build description
        description_parts = []
        
        if ai_content.get('description_youtube'):
            description_parts.append(ai_content['description_youtube'])
        elif ai_content.get('caption_long'):
            description_parts.append(ai_content['caption_long'])
        
        # Add hashtags
        if ai_content.get('hashtags'):
            hashtags_text = '\n\n' + ' '.join([f'#{tag}' for tag in ai_content['hashtags'][:15]])
            description_parts.append(hashtags_text)
        
        description = '\n\n'.join(description_parts)
        
        # Tags (without # symbol)
        tags = ai_content.get('hashtags', [])[:15]  # Max 15 tags
        
        logger.info("Uploading with AI-generated content...")
        
        return self.upload_video(
            video_path=video_path,
            title=title,
            description=description,
            tags=tags,
            privacy_status=privacy_status
        )


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    """
    Test YouTube Uploader
    """
    
    print("🎬 Testing YouTube Uploader...\n")
    
    try:
        # Initialize uploader
        uploader = YouTubeUploader()
        
        # Authenticate
        print("🔐 Authenticating with Google...\n")
        if not uploader.authenticate():
            print("❌ Authentication failed!")
            exit(1)
        
        print("✅ Authentication successful!\n")
        
        # Check if there's a processed video
        processed_dir = "uploads/processed"
        
        if not os.path.exists(processed_dir) or not os.listdir(processed_dir):
            print("❌ Tidak ada video di uploads/processed/")
            print("💡 Process video dulu dengan Video Processor\n")
            exit(1)
        
        # Get first processed video
        video_files = [f for f in os.listdir(processed_dir) 
                       if f.endswith('.mp4')]
        
        if not video_files:
            print("❌ Tidak ada video .mp4 di uploads/processed/")
            exit(1)
        
        test_video = os.path.join(processed_dir, video_files[0])
        print(f"📹 Test Video: {video_files[0]}\n")
        
        # Test upload
        print("📤 Uploading to YouTube...\n")
        print("⚠  Browser akan terbuka untuk OAuth (sekali saja)")
        print("   Login dengan Google Account kamu\n")
        
        result = uploader.upload_video(
            video_path=test_video,
            title="Test Upload - AI Video Auto Upload",
            description="Test video uploaded automatically using AI Video Auto Upload system.\n\n#shorts #ai #automation",
            tags=["test", "ai", "automation", "shorts"],
            privacy_status="private"  # Private untuk testing
        )
        
        if result:
            print("\n✅ Upload berhasil!\n")
            print(f"📺 Video ID: {result['video_id']}")
            print(f"🔗 Video URL: {result['video_url']}")
            print(f"🔗 Shorts URL: {result['shorts_url']}")
            print(f"🔒 Privacy: {result['privacy_status']}")
            print(f"📊 Status: {result['upload_status']}")
            
            print("\n💡 Video diupload sebagai PRIVATE untuk testing")
            print("   Ubah privacy_status='public' untuk publish\n")
        else:
            print("\n❌ Upload gagal! Check logs/youtube_uploader.log\n")
    
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}\n")
        print("💡 Pastikan file youtube_client_secret.json ada di config/credentials/")
    
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
