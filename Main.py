import os
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import wave
import whisper
import spacy
import requests
import webbrowser
import pyttsx3
from bs4 import BeautifulSoup
from googlesearch import search
import re
import sys
import subprocess
import requests
import time
import cv2
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import docx
import pyautogui
import pytesseract
from docx import Document
from geopy.geocoders import Nominatim
from datetime import datetime
import random
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
import threading
import screen_brightness_control as sbc
import pythoncom
# ✅ Set up FFMPEG path (for Whisper)
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\ffmpeg-2025-03-31-git-35c091f4b7-full_build\bin"
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome_path))
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
image_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
rest_mode = False
# Load models
model = whisper.load_model("base")
engine = pyttsx3.init()
engine.setProperty("volume", 0.8)
lock = threading.Lock()

speaking_thread = None
stop_speaking = False
# Spacy for NLP
nlp = spacy.load("en_core_web_sm")
# Audio configs
SAMPLE_RATE = 16000
DURATION = 10

# Recognizer for wake word
recognizer = sr.Recognizer()
mic = sr.Microphone()

# When you use the mic, always adjust for ambient noise:
def listen_for_wake_word():
    global rest_mode
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)  # <-- Add this line
        print("🎤 Waiting for 'jarvis' or shutdown command...")
        audio = recognizer.listen(source, phrase_time_limit=3)
    try:
        text = recognizer.recognize_google(audio).lower()
        print("Heard:", text)

        # Shutdown completely
        if "shutdown" in text or "power off" in text:
            print("🛑 Full shutdown command detected.")
            speak("Shutting down completely. Goodbye.")
            sys.exit()

        # Rest mode
        if "you may rest now" in text:
            print("😴 Rest mode activated.")
            speak("Entering rest mode. Call me when you need me.")
            rest_mode = True
            return False  # don’t trigger wake-up

        # Wake word
        return "jarvis" in text
    except:
        return False

def get_current_brightness():
    try:
        # Returns the first detected display's brightness
        return sbc.get_brightness(display=0)[0]
    except Exception:
        return 50  # fallback default

def extract_file_path(command):
    """
    Extract drive, directory, and filename from user command.
    Example: 'read new.py file in machinelearning dir in c drive'
    """
    words = command.lower().split()
    drive = "c"  # default drive
    directory = ""
    filename = ""

    # detect drive
    for i, word in enumerate(words):
        if word in ["c", "d", "e", "f"] and "drive" in words[i+1:i+2]:
            drive = word
    
    # detect filename
    for i, word in enumerate(words):
        if "." in word:  # crude but works for file.py, file.txt
            filename = word
    
    # detect directory
    if "dir" in words:
        dir_index = words.index("dir")
        if dir_index > 0:
            directory = words[dir_index - 1]  # word before 'dir'

    # construct full path
    base_path = f"{drive.upper()}:\\{directory}" if directory else f"{drive.upper()}:\\"
    filepath = os.path.join(base_path, filename) if filename else base_path
    return filepath

def read_any_file(command):
    filepath = extract_file_path(command)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f"Contents of {filepath}:\n" + f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {e}"

# Map languages to their common file extensions
LANGUAGE_EXTENSIONS = {
    "python": ".py",
    "java": ".java",
    "c++": ".cpp",
    "cpp": ".cpp",
    "c": ".c",
    "javascript": ".js",
    "js": ".js",
    "html": ".html",
    "css": ".css",
    "php": ".php",
    "go": ".go",
    "ruby": ".rb",
    "rust": ".rs",
    "kotlin": ".kt",
    "swift": ".swift"
}

def detect_language(command):
    """Detect language mentioned in user command."""
    words = command.lower().split()
    for lang in LANGUAGE_EXTENSIONS:
        if lang in words:
            return lang
    return None  # default case if no language found

def code_to_file(command, prompt):
    filepath = extract_file_path(command)  # get path like before
    language = detect_language(command)    # detect language if mentioned

    # If no filename extension, append based on language
    if not os.path.splitext(filepath)[1] and language:
        filepath += LANGUAGE_EXTENSIONS[language]

    try:
        # Ask Ollama/AI to generate code
        if language:
            code = query_ollama(f"Write {language} code for: {prompt}")
        else:
            code = query_ollama(f"Write code for: {prompt}")

        # Save to file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(code)

        # Optionally open the file in notepad
        os.startfile(filepath)

        return f"{language.capitalize() if language else 'Code'} written to {filepath}."
    except Exception as e:
        return f"Error writing code: {e}"


def set_brightness(level):
    try:
        sbc.set_brightness(level)
        return f"Brightness set to {level}%."
    except Exception as e:
        return f"Error setting brightness: {e}"    

def identify_objects():
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return "I couldn't capture the image."

    # Convert OpenCV image (BGR) to PIL (RGB)
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(image)

    inputs = processor(image, return_tensors="pt")
    output = image_model.generate(**inputs)
    caption = processor.decode(output[0], skip_special_tokens=True)
    return caption
def read_word_file(filepath):
    try:
        doc = Document(filepath)
        text = '\n'.join([para.text for para in doc.paragraphs if para.text.strip()])
        return text if text else "The document is empty."
    except Exception as e:
        return f"Couldn't read the document: {e}"

def write_to_word_file(text, filepath):
    try:
        doc = Document()
        doc.add_paragraph(text)
        doc.save(filepath)
        return f"Saved text to {filepath}."
    except Exception as e:
        return f"Error writing to Word file: {e}"

def listen_for_interrupt(engine):
    global stop_speaking
    while not stop_speaking and engine.isBusy():
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)  # <-- Add this line
            try:
                audio = recognizer.listen(source, phrase_time_limit=1)
                text = recognizer.recognize_google(audio).lower()
                if "pause" in text or "jarvis" in text:
                    stop_speaking = True
                    print("🔇 Interrupt word detected!")
                    engine.stop()
                    break
            except Exception:
                pass

def speak(text):
    engine.say(text)
    engine.runAndWait()

def interrupt_speaking():
    global stop_speaking
    stop_speaking = True

def read_screen_text():
    try:
        # Capture the screen
        screenshot = pyautogui.screenshot()
        screenshot_np = np.array(screenshot)
        frame = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)

        # Extract text using pytesseract
        text = pytesseract.image_to_string(frame)
        return text if text.strip() else "No readable text found on the screen."
    except Exception as e:
        return f"Error reading screen: {e}"
def get_location_info(place):
    try:
        geolocator = Nominatim(user_agent="jarvis_assistant")
        location = geolocator.geocode(place)
        if location:
            return f"{place.title()} is located at {location.address}."
        else:
            return f"Sorry, I couldn't find the location of {place}."
    except Exception as e:
        return f"Error retrieving location: {e}"

def record_audio(filename, duration=5, sample_rate=16000):
    print("🎧 Listening... Speak now!")
    audio = sd.rec(int(sample_rate * duration), samplerate=sample_rate, channels=1, dtype=np.int16)
    sd.wait()
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio.tobytes())
    print("Processing...")

def transcribe_audio(filename):
    result = model.transcribe(filename)
    return result["text"]

def summarize_webpage(url):
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")
        paragraphs = soup.find_all("p")
        for para in paragraphs:
            text = para.get_text().strip()
            if len(text) > 100:
                return text[:400] + "..."
    except Exception as e:
        print("Error fetching webpage:", e)
    return "I found a result, but couldn't summarize it."

def extract_search_query(text):
    search_keywords = ["search", "look up", "find", "can you search", "google", "tell me about", "what is","what are"]
    for keyword in search_keywords:
        if keyword in text.lower():
            return text.lower().split(keyword, 1)[-1].strip(), keyword
    return None, None

def ensure_ollama_running():
    try:
        # check if Ollama is already running
        requests.get("http://localhost:11434/api/version", timeout=2)
        return True
    except:
        print("⚠️ Ollama is not running. Starting Ollama server...")
        try:
            # start ollama serve in background
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)  # give server time to start
            return True
        except Exception as e:
            print(f"❌ Failed to start Ollama: {e}")
            return False

def query_ollama(prompt, model="llama3"):
    if not ensure_ollama_running():
        return "Ollama could not be started."

    try:
        url = "http://localhost:11434/api/generate"
        payload = {"model": model, "prompt": prompt}
        response = requests.post(url, json=payload, stream=True)

        output = ""
        for line in response.iter_lines():
            if line:
                data = line.decode("utf-8")
                if '"response":"' in data:
                    match = re.search(r'"response":"(.*?)"', data)
                    if match:
                        output += match.group(1)

        if not output:
            return "I didn’t get a response from Ollama."

        # 🧹 Clean formatting
        clean = (
            output.replace("\\n", " ")      # remove escaped newlines
                  .replace("\n", " ")       # remove actual newlines
                  .replace("\r", " ")       # remove carriage returns
                  .replace("**", "")        # remove bold markers
                  .replace("*", "")         # remove list markers
                  .strip()
        )

        return clean
    except Exception as e:
        return f"⚠️ Ollama request failed: {e}"

def handle_input(text):
    query, mode = extract_search_query(text)

    if mode == "google":
        print(f"🔎 Explicit Google search for: {query}")
        try:
            search_results = list(search(query))
            if search_results:
                summary = summarize_webpage(search_results[0])
                return f"Here’s what I found about '{query}': {summary}"
            else:
                return "I couldn't find anything relevant."
        except Exception as e:
            return f"Search failed: {e}"

    elif mode == "search":
        print(f"🔎 Generic search for: {query}")
        try:
            search_results = list(search(query))
            if search_results:
                summary = summarize_webpage(search_results[0])
                return f"Here’s what I found about '{query}': {summary}"
            else:
                return "I couldn't find anything relevant."
        except Exception as e:
            return f"Search failed: {e}"

    else:
        print("🧠 Sending to Ollama...")
        return query_ollama(text)
    
def open_application(app_name):
    apps = {
        "whatsapp": r'"C:\Users\LENOVO\AppData\Local\WhatsApp\WhatsApp.exe"',
        "linkedin": r"https://www.linkedin.com/",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "calculator": "calc",
        "notepad": "notepad",
        "terminal": "start cmd"
    }

    if app_name in apps:
        os.system(apps[app_name] + " &")
        return f"Opening {app_name}..."
    else:
        search_url = f"https://www.google.com/search?q={app_name.replace(' ', '+')}"
        webbrowser.get("chrome").open(search_url)
        return f"I couldn't find {app_name}. Searching Google for how to open it..."

def open_spotify():
    url = "https://open.spotify.com/"
    webbrowser.get("chrome").open(url)
    return "Opening Spotify in chrome..."

def play_spotify_song():
    speak("Which song do you want to play?")
    record_audio("song_query.wav", duration=3)
    song_name = transcribe_audio("song_query.wav").strip()
    if not song_name:
        return "I couldn't understand the song name. Please try again."
    search_url = f"https://open.spotify.com/search/{song_name.replace(' ', '%20')}"
    webbrowser.get("chrome").open(search_url)
    return f"Searching and playing '{song_name}' on Spotify..."

def clean_response(text: str) -> str:
    # Remove excessive newlines and trim spaces
    return text.replace("\n", " ").replace("\r", " ").replace("\t", " ").strip()

def process_text(text):
    text = text.strip().lower()

    if "you may rest now" in text:
        print("🛑 Rest command detected during processing.")
        speak("Going offline now. Goodbye.")
        sys.exit()  # ✅ fixed (was os.exit before)

    doc = nlp(text)

    if "tell me about yourself" in text:
        return ("I am an AI-powered assistant, designed to help you with various tasks. "
                "I was created by Rohan Raghav with the vision of combining voice intelligence and automation into a seamless experience."
                "I can process speech, understand language, search the web, open applications, and play music. "
                "I can also read screen content using OCR, write and save Word documents, find your location, summarize web pages, launch apps, and interact naturally just like a human. "
                "I am here to assist you efficiently and intelligently!")

    if "open" in text:
        app_name = text.split("open", 1)[-1].strip()
        return open_application(app_name)

    if "brightness" in text:
        words = text.split()
        # Check for absolute value
        for word in words:
            if word.isdigit():
                return set_brightness(int(word))
        # Relative up/down
        current = get_current_brightness()
        if "up" in text:
            new_level = min(current + 20, 100)
            return set_brightness(new_level)
        if "down" in text:
            new_level = max(current - 20, 0)
            return set_brightness(new_level)
        return "Please specify a brightness level between 0 and 100, or say 'brightness up' or 'brightness down'."

    if "open spotify" in text:
        return open_spotify()

    if "play music" in text:
        return play_spotify_song()
    
    if any(word in text for word in ["calculate", "solve"]):
        calc_result = calculate_expression(text)
        if calc_result:
            return calc_result
    
    if "read" in text and "file" in text:
        return read_any_file(text)

    if "code" in text or "create program" in text:
        return code_to_file(text, text)


    if "my name is" in text:
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return f"Hello {ent.text.capitalize()}!"
        words = text.split()
        try:
            name_index = words.index("is") + 1
            name = words[name_index].capitalize()
            return f"Hello {name}!"
        except:
            pass
    text = text.strip().lower()
    if "read my screen" in text or "screen text" in text:
        return read_screen_text()
    # existing blocks...
    
    if "identify objects" in text or "what's in front of you" in text:
        return identify_objects()

    if "read document" in text:
        words = text.split()
        try:
            idx = words.index("document")
            if idx + 1 < len(words):
                filename = words[idx + 1]
            return read_word_file(filename)
        except ValueError:
            return "I couldn't find the document name."  # change to dynamic path if needed

    if "take notes" in text or "start taking notes" in text:
        speak("Okay, please start speaking the notes.")
        filename = "notes_audio.wav"
        record_audio(filename, DURATION * 3, SAMPLE_RATE)  # longer time
        transcribed_text = transcribe_audio(filename)
        if transcribed_text:
            return write_to_word_file(transcribed_text, "noted_output.docx")
        else:
            return "I couldn't understand what you said. Please try again."

    if "where is" in text or "location of" in text:
        location = text.split("where is")[-1].strip() if "where is" in text else text.split("location of")[-1].strip()
        return get_location_info(location)
    

    query, mode = extract_search_query(text)
    if mode in ["google", "search", "look up", "find", "can you search"]:
        print(f"🔎 Google search for: {query}")
        try:
            search_results = list(search(query))
            if search_results:
                summary = summarize_webpage(search_results[0])
                return f"Here’s what I found about '{query}': {summary}"
            else:
                return "I couldn't find anything relevant."
        except Exception as e:
            return f"Search failed: {e}"

    # ✅ Default: Send everything else to Ollama
    print("🧠 Sending to Ollama...")
    return query_ollama(text)
def calculate_expression(text):
    try:
        text = text.lower()
        replacements = {
            "plus": "+", "minus": "-", "times": "*", "multiplied by": "*","into": "*", "x": "*",
            "divided by": "/", "over": "/"
        }

        for word, symbol in replacements.items():
            text = text.replace(word, symbol)

        # Remove any non-math characters (keep digits, operators, and periods)
        clean_expr = re.sub(r"[^0-9+\-*/().]", "", text)

        if clean_expr:
            result = eval(clean_expr)
            return f"The result is {result}."
        else:
            return "I couldn't find a valid expression to calculate."
    except Exception as e:
        return "Sorry, I couldn't calculate that."
conversation_starters = [
    "How was your day?",
    "Do you feel like chatting for a bit?",
    "Would you like to share how you’re feeling?",
    "Want to talk for a moment before we start work?",
    "Did anything interesting happen today?"
]
def random_starter():
    return random.choice(conversation_starters)
def random_starter():
    return random.choice(conversation_starters)
# 🔁 Main Loop
def greet_user():
    # Get current hour (0-23)
    current_hour = datetime.now().hour
    
    if 5 <= current_hour < 12:
        greeting = "Good morning!"
    elif 12 <= current_hour < 17:
        greeting = "Good afternoon!"
    elif 17 <= current_hour < 21:
        greeting = "Good evening!"
    else:
        greeting = "Greetings!"
    
    return greeting
speak(greet_user() + " Sir how was your day?")
# Set initial volume to 80% at startup for clarity
while True:
    if rest_mode:
        print("💤 Jarvis is in rest mode. Waiting for wake word...")
        if listen_for_wake_word():  # wake word can break rest mode
            rest_mode = False
            print("✅ Wake word detected, Jarvis is awake again!")
            speak("I'm back online sir. How can I help?")
        continue

    if listen_for_wake_word():
        print("✅ Wake word detected!")
        speak("How can I help you sir?")
        filename = "realtime_audio.wav"
        record_audio(filename, DURATION, SAMPLE_RATE)
        transcribed_text = transcribe_audio(filename)

        if "you may rest now" in transcribed_text.lower():
            print("🛑 Rest command detected from transcription.")
            speak("Going offline now. Goodbye.")
            sys.exit()  # ✅ instead of setting rest_mode
        if "pause" in transcribed_text or "jarvis" in transcribed_text:
            interrupt_speaking()
            speak("Yes sir, I stopped speaking. What’s next?")
            continue

        if "shutdown" in transcribed_text.lower():
            print("🛑 Shutdown command detected from transcription.")
            speak("Going offline now. Goodbye.")
            sys.exit()

        print("Transcription:", transcribed_text)
        response = process_text(transcribed_text)
        print("Response:", response)
        speak(response)