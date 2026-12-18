import threading
import time
import speech_recognition as sr
import pyttsx3

class VoiceEngine:
    """Internet-based speech recognition using Google's public web recognizer."""
    def __init__(self, on_status, on_command):
        self.on_status = on_status
        self.on_command = on_command
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.stop_event = threading.Event()
        self.thread = None
        self.tts_lock = threading.Lock()
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self.on_status("VOICE LISTENING STOPPED")

    def speak(self, text):
        def run():
            with self.tts_lock:
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                except Exception:
                    pass
        threading.Thread(target=run, daemon=True).start()

    def _listen_loop(self):
        try:
            with sr.Microphone() as source:
                self.on_status("CALIBRATING MICROPHONE...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self.on_status('LISTENING — SAY "JARVIS"')
                while not self.stop_event.is_set():
                    try:
                        audio = self.recognizer.listen(source, timeout=2, phrase_time_limit=7)
                    except sr.WaitTimeoutError:
                        continue
                    try:
                        heard = self.recognizer.recognize_google(audio, language="en-IN").lower()
                    except sr.UnknownValueError:
                        continue
                    except sr.RequestError:
                        self.on_status("SPEECH SERVICE / INTERNET ERROR")
                        time.sleep(2)
                        continue
                    if "jarvis" in heard:
                        command = heard.replace("jarvis", "", 1).strip(" ,.!?")
                        self.on_status("JARVIS ACTIVATED")
                        if not command:
                            self.speak("Yes. I am listening.")
                            self.on_status("SAY YOUR COMMAND")
                            try:
                                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=9)
                                command = self.recognizer.recognize_google(audio, language="en-IN")
                            except Exception:
                                self.on_status('LISTENING — SAY "JARVIS"')
                                continue
                        self.on_status("PROCESSING: " + command[:55].upper())
                        self.on_command(command)
        except Exception as exc:
            self.on_status(f"MICROPHONE ERROR: {exc}")

