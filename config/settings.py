"""App configuration settings"""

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
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", 8000))
