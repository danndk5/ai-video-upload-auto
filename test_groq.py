from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

# Test 1: Cek API key
api_key = os.getenv("GROQ_API_KEY")
print(f"✓ API Key loaded: {api_key[:20]}...")

# Test 2: Initialize client
try:
    client = Groq(api_key=api_key)
    print("✓ Groq client created successfully")
except Exception as e:
    print(f"✗ Error creating client: {e}")
    exit(1)

# Test 3: Simple request
try:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": "Say 'Hello World' in Indonesian"}
        ],
        max_tokens=50
    )
    
    result = response.choices[0].message.content
    print(f"✓ AI Response: {result}")
    print("\n✅ GROQ API WORKING!")
    
except Exception as e:
    print(f"✗ Error: {e}")