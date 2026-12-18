import os
import platform
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

import pyautogui
import requests

from config import GROQ_API_KEY, GROQ_MODEL

class JarvisBrain:
    def ask_ai(self, prompt: str) -> str:
        key = os.getenv("GROQ_API_KEY", "").strip() or GROQ_API_KEY
        if not key:
            return "My AI connection is not configured. Add your Groq API key as the GROQ_API_KEY environment variable."
        try:
            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={
                    "model": GROQ_MODEL,
                    "messages": [
                        {"role": "system", "content": "You are JARVIS, a concise, helpful desktop assistant. Do not claim to have performed actions unless a tool actually did them."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.6,
                    "max_tokens": 600
                },
                timeout=35
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except requests.RequestException as exc:
            return f"I could not reach the AI service. Check internet, API key, model access, and try again. Details: {exc}"

    def execute(self, command: str):
        text = command.lower().strip()
        if not text:
            return "I didn't catch that."
        if any(x in text for x in ("open chrome", "launch chrome")):
            paths = [
                os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
                os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Google", "Chrome", "Application", "chrome.exe")
            ]
            for path in paths:
                if os.path.exists(path):
                    os.startfile(path)
                    return "Opening Chrome."
            webbrowser.open("https://www.google.com")
            return "Opening Google in your default browser."
        if "open youtube" in text:
            webbrowser.open("https://www.youtube.com")
            return "Opening YouTube."
        if "open google" in text or "open browser" in text:
            webbrowser.open("https://www.google.com")
            return "Opening your browser."
        if "open downloads" in text:
            os.startfile(os.path.join(os.path.expanduser("~"), "Downloads"))
            return "Opening Downloads."
        if "open documents" in text:
            os.startfile(os.path.join(os.path.expanduser("~"), "Documents"))
            return "Opening Documents."
        if "open notepad" in text:
            subprocess.Popen(["notepad.exe"])
            return "Opening Notepad."
        if "open calculator" in text:
            subprocess.Popen(["calc.exe"])
            return "Opening Calculator."
        if "take screenshot" in text or "capture screen" in text:
            folder = os.path.join(os.path.expanduser("~"), "Pictures", "JARVIS Screenshots")
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png"))
            pyautogui.screenshot().save(path)
            return f"Screenshot saved to {path}."
        if "what time" in text or text == "time":
            return datetime.now().strftime("The time is %I:%M %p.")
        if "what date" in text or "today's date" in text:
            return datetime.now().strftime("Today is %A, %d %B %Y.")
        if "volume up" in text or "increase volume" in text:
            pyautogui.press("volumeup", presses=3)
            return "Increasing volume."
        if "volume down" in text or "decrease volume" in text:
            pyautogui.press("volumedown", presses=3)
            return "Decreasing volume."
        if "mute volume" in text or "mute sound" in text:
            pyautogui.press("volumemute")
            return "Toggling mute."
        if "lock computer" in text or "lock laptop" in text:
            subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
            return "Locking your computer."
        if text.startswith("search for "):
            query = text.removeprefix("search for ").strip()
            webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
            return f"Searching the web for {query}."
        if "shutdown" in text or "shut down" in text or "restart computer" in text:
            return "For safety, use the Windows Start menu to confirm shutdown or restart. I will not trigger it by voice."
        return self.ask_ai(command)
