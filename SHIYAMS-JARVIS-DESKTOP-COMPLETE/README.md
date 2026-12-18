# SHIYAM'S JARVIS — Desktop Edition

Windows 11 desktop assistant starter with a live animated HUD, voice activation phrase, common laptop commands, Groq AI chat, and webcam hand mouse.

## Features included in source
- Animated futuristic circular HUD.
- Speech listening loop; say "Jarvis" followed by a command, or say "Jarvis" then speak after the prompt.
- Speech recognition via SpeechRecognition's Google web recognizer (internet required).
- Text-to-speech via pyttsx3.
- Groq chat API integration.
- Common commands: open Chrome/Google/YouTube/Notepad/Calculator/Downloads/Documents, web search, screenshot, time/date, volume, lock PC.
- Webcam hand mouse: index fingertip moves cursor; thumb-index pinch clicks; press Q in the camera window to stop.
- GitHub Actions Windows build workflow.

## Important limitations and safety
- This is a complete first implementation of the listed starter features, but it has NOT been tested on your specific laptop. Camera drivers, microphone selection, Windows security and GitHub runner packaging can require fixes.
- Speech recognition uses an online Google recognizer; it is not an offline wake-word model. It listens for the word "jarvis" in recognized speech. Internet and microphone permissions are required.
- Groq AI is optional. Without GROQ_API_KEY, local commands still work but AI questions return a setup message.
- Do not store API keys in source code or GitHub commits.
- Voice-initiated shutdown/restart is deliberately disabled. Confirm these actions manually in Windows.
- Hand mouse has cursor movement and pinch-click only. Use it carefully; test with other apps closed. Press Q in the camera preview to stop it.
- GitHub Actions builds the program; it does not access your laptop webcam/microphone. The executable must run locally on Windows.

## Run locally (recommended first test)
Install Python 3.12 64-bit. In PowerShell from this folder:

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PyAudio installation fails, install a compatible PyAudio wheel for Python 3.12 or use the GitHub build and report the exact error. Make sure Windows Settings > Privacy & security > Microphone and Camera allow desktop apps.

## Configure Groq
Create an API key in https://console.groq.com/ . In PowerShell, for the current terminal session:

```powershell
$env:GROQ_API_KEY="YOUR_KEY_HERE"
python main.py
```

Never upload the key to GitHub or share it in screenshots. For a permanent setting, use Windows Environment Variables.

## GitHub build
1. Create a new private repository named `SHIYAMS-JARVIS-DESKTOP`.
2. Extract this ZIP and upload its contents to the repository root (including the hidden `.github` folder).
3. Open Actions and run **Build SHIYAM'S JARVIS Desktop**.
4. Download the `SHIYAMS-JARVIS-Windows` artifact from the successful workflow run.
5. Extract the artifact on Windows 11 and run `SHIYAMS-JARVIS.exe`.

The app may trigger Windows SmartScreen because it is not code-signed. Only run builds from your own repository.
