"""
Auto Setup Script untuk AI Video Auto Upload System
Jalankan: python setup.py
"""

import os
import sys

def create_directory(path):
    """Buat folder jika belum ada"""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"✓ Folder dibuat: {path}")
    else:
        print(f"○ Folder sudah ada: {path}")

def create_file(path, content=""):
    """Buat file dengan content (opsional)"""
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ File dibuat: {path}")
    else:
        print(f"○ File sudah ada: {path}")

def setup_project():
    """Setup lengkap project structure"""
    
    print("\n" + "="*60)
    print("🚀 AI VIDEO AUTO UPLOAD - AUTO SETUP")
    print("="*60 + "\n")
    
    # ============================================
    # 1. BUAT STRUKTUR FOLDER
    # ============================================
    print("\n📁 Membuat struktur folder...\n")
    
    folders = [
        "config/credentials",
        "src/ai",
        "src/uploaders",
        "src/video_processor",
        "src/database",
        "src/utils",
        "api/routes",
        "tests",
        "uploads/input",
        "uploads/processed",
        "uploads/thumbnails",
        "logs",
        "scripts",
    ]
    
    for folder in folders:
        create_directory(folder)
    
    # ============================================
    # 2. BUAT FILE _init_.py
    # ============================================
    print("\n📄 Membuat _init_.py files...\n")
    
    init_files = [
        "src/_init_.py",
        "src/ai/_init_.py",
        "src/uploaders/_init_.py",
        "src/video_processor/_init_.py",
        "src/database/_init_.py",
        "src/utils/_init_.py",
        "api/_init_.py",
        "api/routes/_init_.py",
        "config/_init_.py",
        "tests/_init_.py",
    ]
    
    for init_file in init_files:
        create_file(init_file, '"""Package initialization"""')
    
    # ============================================
    # 3. BUAT .gitkeep UNTUK FOLDER KOSONG
    # ============================================
    print("\n📌 Membuat .gitkeep files...\n")
    
    gitkeep_files = [
        "uploads/.gitkeep",
        "uploads/input/.gitkeep",
        "uploads/processed/.gitkeep",
        "uploads/thumbnails/.gitkeep",
        "logs/.gitkeep",
        "config/credentials/.gitkeep",
    ]
    
    for gitkeep in gitkeep_files:
        create_file(gitkeep)
    
    # ============================================
    # 4. BUAT requirements.txt
    # ============================================
    print("\n📦 Membuat requirements.txt...\n")
    
    requirements = """# AI Content Generator
groq==0.4.0
google-generativeai==0.3.0
openai==1.3.0

# Video Uploaders
google-auth==2.23.0
google-auth-oauthlib==1.1.0
google-api-python-client==2.100.0
TikTokApi==6.0.0
playwright==1.40.0
instagrapi==2.0.0
facebook-sdk==3.1.0

# Video Processing
moviepy==1.0.3
opencv-python==4.8.1.78
Pillow==10.1.0

# Backend API
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
python-dotenv==1.0.0
requests==2.31.0

# Database
sqlalchemy==2.0.23

# Utilities
schedule==1.2.0
pydantic==2.5.0
"""
    
    create_file("requirements.txt", requirements)
    
    # ============================================
    # 5. BUAT .env TEMPLATE
    # ============================================
    print("\n🔑 Membuat .env template...\n")
    
    env_template = """# ============================================
# AI API KEYS
# ============================================
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# ============================================
# YOUTUBE API
# ============================================
YOUTUBE_CLIENT_ID=your_youtube_client_id
YOUTUBE_CLIENT_SECRET=your_youtube_client_secret

# ============================================
# TIKTOK
# ============================================
TIKTOK_SESSION_ID=your_tiktok_session_id

# ============================================
# INSTAGRAM
# ============================================
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_PASSWORD=your_instagram_password

# ============================================
# FACEBOOK
# ============================================
FACEBOOK_ACCESS_TOKEN=your_facebook_access_token
FACEBOOK_PAGE_ID=your_facebook_page_id

# ============================================
# APP CONFIGURATION
# ============================================
UPLOAD_FOLDER=./uploads
MAX_VIDEO_SIZE_MB=500
SUPPORTED_FORMATS=mp4,mov,avi,mkv
API_HOST=0.0.0.0
API_PORT=8000

# ============================================
# DATABASE (Optional)
# ============================================
DATABASE_URL=sqlite:///./uploads.db
"""
    
    create_file(".env", env_template)
    
    # ============================================
    # 6. BUAT .gitignore
    # ============================================
    print("\n🚫 Membuat .gitignore...\n")
    
    gitignore = """# Environment Variables
.env
.env.local
.env.*.local

# Virtual Environment
venv/
env/
ENV/
.venv/

# Python
_pycache_/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Credentials & Secrets
config/credentials/*.json
config/credentials/*.pem
*.key
*.cert

# Uploads & Temporary Files
uploads/input/*
uploads/processed/*
uploads/thumbnails/*
!uploads/input/.gitkeep
!uploads/processed/.gitkeep
!uploads/thumbnails/.gitkeep

# Logs
logs/*.log
*.log

# Database
*.db
*.sqlite
*.sqlite3

# Testing
.pytest_cache/
.coverage
htmlcov/

# OS
Thumbs.db
.DS_Store
"""
    
    create_file(".gitignore", gitignore)
    
    # ============================================
    # 7. BUAT README.md
    # ============================================
    print("\n📖 Membuat README.md...\n")
    
    readme = """# AI Video Auto Upload System

Sistem otomatis untuk upload video ke multiple platform (YouTube Shorts, TikTok, Instagram Reels, Facebook) dengan AI-generated captions & hashtags.

## 🚀 Quick Start

### 1. Install Dependencies
bash
# Buat virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\\Scripts\\activate
# Mac/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# Install Playwright browsers (untuk TikTok)
playwright install


### 2. Setup API Keys
Edit file .env dan isi semua API keys yang dibutuhkan.

### 3. Setup Platform Credentials

*YouTube:*
1. Buat project di [Google Cloud Console](https://console.cloud.google.com)
2. Enable YouTube Data API v3
3. Download OAuth credentials → simpan ke config/credentials/youtube_client_secret.json

*TikTok:*
1. Login TikTok di browser
2. Ambil session cookie → masukkan ke .env

*Instagram:*
1. Username + password → masukkan ke .env

*Facebook:*
1. Buat app di [Meta Developers](https://developers.facebook.com)
2. Generate access token → masukkan ke .env

### 4. Run API Server
bash
python api/app.py


API akan jalan di: http://localhost:8000

Dokumentasi otomatis: http://localhost:8000/docs

## 📁 Struktur Folder


ai_video_auto_upload/
├── src/ai/              # AI content generator
├── src/uploaders/       # Platform uploaders
├── src/video_processor/ # Video processing
├── api/                 # FastAPI backend
├── uploads/             # Video storage
└── logs/                # Log files


## 🔧 Usage

*Upload video via API:*
bash
curl -X POST "http://localhost:8000/upload" \\
  -F "file=@video.mp4" \\
  -F "platforms=youtube,tiktok,instagram"


## 📝 License

MIT License
"""
    
    create_file("README.md", readme)
    
    # ============================================
    # 8. BUAT PLACEHOLDER FILES
    # ============================================
    print("\n📝 Membuat placeholder Python files...\n")
    
    placeholder_files = {
        "config/settings.py": '''"""App configuration settings"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")

# Upload Settings
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "./uploads")
MAX_VIDEO_SIZE_MB = int(os.getenv("MAX_VIDEO_SIZE_MB", 500))
SUPPORTED_FORMATS = os.getenv("SUPPORTED_FORMATS", "mp4,mov,avi").split(",")

# API Settings
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
''',
        
        "src/ai/groq_generator.py": '''"""AI Content Generator using Groq"""

# TODO: Implement Groq AI content generation
''',
        
        "src/uploaders/base_uploader.py": '''"""Base class for all platform uploaders"""

# TODO: Implement base uploader class
''',
        
        "src/uploaders/youtube_uploader.py": '''"""YouTube Shorts uploader"""

# TODO: Implement YouTube upload
''',
        
        "src/uploaders/tiktok_uploader.py": '''"""TikTok uploader"""

# TODO: Implement TikTok upload
''',
        
        "src/uploaders/instagram_uploader.py": '''"""Instagram Reels uploader"""

# TODO: Implement Instagram upload
''',
        
        "src/uploaders/facebook_uploader.py": '''"""Facebook uploader"""

# TODO: Implement Facebook upload
''',
        
        "src/video_processor/video_optimizer.py": '''"""Video optimization for different platforms"""

# TODO: Implement video optimization
''',
        
        "src/utils/logger.py": '''"""Logging utility"""

import logging
import os

def setup_logger(name, log_file, level=logging.INFO):
    """Setup logger"""
    os.makedirs("logs", exist_ok=True)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setFormatter(formatter)
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.addHandler(handler)
    
    return logger
''',
        
        "api/app.py": '''"""FastAPI main application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Video Auto Upload API",
    description="Upload video otomatis ke multiple platform dengan AI captions",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "AI Video Auto Upload API",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# TODO: Import routes dari api/routes/

if _name_ == "_main_":
    import uvicorn
    from config.settings import API_HOST, API_PORT
    
    uvicorn.run(app, host=API_HOST, port=API_PORT)
''',
        
        "scripts/test_connection.py": '''"""Test API connections"""

# TODO: Implement connection tests untuk semua platform
''',
    }
    
    for filepath, content in placeholder_files.items():
        create_file(filepath, content)
    
    # ============================================
    # 9. SUMMARY
    # ============================================
    print("\n" + "="*60)
    print("✅ SETUP SELESAI!")
    print("="*60 + "\n")
    
    print("📋 NEXT STEPS:\n")
    print("1. Edit file .env dan isi API keys kamu")
    print("2. Download credentials platform (YouTube, dll) ke config/credentials/")
    print("3. Install dependencies:")
    print("   python -m venv venv")
    print("   venv\\Scripts\\activate  (Windows)")
    print("   source venv/bin/activate  (Mac/Linux)")
    print("   pip install -r requirements.txt")
    print("   playwright install")
    print("4. Test API server:")
    print("   python api/app.py")
    print("5. Buka http://localhost:8000/docs untuk dokumentasi API\n")
    
    print("📁 Project structure berhasil dibuat!")
    print("📝 File TODO sudah disiapkan, tinggal isi kodenya.\n")

if __name__ == "__main__":
    try:
        setup_project()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)