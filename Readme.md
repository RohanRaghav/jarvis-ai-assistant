# 🧠 Jarvis AI Assistant

Jarvis is a **Python-powered AI voice assistant** that performs a wide range of **voice-driven tasks** including speech recognition, code generation, OCR, object detection, web search, file handling, and system control.  
It combines the power of **Whisper, spaCy, OpenCV, Tesseract, and Ollama** to provide an **intelligent, conversational desktop experience**.

---

## ✨ Features

- 🔊 **Voice Activation**: Wake up Jarvis by saying *“Jarvis”* or shut it down with *“You may rest now”*.
- 🗣️ **Speech Recognition**: [OpenAI Whisper](https://github.com/openai/whisper) for accurate transcription.
- 🧠 **Conversation Mode**: Casual small talk or focused *work mode* on your command.
- 🌐 **Web Search & Summarization**: Searches the web and summarizes results.
- 📂 **File Handling**: Reads, writes, and creates files. Can auto-detect programming languages and generate code files.
- 👨‍💻 **Code Generation**: With Ollama, Jarvis can create Python, Java, C++, or other code and save it locally.
- 📸 **Object Detection**: Uses webcam with MobileNet SSD or BLIP for real-time object recognition.
- 📄 **OCR (Screen Reading)**: Reads on-screen text with `pytesseract` + `pyautogui`.
- 🗺️ **Location Lookup**: Provides geolocation data using Geopy.
- 📁 **Word Document Handling**: Reads/writes `.docx` files with `python-docx`.
- 🖥️ **System Control**: Adjust brightness, open apps (Chrome, Notepad, WhatsApp, Spotify, Calculator, etc.).
- 🎵 **Media Control**: Launch Spotify or play music via command.
- 🧮 **Math & Utilities**: Solves spoken math problems and saves notes.

---

## 🛠️ Requirements

- Python **3.8+**
- [FFmpeg](https://ffmpeg.org/download.html) (must be in your PATH)  
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (installed + PATH configured)  
- [Ollama](https://ollama.ai) (for AI code & conversation)  
- A working microphone and webcam  

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/RohanRaghav/jarvis-ai-assistant.git
cd jarvis-ai-assistant

## 📦 Dependencies

Install required packages using pip:

```bash
pip install -r requirements.txt
```

### Example `requirements.txt`

```
speechrecognition
sounddevice
numpy
whisper
spacy
requests
beautifulsoup4
googlesearch-python
pyttsx3
opencv-python
python-docx
pyautogui
pytesseract
geopy
```

Also run:

```bash
python -m spacy download en_core_web_sm
```

## 📁 File Structure

```
├── Main.py         # Main script
├── MobileNetSSD_deploy.prototxt
├── MobileNetSSD_deploy.caffemodel
├── Startup.bat
├── requirements.txt
└── README.md
```

## 🚀 How to Run

1. Ensure you have installed all dependencies.
2. Ensure `ffmpeg` and `tesseract` are installed and properly configured in `PATH`.
3. Run the assistant:

```bash
python jarvis_assistant.py
```

4. Say “Jarvis” to activate it, and use natural commands like:
   - "Open calculator"
   - "Play music"
   - "Read my screen"
   - "Take notes"
   - "Identify objects"
   - "Where is Eiffel Tower?"
   - "Tell me about yourself"

## 🎯 Wake Word & Shutdown

- Say **“Jarvis”** to activate
- Say **“You may rest now”** to shut it down gracefully

## 🧠 Customization

- Add more commands in the `process_text()` function.
- Extend `open_application()` to launch additional software.

## ⚠️ Note

- Ensure `MobileNetSSD` files (`.prototxt` and `.caffemodel`) are in the project directory.
- The app is designed for educational and personal use. Accuracy may vary based on mic quality and environment.

## 👨‍💻 Developed by

**Rohan Raghav**  
Full Stack Developer & AI Enthusiast
