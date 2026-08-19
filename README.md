# 🏋️ Voice-Controlled Workout Timer & Set Logger

A Python-based, hands-free workout timer that listens to your voice commands to start, stop, reset, and automatically log your exercise sets with repetition counts.

---

## 📌 Features

* **Voice Controls:** Start, stop, and reset the workout timer using speech recognition.
* **Set Logging:** Parse exercise names and repetition counts directly from spoken commands (e.g., *"Record 15 Pushups"*).
* **Audio Feedback:** Spoken text-to-speech confirmation after every executed action so you don't need to look at your screen.
* **Live Display:** Clean terminal interface showing real-time elapsed workout time.

---

## 🛠️ Requirements & Prerequisites

Make sure you have **Python 3.8+** installed on your system.

### Operating System Dependencies

* **macOS / Linux:** May require `portaudio` installed for microphone support:
  ```bash
  # macOS
  brew install portaudio

  # Ubuntu/Debian
  sudo apt-get install python3-pyaudio portaudio19-dev
**********************************************************************************************
📦 Installation
Clone the repository:

Bash
git clone [https://github.com/Bembdeshri/voice_Controller_timer.git](https://github.com/Bembdeshri/voice_Controller_timer.git)
cd voice_Controller_timer
Set up a virtual environment (Recommended):

Bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
Install dependencies:

Bash
pip install SpeechRecognition pyaudio pyttsx3
🚀 How to Run
Execute the main script from your terminal:

Bash
python basic_01.py
Ensure your microphone permissions are enabled for your terminal or IDE.
*******************************************************************************************
🗣️ How to Use & Spoken Commands
Once the application starts, speak clearly into your microphone:

"Start" or "Begin" — Starts the workout timer.

"Stop" or "Pause" — Pauses the running timer.

"Reset" — Resets the timer back to zero.

"Record <Reps> <Exercise>" or "Log <Reps> <Exercise>" — Logs your completed set.

Example: "Record 15 Pushups"

Example: "Log 20 Squats"

"Exit" or "Quit" — Ends the program session.
**********************************************************************************************
📂 Project Structure
Plaintext
voice_Controller_timer/
│
├── basic_01.py          # Main Python script for voice tracking and timer engine
└── README.md            # Project documentation and guide
