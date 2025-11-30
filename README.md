# AI Video Auto Upload System

Sistem otomatis untuk upload video ke multiple platform (YouTube Shorts, TikTok, Instagram Reels, Facebook) dengan AI-generated captions & hashtags.

## 🚀 Quick Start

### 1. Install Dependencies
bash
# Buat virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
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
curl -X POST "http://localhost:8000/upload" \
  -F "file=@video.mp4" \
  -F "platforms=youtube,tiktok,instagram"


## 📝 License

MIT License
