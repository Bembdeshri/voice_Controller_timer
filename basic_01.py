import speech_recognition as sr
import datetime
import time
import threading
import tkinter as tk

# Try importing winsound for Windows beep alert, otherwise use print fallback
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

# --- Global Application State ---
timer_seconds = 60          
total_duration = 60         
default_timer_seconds = 30  
timer_running = False
timer_thread = None
timer_lock = threading.Lock()

# --- Tkinter GUI Setup ---
root = tk.Tk()
root.title("Voice-Controlled Countdown Timer")
root.geometry("450x680")
root.config(bg="#121212")
root.resizable(False, False)

# Canvas for the Circular Progress Bar & Big Timer
canvas = tk.Canvas(root, width=300, height=280, bg="#121212", highlightthickness=0)
canvas.pack(pady=10)

# Status Label for Voice feedback
status_var = tk.StringVar()
status_var.set("🎙️ Listening... Say a command below.")
status_label = tk.Label(root, textvariable=status_var, font=("Arial", 11), fg="#47E58C", bg="#121212")
status_label.pack(pady=5)

# Command List Reference Panel (Footer UI)
cmd_frame = tk.Frame(root, bg="#1E2320", bd=1, relief="solid")
cmd_frame.pack(padx=20, pady=10, fill="both", expand=True)

cmd_title = tk.Label(cmd_frame, text="💬 Available Voice Commands:", font=("Arial", 10, "bold"), fg="#FFFFFF", bg="#1E2320")
cmd_title.pack(anchor="w", padx=10, pady=(8, 4))

commands_list = [
    "• 'Start timer' (or 'start timer for 45 seconds')",
    "• 'Stop timer' (Pause the countdown)",
    "• 'Resume timer' (Continue after pausing)",
    "• 'Reset timer' (Back to default or specified time)",
    "• 'Set timer for [X] minutes/seconds'",
    "• 'What time is it' / 'What is today's date'",
    "• 'Stop application' (Quit assistant)"
]

for cmd in commands_list:
    lbl = tk.Label(cmd_frame, text=cmd, font=("Arial", 9), fg="#C8EDD7", bg="#1E2320")
    lbl.pack(anchor="w", padx=15, pady=1)


def draw_timer_ui(current_secs, total_secs):
    """Draws the single circular progress ring and updates the big time text."""
    canvas.delete("all")
    
    cx, cy, r = 150, 140, 115
    
    # Background Track Ring
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#2A2F2D", width=10)
    
    # Calculate progress angle
    if total_secs > 0:
        progress_ratio = max(0.0, min(1.0, current_secs / total_secs))
    else:
        progress_ratio = 0.0
        
    extent_angle = 360 * progress_ratio
    
    # Foreground Active Progress Arc
    if extent_angle > 0:
        canvas.create_arc(
            cx - r, cy - r, cx + r, cy + r,
            start=90, extent=-extent_angle,
            outline="#47E58C", width=10, style="arc"
        )
        
    # Format Big Timer Text (MM:SS)
    mins, secs = divmod(current_secs, 60)
    time_str = '{:02d}:{:02d}'.format(mins, secs)
    
    # Draw Big Timer Number in the center
    canvas.create_text(cx, cy, text=time_str, font=("Arial", 38, "bold"), fill="#FFFFFF")


def play_completion_sound():
    """Plays an alert chime/beep when the timer hits zero."""
    if HAS_WINSOUND:
        # Play a sequence of 3 friendly notification beeps (Frequency in Hz, Duration in ms)
        for _ in range(3):
            winsound.Beep(1000, 200)
            time.sleep(0.1)
    else:
        # Fallback multi-beep string for non-Windows systems
        print("\a")


# --- Background Worker Thread ---
def countdown_worker():
    global timer_seconds, timer_running, total_duration
    
    while True:
        with timer_lock:
            if not timer_running:
                break
            current_t = timer_seconds
            total_t = total_duration

        root.after(0, lambda: draw_timer_ui(current_t, total_t))

        if current_t > 0:
            time.sleep(1)
            with timer_lock:
                if timer_running and timer_seconds == current_t:
                    timer_seconds -= 1
        else:
            with timer_lock:
                if timer_running:
                    status_var.set("🔥 Fire in the hole!! Time's Up!")
                    timer_running = False
            root.after(0, lambda: draw_timer_ui(0, total_t))
            # Trigger alert sound safely in background thread
            threading.Thread(target=play_completion_sound, daemon=True).start()
            break


# --- Time Parser Helper ---
def parse_time_from_speech(text):
    total_seconds = 0
    words = text.split()
    
    for i in range(len(words)):
        if words[i].isdigit():
            val = int(words[i])
            if i + 1 < len(words):
                unit = words[i + 1]
                if "hour" in unit:
                    total_seconds += val * 3600
                elif "minute" in unit or "min" in unit:
                    total_seconds += val * 60
                elif "second" in unit or "sec" in unit:
                    total_seconds += val
        elif words[i] in ["a", "an"] and i + 1 < len(words):
            if "minute" in words[i + 1]:
                total_seconds += 60
            elif "hour" in words[i + 1]:
                total_seconds += 3600

    return total_seconds


# --- Voice Command Actions ---

def handle_start_timer(text=""):
    global timer_running, timer_thread, timer_seconds, total_duration
    
    spoken_time = parse_time_from_speech(text)
    
    with timer_lock:
        if spoken_time > 0:
            timer_seconds = spoken_time
            total_duration = spoken_time
        elif timer_seconds <= 0:
            timer_seconds = default_timer_seconds
            total_duration = default_timer_seconds

        if timer_running:
            status_var.set("Timer is already running!")
            return

        timer_running = True
        total_duration = timer_seconds 

    if timer_thread is None or not timer_thread.is_alive():
        timer_thread = threading.Thread(target=countdown_worker, daemon=True)
        timer_thread.start()
        status_var.set(f"▶️ Started timer: {timer_seconds}s")
    else:
        status_var.set(f"▶️ Resumed timer: {timer_seconds}s")

def handle_resume_timer():
    global timer_running, timer_thread, timer_seconds
    with timer_lock:
        if timer_running:
            status_var.set("Timer is already running!")
            return
        if timer_seconds <= 0:
            timer_seconds = default_timer_seconds
        timer_running = True

    if timer_thread is None or not timer_thread.is_alive():
        timer_thread = threading.Thread(target=countdown_worker, daemon=True)
        timer_thread.start()
    status_var.set(f"▶️ Resumed timer: {timer_seconds}s")

def handle_set_timer(text):
    global timer_seconds, total_duration
    spoken_time = parse_time_from_speech(text)
    
    if spoken_time > 0:
        with timer_lock:
            timer_seconds = spoken_time
            total_duration = spoken_time
        status_var.set(f"⏱️ Timer set to {timer_seconds}s")
        draw_timer_ui(timer_seconds, total_duration)
    else:
        status_var.set("⚠️ Specify time (e.g. 'set timer for 45 seconds')")

def handle_reset_timer(text=""):
    global timer_seconds, total_duration, timer_running, default_timer_seconds
    
    spoken_time = parse_time_from_speech(text)
    reset_value = spoken_time if spoken_time > 0 else default_timer_seconds
    
    with timer_lock:
        timer_seconds = reset_value
        total_duration = reset_value
        timer_running = True 
        
    status_var.set(f"🔄 Timer reset to {timer_seconds}s")
    draw_timer_ui(timer_seconds, total_duration)

def handle_stop_timer():
    global timer_running
    with timer_lock:
        if timer_running:
            timer_running = False
            status_var.set("⏸️ Timer paused successfully.")
        else:
            status_var.set("No active timer running.")

def handle_current_time():
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    status_var.set(f"🕒 Current Time: {current_time}")

def handle_current_date():
    current_date = datetime.datetime.now().strftime("%B %d, %Y")
    status_var.set(f"📅 Date: {current_date}")


# --- Command Mapping Dictionary ---
command_map = {
    "start timer": handle_start_timer,
    "resume timer": handle_resume_timer,
    "set timer": handle_set_timer,
    "reset timer": handle_reset_timer,
    "stop timer": handle_stop_timer,
    "what time is it": handle_current_time,
    "what is today's date": handle_current_date,
}


# --- Background Voice Recognition Thread ---
def voice_listener_worker():
    r = sr.Recognizer()
    try:
        mic = sr.Microphone()
    except Exception:
        status_var.set("⚠️ Microphone error detected.")
        return

    while True:
        try:
            with mic as source:
                r.adjust_for_ambient_noise(source, duration=0.3)
                audio = r.listen(source, timeout=None, phrase_time_limit=5)

            text = r.recognize_google(audio).lower()
            print(f"Heard: {text}")

            # Global exit condition
            if "stop application" in text or "stop program" in text:
                status_var.set("Shutting down...")
                with timer_lock:
                    timer_running = False
                root.after(1000, root.destroy)
                break

            # Check matching voice triggers
            command_found = False
            for trigger, func in command_map.items():
                if trigger in text:
                    if func in [handle_set_timer, handle_start_timer, handle_reset_timer]:
                        func(text)
                    else:
                        func()
                    command_found = True
                    break  
            
            if not command_found and text.strip():
                status_var.set(f"Unrecognized: '{text}'")

        except sr.UnknownValueError:
            pass  
        except sr.RequestError:
            status_var.set("⚠️ Speech service connection error.")
        except Exception:
            pass


# Initialize GUI Canvas with starting time
draw_timer_ui(timer_seconds, total_duration)

# Start background listener thread for speech commands
listener_thread = threading.Thread(target=voice_listener_worker, daemon=True)
listener_thread.start()

# Start the Tkinter main event loop
root.mainloop()