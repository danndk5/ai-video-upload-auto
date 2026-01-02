"""
AI Content Generator menggunakan Groq API
Generate caption, hashtags, dan deskripsi untuk video
"""

import json
import os
from groq import Groq
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()


class GroqContentGenerator:
    """
    AI Content Generator menggunakan Groq API
    
    Fitur:
    - Generate caption menarik (max 150 karakter)
    - Generate hashtags relevan (10-15 tags)
    - Generate hook pembuka yang engaging
    - Generate deskripsi panjang untuk YouTube
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Groq client
        
        Args:
            api_key: Groq API key (opsional, bisa dari .env)
        """
        # Load environment variables
        load_dotenv()
        
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY tidak ditemukan! Pastikan sudah diisi di file .env")
        
        # Initialize Groq client
        try:
            self.client = Groq(api_key=self.api_key)
            self.model = "llama-3.3-70b-versatile"  # Model terbaik & gratis
        except Exception as e:
            raise ValueError(f"Gagal inisialisasi Groq client: {str(e)}")
    
    def generate_content(
        self, 
        video_info: Dict[str, str],
        language: str = "id",
        tone: str = "casual"
    ) -> Dict[str, any]:
        """
        Generate konten lengkap untuk video
        
        Args:
            video_info: Dictionary berisi info video
                - title: Judul video
                - description: Deskripsi singkat
                - duration: Durasi video (opsional)
                - category: Kategori (gaming, tutorial, vlog, dll)
            language: Bahasa output ('id' atau 'en')
            tone: Tone konten ('casual', 'professional', 'funny', 'inspiring')
        
        Returns:
            Dictionary berisi:
            - caption: Caption singkat (max 150 char)
            - caption_long: Caption panjang untuk platform yang support
            - hashtags: List hashtags
            - hook: Kalimat pembuka yang menarik
            - description_youtube: Deskripsi lengkap untuk YouTube
            - title_suggestions: Alternatif judul (3 pilihan)
        """
        
        # Validasi input
        if not video_info.get("title"):
            raise ValueError("video_info harus punya 'title'")
        
        # Build prompt
        prompt = self._build_prompt(video_info, language, tone)
        
        try:
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt(language)
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.8,  # Kreativitas tinggi
                max_tokens=2000,
                top_p=0.9
            )
            
            # Parse response
            content = response.choices[0].message.content
            result = self._parse_response(content)
            
            return result
            
        except Exception as e:
            raise Exception(f"Error saat generate content: {str(e)}")
    
    def _get_system_prompt(self, language: str) -> str:
        """System prompt untuk Groq"""
        
        if language == "id":
            return """Kamu adalah AI content creator profesional YouTube Shorts.

ATURAN JUDUL:
- Maksimal 100 karakter TAPI jangan dipaksakan sampai mentok
- Buat judul natural dan langsung to the point
- JANGAN PERNAH potong kata di tengah (contoh: "Ter" dari "Terbaik")
- Kalau kata tidak muat, hapus saja jangan dipaksa
- Boleh pakai emoji kalau relevan
- Contoh bagus: "Cara Masak Nasi Goreng Enak 🍳"

ATURAN CAPTION:
- 2-3 kalimat pendek
- Natural, tidak berlebihan
- Ajak interaksi ringan

ATURAN HASHTAGS:
- 5-8 hashtag relevan
- Mix hashtag besar (#fyp) dan niche
- Pisahkan dengan spasi

FORMAT OUTPUT (JSON):
{
  "caption": "caption singkat natural",
  "hashtags": ["tag1", "tag2", "tag3"],
  "hook": "kalimat pembuka menarik",
  "title_suggestions": ["Judul 1", "Judul 2", "Judul 3"]
}

PENTING: Pastikan semua judul TIDAK ADA kata yang terpotong!"""
        else:
            return """You are a professional YouTube Shorts content creator AI.

TITLE RULES:
- Maximum 100 characters BUT don't force it to the limit
- Create natural and straight-to-the-point titles
- NEVER cut words in the middle (example: "Bes" from "Best")
- If a word doesn't fit, remove it instead of forcing it
- Use emojis if relevant
- Good example: "Easy Fried Rice Recipe 🍳"

CAPTION RULES:
- 2-3 short sentences
- Natural, not excessive
- Light call-to-action

HASHTAG RULES:
- 5-8 relevant hashtags
- Mix popular (#fyp) and niche hashtags
- Separate with spaces

OUTPUT FORMAT (JSON):
{
  "caption": "short natural caption",
  "hashtags": ["tag1", "tag2", "tag3"],
  "hook": "engaging opening line",
  "title_suggestions": ["Title 1", "Title 2", "Title 3"]
}

IMPORTANT: Ensure all titles have NO cut-off words!"""
    
    def _build_prompt(
        self, 
        video_info: Dict[str, str],
        language: str,
        tone: str
    ) -> str:
        """Build prompt untuk Groq"""
        
        title = video_info.get("title", "")
        description = video_info.get("description", "")
        duration = video_info.get("duration", "pendek")
        category = video_info.get("category", "general")
        
        if language == "id":
            prompt = f"""Buatkan konten untuk video clip berikut:

📌 INFORMASI VIDEO:
- Judul: {title}
- Deskripsi: {description}
- Durasi: {duration}
- Kategori: {category}
- Tone: {tone}

📝 TUGAS:
Buatkan konten dalam format JSON berikut:

{{
  "caption": "Caption singkat max 100 karakter yang natural dan menarik",
  "caption_long": "Caption panjang 150-200 karakter dengan call-to-action",
  "hashtags": ["tag1", "tag2", ... 8 tags mix popular & niche],
  "hook": "Kalimat pembuka 10-15 kata yang menarik",
  "description_youtube": "Deskripsi 200-300 kata untuk YouTube",
  "title_suggestions": ["Judul natural 1", "Judul natural 2", "Judul natural 3"]
}}

⚡ PENTING:
- Judul HARUS natural, JANGAN ada kata terpotong
- Caption engaging tapi tidak berlebihan
- Hashtags relevan dengan video
- Bahasa Indonesia yang natural"""
        
        else:
            prompt = f"""Create content for this video clip:

📌 VIDEO INFO:
- Title: {title}
- Description: {description}
- Duration: {duration}
- Category: {category}
- Tone: {tone}

📝 TASK:
Create content in this JSON format:

{{
  "caption": "Short caption max 100 chars that's natural and engaging",
  "caption_long": "Long caption 150-200 chars with call-to-action",
  "hashtags": ["tag1", "tag2", ... 8 tags mix popular & niche],
  "hook": "Opening line 10-15 words that's engaging",
  "description_youtube": "Description 200-300 words for YouTube",
  "title_suggestions": ["Natural title 1", "Natural title 2", "Natural title 3"]
}}

⚡ IMPORTANT:
- Titles MUST be natural, NO cut-off words
- Captions engaging but not excessive
- Hashtags relevant to video
- Natural language"""
        
        return prompt
    
    def _parse_response(self, content: str) -> Dict:
        """Parse JSON response dari Groq"""
        
        try:
            # Cari JSON dalam response
            start = content.find('{')
            end = content.rfind('}') + 1
            
            if start == -1 or end == 0:
                raise ValueError("JSON tidak ditemukan dalam response")
            
            json_str = content[start:end]
            result = json.loads(json_str)
            
            # Validasi struktur
            required_keys = ["caption", "hashtags", "hook"]
            for key in required_keys:
                if key not in result:
                    raise ValueError(f"Key '{key}' tidak ada dalam response")
            
            # Pastikan hashtags adalah list
            if isinstance(result["hashtags"], str):
                result["hashtags"] = [tag.strip() for tag in result["hashtags"].split(",")]
            
            # Clean hashtags (hapus # jika ada)
            result["hashtags"] = [tag.replace("#", "").strip() for tag in result["hashtags"]]
            
            return result
            
        except json.JSONDecodeError as e:
            # Fallback: buat manual dari content
            return {
                "caption": content[:100],
                "caption_long": content[:200],
                "hashtags": ["viral", "trending", "fyp", "foryou"],
                "hook": content[:80],
                "description_youtube": content,
                "title_suggestions": []
            }
    
    def generate_platform_specific(
        self,
        base_content: Dict,
        platform: str
    ) -> Dict:
        """
        Optimize konten untuk platform spesifik
        
        Args:
            base_content: Hasil dari generate_content()
            platform: 'tiktok', 'instagram', 'youtube', 'facebook'
        
        Returns:
            Konten yang sudah dioptimasi untuk platform tersebut
        """
        
        optimized = base_content.copy()
        
        if platform == "tiktok":
            # TikTok: Caption max 150 chars, hashtags 3-5 yang trending
            optimized["caption"] = base_content["caption"][:150]
            optimized["hashtags"] = base_content["hashtags"][:5]
            # Tambah hashtag wajib TikTok
            if "fyp" not in optimized["hashtags"]:
                optimized["hashtags"].insert(0, "fyp")
            if "foryou" not in optimized["hashtags"]:
                optimized["hashtags"].insert(1, "foryou")
        
        elif platform == "instagram":
            # Instagram: Caption bisa panjang, hashtags max 30
            optimized["caption"] = base_content.get("caption_long", base_content["caption"])
            optimized["hashtags"] = base_content["hashtags"][:30]
        
        elif platform == "youtube":
            # YouTube: Pakai description lengkap
            optimized["caption"] = base_content.get("description_youtube", base_content["caption"])
            optimized["hashtags"] = base_content["hashtags"][:15]
        
        elif platform == "facebook":
            # Facebook: Caption medium, hashtags 3-7
            optimized["caption"] = base_content.get("caption_long", base_content["caption"])
            optimized["hashtags"] = base_content["hashtags"][:7]
        
        return optimized


# ============================================
# TESTING & USAGE EXAMPLE
# ============================================

if __name__ == "__main__":
    """
    Test script untuk AI Content Generator
    """
    
    print("🤖 Testing Groq AI Content Generator...\n")
    
    try:
        # Initialize generator
        generator = GroqContentGenerator()
        
        # Contoh video info
        video_info = {
            "title": "Tutorial Cara Bikin AI Auto Upload Video",
            "description": "Tutorial lengkap membuat sistem AI yang bisa upload video otomatis ke TikTok, Instagram, YouTube Shorts dengan caption dan hashtags otomatis",
            "duration": "60 detik",
            "category": "tutorial"
        }
        
        print("📹 Video Info:")
        print(f"   Title: {video_info['title']}")
        print(f"   Category: {video_info['category']}\n")
        
        # Generate content
        print("⏳ Generating content with AI...\n")
        result = generator.generate_content(
            video_info=video_info,
            language="id",
            tone="casual"
        )
        
        # Print hasil
        print("✅ HASIL GENERATE:\n")
        print("📝 Caption:")
        print(f"   {result['caption']}\n")
        
        print("🔥 Hook:")
        print(f"   {result['hook']}\n")
        
        print("🏷 Hashtags:")
        print(f"   #{' #'.join(result['hashtags'][:10])}\n")
        
        if result.get("title_suggestions"):
            print("💡 Title Suggestions:")
            for i, title in enumerate(result["title_suggestions"], 1):
                print(f"   {i}. {title}")
            print()
        
        # Test platform-specific optimization
        print("\n📱 PLATFORM-SPECIFIC OPTIMIZATION:\n")
        
        platforms = ["tiktok", "instagram", "youtube", "facebook"]
        for platform in platforms:
            optimized = generator.generate_platform_specific(result, platform)
            print(f"🎯 {platform.upper()}:")
            print(f"   Caption length: {len(optimized['caption'])} chars")
            print(f"   Hashtags count: {len(optimized['hashtags'])}")
            print(f"   Hashtags: #{' #'.join(optimized['hashtags'][:5])}")
            print()
        
        print("✅ Test berhasil!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Pastikan:")
        print("   1. File .env sudah ada dan berisi GROQ_API_KEY")
        print("   2. API key valid")
        print("   3. Library groq sudah terinstall (pip install groq)")