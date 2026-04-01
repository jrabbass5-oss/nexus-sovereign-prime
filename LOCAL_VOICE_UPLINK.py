
import speech_recognition as sr
import requests
import time
import json
import threading

# CONFIG
API_URL = "http://127.0.0.1:7777/api/multi-chat"
TARGET_AGENT = "NEXUS"

import urllib.request
import urllib.error

def send_to_nexus(text):
    print(f"🚀 Sending to {TARGET_AGENT}: {text}")
    try:
        payload = json.dumps({"target": TARGET_AGENT, "message": text}).encode('utf-8')
        req = urllib.request.Request(API_URL, data=payload, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                data = json.load(response)
                print(f"🤖 RESPONSE: {data.get('response', '')}")
    except Exception as e:
        print(f"❌ Error sending to Nexus: {e}")

def listen_loop():
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    
    # List Mics
    print("Listening for input... (Press Ctrl+C to stop)")
    
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=1)
        print("✅ Ready! Speak now.")
        
        while True:
            try:
                # Listen
                audio = r.listen(source, timeout=None, phrase_time_limit=10)
                print("⏳ Transcribing...")
                
                # Recognize (Using Google Free API for now, could be Whisper local)
                text = r.recognize_google(audio)
                print(f"🗣️ YOU SAID: {text}")
                
                if text:
                    send_to_nexus(text)
                    
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                print("?")
            except sr.RequestError as e:
                print(f"❌ API Error: {e}")
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"⚠️ Error: {e}")

if __name__ == "__main__":
    print("🎙️ NEXUS LOCAL VOICE UPLINK 🎙️")
    print("------------------------------")
    
    try:
        listen_loop()
    except Exception as e:
        print(f"CRITICAL: {e}")
        print("Do you have 'SpeechRecognition' and 'pyaudio' installed?")
        print("Try: pip install SpeechRecognition pyaudio requests")
