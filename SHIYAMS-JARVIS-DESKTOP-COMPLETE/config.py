import os

# Set GROQ_API_KEY as a Windows environment variable.
# Never paste API keys into source code or commit them to GitHub.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
WAKE_WORD = "jarvis"
VOICE_LANGUAGE = "en-IN"
