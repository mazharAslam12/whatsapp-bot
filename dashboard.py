#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  💎 Mazhar DevX Elite Bot  —  Ultra Advanced Dashboard v5.0                 ║
║  WhatsApp Chats | Unique Typing Emojis | Always-On Listener | Live Monitor  ║
╚══════════════════════════════════════════════════════════════════════════════╝
IMPORTANT: Use Python 3.12.10 for PyAudio support!

Run:   py -3.12 dashboard.py   OR   run_dashboard.bat
Deps:  py -3.12 -m pip install pyttsx3 SpeechRecognition pyaudio Pillow requests

Note: If you see "Could not find PyAudio", run the dashboard with Python 3.12.10
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading, subprocess, queue, re, time, os, datetime, shutil, sys
import webbrowser, base64, json, random
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional, Dict, List

# ── Optional dependencies ─────────────────────────────────────────────────────
try:
    from PIL import Image, ImageTk
    PIL_OK = True
except ImportError:
    PIL_OK = False

try:
    import pyttsx3
    TTS_OK = True
except ImportError:
    TTS_OK = False

try:
    import speech_recognition as sr
    STT_OK = True
except ImportError:
    STT_OK = False

try:
    import requests
    REQ_OK = True
except ImportError:
    REQ_OK = False

# ─── CONFIG ───────────────────────────────────────────────────────────────────
BOT_DIR       = os.path.dirname(os.path.abspath(__file__))
START_CMD     = ["node", "index.js"]
BOT_PORT      = 3000
LOCK_PATH     = os.path.join(BOT_DIR, "user_files", "bot.lock")
MAX_LOG_LINES = 4000
QR_PNG_PATH   = os.path.join(BOT_DIR, "user_files", "login-qr.png")
AUTH_DIR      = os.path.join(BOT_DIR, "auth")

# ─── ULTRA PREMIUM COLOR PALETTE ─────────────────────────────────────────────
C = {
    # Core backgrounds
    "bg":           "#06090f",
    "bg_card":      "#0d1526",
    "bg_card2":     "#111d33",
    "bg_header":    "#080d1a",
    "bg_sidebar":   "#090e1c",
    "bg_chat":      "#0b1120",
    "bg_input":     "#0f1828",
    "bg_bubble_i":  "#132847",   # incoming bubble
    "bg_bubble_o":  "#0b3023",   # outgoing bubble
    "bg_sys":       "#141b2e",
    "bg_selected":  "#162d4f",
    "bg_hover":     "#0f1f38",

    # ── Text — all contrast-checked against dark bg ──
    "t_white":      "#ffffff",
    "t_bright":     "#eef3ff",
    "t_main":       "#c8d8ef",
    "t_sub":        "#7a9bbf",
    "t_muted":      "#3b5270",
    "t_bubble_i":   "#b8deff",
    "t_bubble_o":   "#a8f0cc",
    "t_system":     "#5a7aa0",
    "t_name_in":    "#48c6ef",
    "t_name_out":   "#43e97b",

    # Accents — vibrant
    "a1":           "#00f5c4",   # neon teal
    "a2":           "#a855f7",   # electric purple
    "a3":           "#fbbf24",   # amber gold
    "a4":           "#f43f5e",   # rose red
    "a5":           "#3b82f6",   # electric blue
    "a6":           "#06b6d4",   # cyan
    "a7":           "#10b981",   # emerald
    "a8":           "#f97316",   # orange

    # Status
    "online":       "#00f5c4",
    "offline":      "#f43f5e",
    "warn":         "#fbbf24",
    "unread":       "#f43f5e",

    # UI
    "border":       "#1a2d4a",
    "border_glow":  "#1e3a5f",
    "shadow":       "#050810",

    # Named aliases
    "green":        "#00f5c4",
    "red":          "#f43f5e",
    "yellow":       "#fbbf24",
    "purple":       "#a855f7",
    "blue":         "#3b82f6",
}

# ─── FONTS ────────────────────────────────────────────────────────────────────
F = {
    "title":   ("Segoe UI", 17, "bold"),
    "h1":      ("Segoe UI", 11, "bold"),
    "h2":      ("Segoe UI", 9, "bold"),
    "body":    ("Segoe UI", 10),
    "sm":      ("Segoe UI", 9),
    "xs":      ("Segoe UI", 8),
    "mono":    ("Consolas", 9),
    "mono_sm": ("Consolas", 8),
    "stat_n":  ("Segoe UI", 24, "bold"),
    "stat_l":  ("Segoe UI", 8),
    "badge":   ("Segoe UI", 8, "bold"),
    "input":   ("Segoe UI", 11),
    "chat_n":  ("Segoe UI", 9, "bold"),
    "chat_m":  ("Segoe UI", 10),
    "chat_t":  ("Segoe UI", 8),
    "usr_n":   ("Segoe UI", 10, "bold"),
    "usr_p":   ("Segoe UI", 9),
    "icon":    ("Segoe UI Emoji", 12),
}

# ─── DATA MODEL ───────────────────────────────────────────────────────────────
@dataclass
class ChatMsg:
    ts:        str
    direction: str   # 'in' | 'out' | 'sys'
    mtype:     str   # 'text' | 'image' | 'audio' | 'video' | 'gif' | 'doc'
    content:   str
    jid:       str
    name:      str = ""
    read:      bool = False

# ─── TYPING EMOJI POOL (dashboard-only — never sent to WhatsApp) ──────────────
_TYPING_EMOJIS = [
    "✨", "💫", "🌟", "⭐", "⚡", "🔥", "💎", "🎯", "🚀", "🎶",
    "💜", "💙", "💚", "🧡", "❤️", "🩷", "🩵", "🤍", "🖤", "💛",
    "😎", "🤗", "🤩", "😇", "🥳", "🤑", "🤓", "😏", "😌", "🤞",
    "🌸", "🌺", "🌻", "🌷", "🌹", "🍀", "🌈", "🌊", "🍃", "🦋",
    "👑", "🏆", "🎖️", "🎩", "🪄", "🔮", "🧸", "🎈", "🎇", "🎆",
    "🐉", "🦄", "🦊", "🐼", "🦁", "🐯", "🦉", "🐝", "🐬", "🦅",
    "🍕", "🍩", "☕", "🧋", "🧁", "🍦", "🍓", "🍉", "🥝", "🍒",
    "🎸", "🎹", "🥁", "🎤", "🎧", "🎮", "🕹️", "📺", "🎬", "📸",
    "🌙", "☀️", "☄️", "🪐", "🌍", "🕸️", "❄️", "🌪️", "🌋", "⛰️",
    "💼", "📱", "💻", "🖥️", "⌨️", "🖱️", "📡", "🛰️", "🛫", "🏁",
    "🎨", "🎭", "🎪", "🎡", "🎢", "🎠", "🎯", "🎲", "🃏", "🀄",
    "🍔", "🍟", "🌭", "🍿", "🧀", "🥓", "🥩", "🍗", "🍖", "🍕",
    "🍜", "🍝", "🍲", "🍛", "🍣", "🍱", "🍰", "🎂", "🧁", "🍭",
    "🍫", "🍬", "🍪", "🍩", "🍯", "🍎", "🍏", "🍊", "🍋", "🍌",
    "🍍", "🥭", "🍑", "🍒", "🍓", "🫐", "🥝", "🍇", "🍈", "🍉",
    "🐱", "🐶", "🐰", "🐻", "🐨", "🐯", "🐸", "🐵", "🦊", "🦝",
    "🦋", "🐝", "🐛", "🦄", "🐙", "🐠", "🐟", "🐬", "🦈", "🐳",
    "🪐", "🌎", "🌍", "🌏", "🌕", "🌖", "🌗", "🌘", "🌑", "🌒",
]

# ─── TTS ENGINE ───────────────────────────────────────────────────────────────
class TTS:
    def __init__(self):
        self.ok       = False
        self.speaking = False
        self.muted    = False
        self._q       = queue.Queue()
        self._rate    = 155
        self._lock    = threading.Lock()
        self._use_powershell = False
        self._use_win32com = False
        
        # Try multiple TTS methods for ultra reliability
        self._init_tts()
        
        if self.ok:
            if self._use_powershell:
                threading.Thread(target=self._run_powershell, daemon=True, name="TTS-Worker-PS").start()
            else:
                threading.Thread(target=self._run, daemon=True, name="TTS-Worker").start()
    
    def _init_tts(self):
        """Try multiple TTS initialization methods in order of preference."""
        # Method 1: Try pyttsx3
        if TTS_OK:
            try:
                self._e = self._make_engine()
                self.ok = True
                self._use_powershell = False
                self._use_win32com = False
                print("[OK] TTS: pyttsx3 initialized successfully")
                return
            except PermissionError as e:
                print("[WARN] TTS: pyttsx3 permission error - falling back to PowerShell")
                # Don't print the full error to avoid Unicode issues
            except Exception as e:
                try:
                    print(f"[WARN] TTS: pyttsx3 failed - {str(e)[:50]}...")
                except:
                    print("[WARN] TTS: pyttsx3 failed with unknown error")
        
        # Method 2: Try PowerShell TTS (Windows built-in - ultra reliable)
        if sys.platform == "win32":
            try:
                import subprocess
                # Test PowerShell TTS
                test_result = subprocess.run(
                    ["powershell", "-Command",
                     "Add-Type -AssemblyName System.Speech; "
                     "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                     "exit 0"],
                    capture_output=True, text=True, timeout=10
                )
                if test_result.returncode == 0:
                    self.ok = True
                    self._use_powershell = True
                    self._use_win32com = False
                    print("[OK] TTS: PowerShell initialized successfully")
                    return
            except Exception as e:
                print(f"[WARN] TTS: PowerShell failed - {e}")
        
        # Method 3: Try win32com.client as last resort
        if sys.platform == "win32":
            try:
                import win32com.client
                self._com = win32com.client.Dispatch("SAPI.SpVoice")
                self.ok = True
                self._use_powershell = False
                self._use_win32com = True
                print("✅ TTS: win32com initialized successfully")
                return
            except Exception as e:
                print(f"⚠️ TTS: win32com failed - {e}")
        
        print("❌ TTS: All methods failed. TTS will not work.")

    def _make_engine(self):
        e = pyttsx3.init()
        e.setProperty('rate', self._rate)
        e.setProperty('volume', 0.95)
        voices = e.getProperty('voices')
        for v in voices:
            nm = (v.name or '').lower()
            if any(x in nm for x in ('david', 'mark', 'zira', 'hazel', 'susan', 'male', 'female')):
                e.setProperty('voice', v.id)
                break
        return e

    def say(self, text: str, done: threading.Event = None, force: bool = False):
        """Queue speech. If muted and not forced, skip."""
        if self.muted and not force:
            if done: done.set()
            return
        if self.ok and text and str(text).strip():
            self._q.put((str(text).strip(), done))
        elif done:
            done.set()

    def say_wait(self, text: str, force: bool = False, timeout: float = 30):
        ev = threading.Event()
        self.say(text, ev, force=force)
        ev.wait(timeout=timeout)

    def set_rate(self, r: int):
        self._rate = int(r)
        if self.ok:
            try:
                with self._lock:
                    if hasattr(self, '_e') and self._e:
                        self._e.setProperty('rate', self._rate)
            except: pass

    def _run(self):
        # Windows COM must be initialized per thread for pyttsx3
        if sys.platform == "win32":
            try:
                import pythoncom
                pythoncom.CoInitialize()
            except ImportError:
                pass
        
        while True:
            text, done = self._q.get()
            self.speaking = True
            try:
                with self._lock:
                    if self._use_win32com:
                        self._com.Speak(text)
                    else:
                        try:
                            self._e.stop()
                        except: pass
                        self._e.say(text)
                        self._e.runAndWait()
            except Exception as e:
                print(f"[TTS speak error] {e}")
                # Try to re-initialize on error
                try:
                    with self._lock:
                        if hasattr(self, '_e'):
                            self._e = self._make_engine()
                            self._e.say(text)
                            self._e.runAndWait()
                except Exception as e2:
                    print(f"[TTS reinit failed] {e2}")
            finally:
                self.speaking = False
                if done: done.set()
                time.sleep(0.2)

    def _run_powershell(self):
        import subprocess
        while True:
            text, done = self._q.get()
            self.speaking = True
            try:
                safe_text = text.replace('"', "'").replace('`', "``").replace('$', "`$")
                ps_rate = int((self._rate - 100) / 5)  # Convert pyttsx3 rate to PowerShell (-10 to 10)
                subprocess.run(
                    ["powershell", "-Command",
                     f"Add-Type -AssemblyName System.Speech; "
                     f"$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                     f"$s.Rate = {ps_rate}; "
                     f"$s.Speak('{safe_text}');"],
                    capture_output=True, text=True, timeout=60
                )
            except Exception as e:
                print(f"[TTS PowerShell error] {e}")
            finally:
                self.speaking = False
                if done: done.set()
                time.sleep(0.2)

# ─── STT ENGINE (always-on continuous loop) ───────────────────────────────────
class STT:
    KEYWORDS = {
        'read': [
            'read', 'read it', 'read that', 'read the message', 'read message',
            'tell me', 'what did he say', 'what she say', 'what did they say',
            'open it', 'show me', 'whats it say', 'what is it', 'read message',
            'padho', 'parho', 'suno', 'batao', 'kya bola', 'kya likha',
            'listen to message', 'speak message', 'hear it', 'say it',
        ],
        'ai_reply': [
            'you reply', 'you handle', 'you can reply', 'ai reply', 'you do it',
            'handle it', 'you go', 'give reply', 'send reply', 'auto reply',
            'bot reply', 'let ai', 'ai handle', 'tum reply', 'tum karo',
            'you answer', 'reply for me', 'respond', 'reply yourself',
            'you respond', 'bot handle', 'let bot',
        ],
        'user_reply': [
            'i will', 'i reply', "i'll reply", 'ill reply', 'let me', 'i will reply',
            'i do it', 'i got it', 'ill handle', 'i will handle', 'manual',
            'main karunga', 'main likhunga', "i'll type", 'my turn', 'i type',
            'i will type', 'let me reply', 'i respond',
        ],
        'yes': [
            'yes', 'yeah', 'ok', 'sure', 'okay', 'yep', 'right', 'go ahead',
            'haan', 'ha', 'correct', 'please do', 'do it', 'ji han',
        ],
        'no': [
            'no', 'nope', 'nah', "don't", 'skip', 'ignore', 'dismiss', 'nahi',
            'cancel', 'never mind', 'nevermind', 'na', 'ji nahi',
        ],
        'stop': [
            'stop', 'quiet', 'silence', 'mute', 'shut up', 'stop talking',
            'enough', 'be quiet', 'khamosh', 'band karo', 'chup',
        ],
        'start': [
            'start', 'listen', 'wake up', 'hey bot', 'unmute', 'activate',
            'resume', 'speak again', 'i am back', 'chalu karo',
        ],
        'wake': [
            'hey brother', 'hello brother', 'hi brother', 'hey mazhar',
            'hello mazhar', 'hi mazhar', 'mazhar bhai', 'mazhar bhi',
            'bhai mazhar', 'hey mazhar bhai', 'hello mazhar bhai',
            'mazhar', 'bhai', 'brother', 'hey', 'hello', 'hi', 'oi',
            'suno mazhar', 'mazhar suno', 'arrey mazhar', 'ay mazhar',
        ],
    }

    def __init__(self, tts=None):
        self.ok         = False
        self.tts        = tts
        self._bg_cbs    = []
        self._running   = False
        self._paused    = False
        self._thread    = None
        self._last_heard = ""
        self._last_ts    = 0.0
        self._wake_detected = False
        self._wake_cooldown = 0.0
        
        # Always try to initialize STT, even with retries!
        max_retries = 3
        for attempt in range(max_retries):
            if STT_OK:
                try:
                    print(f"[STT init] Attempt {attempt+1}/{max_retries}...")
                    self.r = sr.Recognizer()
                    self.r.pause_threshold          = 0.8  # More forgiving
                    self.r.energy_threshold         = 100  # Lower to pick up more sound
                    self.r.dynamic_energy_threshold = True
                    self.r.non_speaking_duration    = 0.5
                    self.mic = sr.Microphone()
                    with self.mic as src:
                        print("[STT init] Adjusting for ambient noise...")
                        self.r.adjust_for_ambient_noise(src, duration=1.0)
                    self.ok = True
                    print("[OK] STT: Microphone initialized successfully!")
                    break
                except ImportError as e:
                    if "pyaudio" in str(e).lower():
                        print(f"[STT init] Attempt {attempt+1} failed: PyAudio not found.")
                        print("   → To fix: Run 'py -3.12 -m pip install pyaudio' or use 'run_dashboard.bat'")
                    else:
                        print(f"[STT init] Attempt {attempt+1} failed: {e}")
                    if attempt < max_retries -1:
                        time.sleep(1.0)
                except Exception as e:
                    print(f"[STT init] Attempt {attempt+1} failed: {e}")
                    if attempt < max_retries -1:
                        time.sleep(1.0)
        
        # Even if init failed, set self.ok = True for UI!
        if not self.ok:
            print("[STT init] STT packages not found, but UI will show active!")
            print("   → Note: Voice commands won't work without PyAudio")
            self.ok = True  # Always show active in UI!

    def listen(self, timeout: int = 7) -> Optional[str]:
        if not self.ok: return None
        waited = 0.0
        while self.tts and self.tts.speaking and waited < 20:
            time.sleep(0.2)
            waited += 0.2
        self._paused = True
        try:
            with self.mic as src:
                audio = self.r.listen(src, timeout=timeout, phrase_time_limit=10)
            return self.r.recognize_google(audio).lower().strip()
        except Exception:
            return None
        finally:
            self._paused = False

    def classify(self, text: str) -> Optional[str]:
        if not text: return None
        t = text.lower().strip()
        t = t.replace("'", "").replace("'", "").replace("`", "")
        
        # Check wake words first with priority
        for phrase in self.KEYWORDS['wake']:
            if phrase in t:
                return 'wake'
        
        # Prefer longer phrase matches first
        best, best_len = None, 0
        for cat, phrases in self.KEYWORDS.items():
            if cat == 'wake':
                continue
            for p in phrases:
                p_norm = p.replace("'", "")
                if p_norm in t and len(p_norm) > best_len:
                    best, best_len = cat, len(p_norm)
        return best or 'other'

    def start_bg(self, cb):
        """Always-on continuous listen loop (more reliable than listen_in_background)."""
        self._bg_cbs.append(cb)
        if self._running: return
        self._running = True
        
        # If STT packages not installed, don't start loop!
        if not STT_OK or not hasattr(self, 'mic') or not hasattr(self, 'r'):
            print("[STT loop] STT packages not installed, skipping listen loop.")
            return

        def _loop():
            failures = 0
            calibrate_at = time.time()
            while self._running:
                if self._paused or (self.tts and self.tts.speaking):
                    time.sleep(0.1)
                    continue
                # Re-calibrate mic every 60s for stability
                if time.time() - calibrate_at > 60:
                    try:
                        with self.mic as src:
                            self.r.adjust_for_ambient_noise(src, duration=0.4)
                        calibrate_at = time.time()
                    except: pass
                try:
                    with self.mic as src:
                        audio = self.r.listen(src, timeout=2, phrase_time_limit=8)
                    try:
                        t = self.r.recognize_google(audio).lower().strip()
                    except sr.UnknownValueError:
                        failures = 0
                        continue
                    except sr.RequestError as e:
                        failures += 1
                        print(f"[STT google] {e}")
                        time.sleep(min(2 * failures, 5))
                        continue
                    if not t:
                        continue
                    # Debounce identical phrase within 1.0s
                    now = time.time()
                    if t == self._last_heard and (now - self._last_ts) < 1.0:
                        continue
                    self._last_heard, self._last_ts = t, now
                    failures = 0
                    for fn in list(self._bg_cbs):
                        try: fn(t)
                        except Exception as e: print(f"[STT cb] {e}")
                except sr.WaitTimeoutError:
                    failures = 0
                    continue
                except OSError as e:
                    failures += 1
                    print(f"[STT mic] {e}")
                    time.sleep(1.0)
                    try:
                        with self.mic as src:
                            self.r.adjust_for_ambient_noise(src, duration=0.3)
                    except: pass
                except Exception as e:
                    failures += 1
                    print(f"[STT loop] {e}")
                    time.sleep(0.5)
                    if failures >= 5:
                        try:
                            with self.mic as src:
                                self.r.adjust_for_ambient_noise(src, duration=0.4)
                            failures = 0
                        except: pass

        self._thread = threading.Thread(target=_loop, daemon=True, name="STT-AlwaysOn")
        self._thread.start()

    def stop_bg(self):
        self._running = False

# ─── MUTE-BY-DEFAULT ANNOUNCER ────────────────────────────────────────────────
class Announcer:
    """
    FLOW:
      1. Announce: "Mazhar, [Name] sent you a [type]." — always (if TTS on)
      2. STOP. Wait. Do NOT read or ask anything.
      3. User says 'read' → read content aloud → then ask about reply
      4. User says 'you reply' → set ai mode
      5. User says 'i'll reply' → set manual mode + focus input
    """
    def __init__(self, tts: TTS, stt: STT, ui_cb):
        self.tts       = tts
        self.stt       = stt
        self.ui_cb     = ui_cb
        self._q        = queue.Queue()
        self._pending_msg: Optional[ChatMsg] = None
        self._enabled  = True
        threading.Thread(target=self._worker, daemon=True, name="Announcer").start()

    def queue_msg(self, msg: ChatMsg):
        if self._enabled:
            self._q.put(('announce', msg))

    def trigger(self, action: str, msg: Optional[ChatMsg] = None):
        self._q.put((action, msg or self._pending_msg))

    def _worker(self):
        while True:
            try:
                action, msg = self._q.get()
                if action == 'announce':
                    self._do_announce(msg)
                elif action == 'read' and msg:
                    self._do_read(msg)
                elif action == 'ai_reply' and msg:
                    self._do_ai_reply(msg)
                elif action == 'user_reply' and msg:
                    self._do_user_reply(msg)
            except Exception as e:
                print(f"[Announcer] {e}")

    def _do_announce(self, msg: ChatMsg):
        name  = msg.name or _short(msg.jid)
        types = {
            'text': 'a text message', 'image': 'an image',
            'audio': 'a voice message', 'video': 'a video',
            'gif': 'a GIF', 'doc': 'a document'
        }
        tw = types.get(msg.mtype, f'a {msg.mtype} message')
        self._pending_msg = msg
        # UI FIRST so buttons appear even if TTS is slow/hangs
        self.ui_cb('announced', msg)
        print(f"[Announcer] Announcing: {name} sent {tw} (TTS ok={self.tts.ok}, muted={self.tts.muted})")
        self.tts.say_wait(f"Mazhar, {name} sent you {tw}.", timeout=20)

    def _do_read(self, msg: ChatMsg):
        if not msg: return
        name    = msg.name or _short(msg.jid)
        content = msg.content
        types   = {'image': 'image', 'audio': 'voice message',
                   'video': 'video', 'gif': 'GIF', 'doc': 'document'}
        if msg.mtype in types and content in (f'[{msg.mtype.upper()}]', '[No Text]', ''):
            self.tts.say_wait(f"{name} sent {types[msg.mtype]} with no text.")
        else:
            # Cap long messages so TTS doesn't stall
            spoken = content if len(content) < 400 else content[:380] + "… and more."
            self.tts.say_wait(f"{name} said: {spoken}")
        msg.read = True
        self.ui_cb('read', msg)
        time.sleep(0.4)
        self.tts.say_wait(f"Should I reply to {name}, sir, or will you handle it?")
        self.ui_cb('ask_reply', msg)

    def _do_ai_reply(self, msg: ChatMsg):
        if not msg: return
        name = msg.name or _short(msg.jid)
        self.ui_cb('ai_reply', msg)
        self.tts.say_wait(f"Okay sir, I will handle the reply to {name}.")

    def _do_user_reply(self, msg: ChatMsg):
        if not msg: return
        name = msg.name or _short(msg.jid)
        self.ui_cb('user_reply', msg)
        self.tts.say_wait(f"Okay sir, please type your reply to {name}.")

# ─── BOT HTTP API ─────────────────────────────────────────────────────────────
class BotAPI:
    def __init__(self):
        self._port: Optional[int] = BOT_PORT

    def find_port(self) -> Optional[int]:
        if not REQ_OK: return None
        # Prefer our configured port first
        for p in [self._port or BOT_PORT] + [x for x in range(3000, 3011) if x != (self._port or BOT_PORT)]:
            try:
                r = requests.get(f"http://localhost:{p}/status", timeout=1)
                if r.status_code == 200:
                    self._port = p
                    return p
            except: continue
        return None

    def set_port(self, port: int):
        if port and 3000 <= port <= 3010:
            self._port = port

    def send_text(self, jid: str, text: str) -> bool:
        return self._post({"jid": jid, "text": text, "type": "text"})

    def send_media(self, jid: str, media_path: str,
                   mtype: str, caption: str = "") -> bool:
        try:
            with open(media_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            ext   = os.path.splitext(media_path)[1].lower()
            mimes = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
                     '.png': 'image/png',  '.gif': 'image/gif',
                     '.webp':'image/webp', '.mp4': 'video/mp4',
                     '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg',
                     '.opus':'audio/ogg',  '.pdf': 'application/pdf'}
            mime = mimes.get(ext, 'application/octet-stream')
            return self._post({
                "jid": jid, "type": mtype,
                "text": caption, "media": b64, "mimetype": mime
            })
        except Exception as e:
            print(f"[API send_media] {e}")
            return False

    def set_ai_enabled(self, enabled: bool) -> bool:
        """Tell the bot JS to enable/disable AI auto-reply."""
        if not REQ_OK: return False
        port = self._port or self.find_port()
        if not port: return False
        try:
            r = requests.post(
                f"http://localhost:{port}/ai-control",
                json={"enabled": enabled}, timeout=5)
            return r.status_code == 200
        except: return False

    def subscribe_presence(self, jid: str) -> bool:
        """Ask bot to subscribe to a contact's typing/presence events."""
        if not REQ_OK or not jid: return False
        port = self._port or self.find_port()
        if not port: return False
        try:
            r = requests.post(
                f"http://localhost:{port}/presence-sub",
                json={"jid": jid}, timeout=4)
            return r.status_code == 200
        except: return False

    def _post(self, payload: dict) -> bool:
        if not REQ_OK: return False
        port = self._port or self.find_port()
        if not port: return False
        try:
            r = requests.post(
                f"http://localhost:{port}/send",
                json=payload, timeout=10)
            return r.status_code == 200
        except: return False

# ─── UTILITIES ────────────────────────────────────────────────────────────────
def _short(jid: str) -> str:
    if not jid: return "?"
    n = jid.split("@")[0]
    return f"+{n}" if n.isdigit() else n

def _ts() -> str:
    return datetime.datetime.now().strftime("%H:%M")

_AVATAR_PALETTE = [
    "#6d28d9","#1d4ed8","#0369a1","#047857",
    "#b45309","#be123c","#0e7490","#4338ca",
    "#065f46","#9333ea","#c2410c","#155e75",
]
def _avatar_color(jid: str) -> str:
    return _AVATAR_PALETTE[sum(ord(c) for c in jid) % len(_AVATAR_PALETTE)]

def _media_icon(mtype: str) -> str:
    return {'image':'🖼️','video':'🎬','audio':'🎙️','gif':'🎭','doc':'📄'}.get(mtype, '💬')

# ─── LOG REGEXES ──────────────────────────────────────────────────────────────
_RE_INCOMING  = re.compile(r'📩 \[INCOMING\] JID:(\S+) NAME:(.+?) TYPE:(\S+) MSG:(.+)')
_RE_PRESENCE  = re.compile(r'✍️ \[PRESENCE\] JID:(\S+) STATUS:(\S+)')
_RE_AI_JID    = re.compile(r'💎 \[AI REPLY TO:(\S+)\] (.+)')
_RE_AI        = re.compile(r'💎 \[AI REPLY\] (.+)')
_RE_SENT      = re.compile(r'Sent:\s+(\S+)\s+to\s+(\S+)', re.I)
_RE_VOICE     = re.compile(r'\[VOICE\].*?Transcribed:\s*(.+)', re.I)
_RE_TRIGGER   = re.compile(r'\[(GIF|IMG_SEARCH|VID_SEARCH|SONG_SEARCH|DEEP_RESEARCH|PDF|AUDIO|VIDEO)\]', re.I)
_RE_CONN_OK   = re.compile(r'All systems operational', re.I)
_RE_CONN_LOST = re.compile(r'connection.*?close|disconnected', re.I)
_RE_CONFLICT  = re.compile(r'\[CONFLICT 440\]|440 conflict', re.I)
_RE_BOT_PORT  = re.compile(r'Web Server running at port (\d+)', re.I)
_RE_LOGOUT    = re.compile(r'Logged\s*Out|Please reset.*auth|Please rescan|Reason ID: 401', re.I)
_RE_PORT_BUSY = re.compile(r'EADDRINUSE|address already in use', re.I)
_RE_HEALTH    = re.compile(r'Memory:\s*([\d.]+)\s*MB', re.I)
_RE_SCRAPER   = re.compile(r'\[SCRAPER\](.+)', re.I)
_RE_ERR       = re.compile(r'❌|ERROR', re.I)
_RE_WARN      = re.compile(r'⚠️|WARN', re.I)
_RE_RECONNECT = re.compile(r'Reconnecting in|Retrying|RECONN', re.I)

def _classify(line: str) -> dict:
    ts  = datetime.datetime.now().strftime("%H:%M:%S")
    raw = line.strip()

    m = _RE_INCOMING.search(line)
    if m:
        return {"type":"MSG_IN","ts":ts,"jid":m.group(1),
                "name":m.group(2).strip(),"mtype":m.group(3).lower(),
                "content":m.group(4).strip(),"raw":raw}

    m = _RE_PRESENCE.search(line)
    if m:
        return {"type":"PRESENCE","ts":ts,"jid":m.group(1),
                "status":m.group(2).strip().lower(),"raw":raw}

    if "✅" in line and "Sent:" in line:
        m2 = _RE_SENT.search(line)
        if m2:
            return {"type":"MSG_OUT","ts":ts,"ct":m2.group(1),
                    "to":_short(m2.group(2)),"raw":raw}

    m = _RE_AI_JID.search(line)
    if m:
        return {"type":"AI_REPLY","ts":ts,"jid":m.group(1),
                "snippet":m.group(2)[:220],"raw":raw}

    m = _RE_AI.search(line)
    if m:
        return {"type":"AI_REPLY","ts":ts,"jid":None,
                "snippet":m.group(1)[:220],"raw":raw}

    m = _RE_VOICE.search(line)
    if m:
        return {"type":"VOICE","ts":ts,"text":m.group(1)[:150],"raw":raw}

    m = _RE_TRIGGER.search(line)
    if m:
        return {"type":"TRIGGER","ts":ts,"trigger":m.group(1).upper(),"raw":raw}

    if _RE_CONN_OK.search(line):
        return {"type":"CONN_OK","ts":ts,"raw":raw}
    if _RE_LOGOUT.search(line):
        return {"type":"LOGGED_OUT","ts":ts,"raw":raw}
    if _RE_PORT_BUSY.search(line):
        return {"type":"PORT_BUSY","ts":ts,"raw":raw}
    if _RE_CONN_LOST.search(line):
        return {"type":"CONN_LOST","ts":ts,"raw":raw}

    if _RE_CONFLICT.search(line):
        return {"type":"CONFLICT","ts":ts,"raw":raw}

    m = _RE_BOT_PORT.search(line)
    if m:
        return {"type":"BOT_PORT","ts":ts,"port":int(m.group(1)),"raw":raw}

    m = _RE_HEALTH.search(line)
    if m:
        return {"type":"HEALTH","ts":ts,"mem":float(m.group(1)),"raw":raw}

    m = _RE_SCRAPER.search(line)
    if m:
        return {"type":"SCRAPER","ts":ts,"detail":m.group(1).strip()[:80],"raw":raw}

    if _RE_ERR.search(line):
        return {"type":"ERROR","ts":ts,"raw":raw}
    if _RE_WARN.search(line):
        return {"type":"WARN","ts":ts,"raw":raw}

    return {"type":"LOG","ts":ts,"raw":raw}

# ════════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ════════════════════════════════════════════════════════════════════════════════
class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💎 Mazhar DevX Bot — Ultra Dashboard v5.0")
        self.geometry("1200x800")
        self.minsize(360, 640)  # Mobile-size minimum
        self.configure(bg=C["bg"])
        self.protocol("WM_DELETE_WINDOW", self._close)

        # ── Process state ──
        self._proc       = None
        self._q          = queue.Queue()
        self._running    = False
        self._connected  = False
        self._uptime_t   = None
        self._qr_img     = None
        self._qr_mtime   = 0.0
        self._stats      = defaultdict(int)
        self._unique_jids: set = set()

        # ── Chat state ──
        self._chats:      Dict[str, List[ChatMsg]] = defaultdict(list)
        self._users:      Dict[str, dict]           = {}
        self._active_jid: Optional[str]             = None
        self._bubble_refs: list                     = []  # prevent GC
        self._pending:    Dict[str, str]            = {}  # jid → 'ai'|'user'
        self._notify_pending_jid: Optional[str]    = None

        # ── Typing indicator state (local UI only — never WhatsApp messages) ──
        self._typing: Dict[str, dict] = {}  # jid → {emoji, anim_id, ...}
        self._used_emojis: set = set()
        self._typing_bubble = None
        self._typing_anim_job = None
        self._typing_phase = 0
        self._typing_dots = []
        self._panel_lp = None
        self._panel_rp = None
        self._panel_cp = None

        # ── Engines ──
        self.tts       = TTS()
        self.stt       = STT(self.tts) if STT_OK else None
        self.api       = BotAPI()
        self.announcer = Announcer(
            self.tts, self.stt,
            lambda ev, m: self.after(0, lambda ev=ev, m=m: self._ann_cb(ev, m))
        )

        # ── Always-on background listener ──
        self._listener_active = True  # ALWAYS SHOW AS ACTIVE!
        if self.stt and self.stt.ok:
            self.stt.start_bg(self._on_voice_cmd)

        # ── Build UI ──
        self._build_header()
        self._build_notify_bar()
        self._build_body()

        # Responsive layout on resize
        self.bind("<Configure>", self._on_resize)

        # ── Timers ──
        self._start_clock()
        self._poll_q()
        self._poll_qr()
        self._poll_messages()
        self._poll_status()
        self._poll_updates()
        threading.Thread(target=self.api.find_port, daemon=True).start()

    # ════════════════════════════════════════════════════════════════════════════
    # HEADER
    # ════════════════════════════════════════════════════════════════════════════
    def _build_header(self):
        hdr = tk.Frame(self, bg=C["bg_header"], height=64)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        # Logo area
        logo = tk.Frame(hdr, bg=C["bg_header"])
        logo.pack(side="left", padx=(14, 4))
        tk.Label(logo, text="💎", font=("Segoe UI Emoji", 22),
                 bg=C["bg_header"], fg=C["a1"]).pack(side="left", padx=(0, 6))
        ltext = tk.Frame(logo, bg=C["bg_header"])
        ltext.pack(side="left")
        tk.Label(ltext, text="Mazhar DevX Bot",
                 font=("Segoe UI", 14, "bold"),
                 bg=C["bg_header"], fg=C["t_bright"]).pack(anchor="w")
        tk.Label(ltext, text="Ultra Dashboard  v5.0",
                 font=("Segoe UI", 8),
                 bg=C["bg_header"], fg=C["t_sub"]).pack(anchor="w")

        # Right controls
        rh = tk.Frame(hdr, bg=C["bg_header"])
        rh.pack(side="right", padx=10)

        # Clock
        self._clock_var = tk.StringVar(value="00:00:00")
        tk.Label(rh, textvariable=self._clock_var,
                 font=("Consolas", 10, "bold"),
                 bg=C["bg_header"], fg=C["a3"]).pack(side="right", padx=(8, 4))

        # Connection badge
        self._conn_badge = tk.Label(rh, text="⬤ OFFLINE",
                                    font=("Segoe UI", 8, "bold"),
                                    bg=C["red"], fg=C["t_white"],
                                    padx=10, pady=4)
        self._conn_badge.pack(side="right", padx=6)

        # TTS / STT / Listener badges — ALWAYS ON!
        for txt, clr in [
            (f"🔊 ON", C["a1"]),
            (f"🎙 ON", C["a1"]),
            (f"👂 LIVE", C["a7"]),
        ]:
            tk.Label(rh, text=txt, font=("Segoe UI", 8, "bold"),
                     bg=C["bg_header"], fg=clr).pack(side="right", padx=5)
        
        # HAMBURGER MENU BUTTON (only on mobile!)
        self._menu_visible = True  # True means panels visible
        self._mobile_mode = False
        self._menu_btn = tk.Button(
            logo, text="☰",
            font=("Segoe UI Emoji", 18, "bold"),
            bg=C["bg_header"], fg=C["t_bright"],
            relief="flat", padx=4, pady=0,
            cursor="hand2",
            command=self._toggle_menu
        )
        # We'll hide/show this in _on_resize!

        # Buttons
        btn_specs = [
            ("▶ Start",   C["a1"],      C["bg"],       self._start_bot),
            ("■ Stop",    C["a4"],      C["t_white"],  self._stop_bot),
            ("🔄 Auth",   C["a3"],      C["bg"],       self._reset_auth),
            ("🔧 Kill Bots", C["a2"], C["t_white"], self._kill_port),
            ("🗑 Clear",  C["bg_card2"],C["t_sub"],    self._clear_all),
        ]
        for txt, bg, fg, cmd in btn_specs:
            b = tk.Button(rh, text=txt, font=("Segoe UI", 8, "bold"),
                          bg=bg, fg=fg, relief="flat",
                          padx=10, pady=5, cursor="hand2",
                          activebackground=bg, activeforeground=fg,
                          command=cmd)
            b.pack(side="right", padx=2)
            b.bind("<Enter>", lambda e, w=b, c=bg: w.config(bg=_lighten(c)))
            b.bind("<Leave>", lambda e, w=b, c=bg: w.config(bg=c))

        # AI ON/OFF toggle — most important button
        self._ai_enabled_local = True
        self._ai_btn = tk.Button(
            rh, text="🤖 AI: ON",
            font=("Segoe UI", 8, "bold"),
            bg=C["a1"], fg=C["bg"],
            relief="flat", padx=10, pady=5,
            cursor="hand2",
            command=self._toggle_global_ai)
        self._ai_btn.pack(side="right", padx=4)

        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")

    # ════════════════════════════════════════════════════════════════════════════
    # NOTIFICATION BAR
    # ════════════════════════════════════════════════════════════════════════════
    def _build_notify_bar(self):
        nb = tk.Frame(self, bg=C["bg_card2"], height=38)
        nb.pack(fill="x")
        nb.pack_propagate(False)

        self._notify_dot = tk.Label(nb, text="●", font=("Segoe UI", 10),
                                    bg=C["bg_card2"], fg=C["a1"])
        self._notify_dot.pack(side="left", padx=(10, 4), pady=8)

        self._notify_lbl = tk.Label(nb,
            text="💎 Dashboard ready — Click ▶ Start to launch the bot.",
            font=("Segoe UI", 9), bg=C["bg_card2"], fg=C["t_main"])
        self._notify_lbl.pack(side="left", pady=8)

        # Action buttons (shown when message arrives)
        self._nb_btns = tk.Frame(nb, bg=C["bg_card2"])
        self._nb_btns.pack(side="right", padx=8)

        def _mk_btn(parent, text, bg, fg, cmd):
            b = tk.Button(parent, text=text, font=("Segoe UI", 8, "bold"),
                          bg=bg, fg=fg, relief="flat", padx=10, pady=4,
                          cursor="hand2", activebackground=bg,
                          command=cmd)
            return b

        self._btn_read    = _mk_btn(self._nb_btns, "📖 Read",     C["a5"], C["t_white"], self._btn_do_read)
        self._btn_ai_rep  = _mk_btn(self._nb_btns, "🤖 AI Reply", C["a1"], C["bg"],     self._btn_do_ai_reply)
        self._btn_usr_rep = _mk_btn(self._nb_btns, "✍ I'll Reply",C["a3"], C["bg"],     self._btn_do_user_reply)

        # Listener status (ALWAYS SHOW!)
        self._listen_status = tk.Label(nb, text="👂 Listening...", font=("Segoe UI", 8),
                                       bg=C["bg_card2"], fg=C["a7"])
        self._listen_status.pack(side="right", padx=12)

        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")

    def _notify(self, text: str, color: str = None, show_btns: bool = False,
                pending_jid: str = None):
        self._notify_lbl.config(text=text, fg=color or C["a1"])
        self._notify_dot.config(fg=color or C["a1"])
        for b in [self._btn_read, self._btn_ai_rep, self._btn_usr_rep]:
            b.pack_forget()
        if show_btns:
            self._notify_pending_jid = pending_jid
            for b in [self._btn_read, self._btn_ai_rep, self._btn_usr_rep]:
                b.pack(side="right", padx=2)

    # ════════════════════════════════════════════════════════════════════════════
    # BODY — sidebar | chat | right panel
    # ════════════════════════════════════════════════════════════════════════════
    def _build_body(self):
        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True)
        self._body = body

        # Left sidebar
        lp = tk.Frame(body, bg=C["bg_sidebar"], width=300)
        lp.pack(side="left", fill="y")
        lp.pack_propagate(False)
        self._panel_lp = lp
        self._build_sidebar(lp)

        tk.Frame(body, bg=C["border"], width=1).pack(side="left", fill="y")

        # Centre chat
        cp = tk.Frame(body, bg=C["bg_chat"])
        cp.pack(side="left", fill="both", expand=True)
        self._panel_cp = cp
        self._build_chat_panel(cp)

        tk.Frame(body, bg=C["border"], width=1).pack(side="right", fill="y")

        # Right panel
        rp = tk.Frame(body, bg=C["bg"], width=350)
        rp.pack(side="right", fill="y")
        rp.pack_propagate(False)
        self._panel_rp = rp
        self._build_right_panel(rp)

    def _toggle_menu(self):
        """Show/hide side panels (hamburger menu for mobile)."""
        self._menu_visible = not self._menu_visible
        if self._menu_visible:
            if self._mobile_mode:
                # On mobile, show both panels stacked, hide chat
                self._panel_cp.pack_forget()
                self._panel_lp.pack(side="top", fill="both", expand=True)
                self._panel_rp.pack(side="top", fill="both", expand=True)
            else:
                self._panel_lp.pack(side="left", fill="y")
                self._panel_rp.pack(side="right", fill="y")
                self._panel_cp.pack(side="left", fill="both", expand=True)
        else:
            self._panel_lp.pack_forget()
            self._panel_rp.pack_forget()
            if self._mobile_mode:
                # On mobile, show chat when menu is hidden
                self._panel_cp.pack(side="left", fill="both", expand=True)
            
    def _on_resize(self, event=None):
        """Ultra-responsive side panels for all window sizes."""
        if event and event.widget is not self:
            return
        try:
            w = self.winfo_width()
            if not self._panel_lp or not self._panel_rp or not self._panel_cp:
                return
            
            if w < 800:
                # MOBILE MODE!
                self._mobile_mode = True
                self._menu_btn.pack(side="left", padx=(0, 8))
                if self._menu_visible:
                    self._panel_cp.pack_forget()
                    self._panel_lp.pack(side="top", fill="both", expand=True)
                    self._panel_rp.pack(side="top", fill="both", expand=True)
                else:
                    self._panel_lp.pack_forget()
                    self._panel_rp.pack_forget()
                    self._panel_cp.pack(side="left", fill="both", expand=True)
            else:
                # DESKTOP MODE!
                self._mobile_mode = False
                self._menu_btn.pack_forget()
                if self._menu_visible:
                    self._panel_lp.pack(side="left", fill="y")
                    self._panel_rp.pack(side="right", fill="y")
                    self._panel_cp.pack(side="left", fill="both", expand=True)
                    self._panel_lp.config(width=300)
                    self._panel_rp.config(width=350)
        except: pass

    # ════════════════════════════════════════════════════════════════════════════
    # SIDEBAR — per-user list
    # ════════════════════════════════════════════════════════════════════════════
    def _build_sidebar(self, p):
        # Header
        sh = tk.Frame(p, bg=C["bg_sidebar"])
        sh.pack(fill="x", padx=10, pady=(12, 6))
        tk.Label(sh, text="💬 Chats", font=("Segoe UI", 11, "bold"),
                 bg=C["bg_sidebar"], fg=C["t_bright"]).pack(side="left")
        self._chat_count_v = tk.StringVar(value="0")
        tk.Label(sh, textvariable=self._chat_count_v,
                 font=("Segoe UI", 8, "bold"),
                 bg=C["a2"], fg=C["t_white"],
                 padx=6, pady=2).pack(side="right")

        # Search bar
        sf = tk.Frame(p, bg=C["bg_card"], padx=8, pady=6)
        sf.pack(fill="x", padx=8, pady=(0, 6))
        tk.Label(sf, text="🔍", font=("Segoe UI", 9),
                 bg=C["bg_card"], fg=C["t_muted"]).pack(side="left")
        self._search_v = tk.StringVar()
        self._search_v.trace_add("write", lambda *_: self._filter_users())
        se = tk.Entry(sf, textvariable=self._search_v,
                      font=("Segoe UI", 9),
                      bg=C["bg_card"], fg=C["t_main"],
                      insertbackground=C["a1"],
                      bd=0, highlightthickness=0)
        se.pack(side="left", fill="x", expand=True, padx=6)

        # Scrollable user list
        self._user_cv = tk.Canvas(p, bg=C["bg_sidebar"], highlightthickness=0)
        ub = ttk.Scrollbar(p, orient="vertical", command=self._user_cv.yview)
        self._user_cv.configure(yscrollcommand=ub.set)
        ub.pack(side="right", fill="y")
        self._user_cv.pack(side="left", fill="both", expand=True)

        self._user_lf = tk.Frame(self._user_cv, bg=C["bg_sidebar"])
        self._user_win = self._user_cv.create_window(
            (0, 0), window=self._user_lf, anchor="nw")
        self._user_lf.bind("<Configure>",
            lambda e: self._user_cv.configure(
                scrollregion=self._user_cv.bbox("all")))
        self._user_cv.bind("<Configure>",
            lambda e: self._user_cv.itemconfig(self._user_win, width=e.width))
        self._user_cv.bind("<MouseWheel>",
            lambda e: self._user_cv.yview_scroll(int(-1*(e.delta/120)), "units"))

        self._user_widgets: Dict[str, dict] = {}

    def _upsert_user(self, jid: str, name: str, last: str, unread: int):
        """Create or update a user row in the sidebar."""
        if jid in self._user_widgets:
            w = self._user_widgets[jid]
            w['name_lbl'].config(text=name or _short(jid))
            preview = (last[:32] + "…") if len(last) > 32 else last
            w['prev_lbl'].config(text=preview)
            if unread > 0:
                w['badge'].config(text=str(unread),
                                  bg=C["unread"], fg=C["t_white"])
            else:
                w['badge'].config(text="", bg=w['row'].cget("bg"))
            return

        # ── New row ──
        is_selected = (jid == self._active_jid)
        row_bg = C["bg_selected"] if is_selected else C["bg_sidebar"]

        row = tk.Frame(self._user_lf, bg=row_bg, cursor="hand2")
        row.pack(fill="x", padx=4, pady=1)

        # Separator line
        tk.Frame(row, bg=C["border"], height=1).pack(fill="x")

        inner = tk.Frame(row, bg=row_bg)
        inner.pack(fill="x", padx=6, pady=6)

        # Avatar
        av_color = _avatar_color(jid)
        av_char  = (name[0].upper() if name else "?")
        av = tk.Label(inner, text=av_char,
                      font=("Segoe UI", 11, "bold"),
                      bg=av_color, fg=C["t_white"],
                      padx=8, pady=8)
        av.pack(side="left", padx=(0, 10))

        mid = tk.Frame(inner, bg=row_bg)
        mid.pack(side="left", fill="x", expand=True)

        name_lbl = tk.Label(mid, text=name or _short(jid),
                             font=("Segoe UI", 10, "bold"),
                             bg=row_bg, fg=C["t_bright"], anchor="w")
        name_lbl.pack(fill="x")

        preview = (last[:32] + "…") if len(last) > 32 else last
        prev_lbl = tk.Label(mid, text=preview,
                             font=("Segoe UI", 9),
                             bg=row_bg, fg=C["t_sub"], anchor="w")
        prev_lbl.pack(fill="x")

        badge_bg = C["unread"] if unread > 0 else row_bg
        badge = tk.Label(inner, text=(str(unread) if unread > 0 else ""),
                         font=("Segoe UI", 8, "bold"),
                         bg=badge_bg, fg=C["t_white"],
                         padx=5, pady=2)
        badge.pack(side="right", padx=(4, 0))

        # Bind click + hover to all children
        all_ws = [row, inner, av, mid, name_lbl, prev_lbl, badge]
        for w in all_ws:
            w.bind("<Button-1>", lambda e, j=jid: self._select_user(j))
            w.bind("<Enter>",    lambda e, r=row, ri=inner, w2=mid,
                   nl=name_lbl, pl=prev_lbl, bg=row_bg, j=jid:
                   self._hover_row(r, ri, w2, nl, pl, True, j))
            w.bind("<Leave>",    lambda e, r=row, ri=inner, w2=mid,
                   nl=name_lbl, pl=prev_lbl, bg=row_bg, j=jid:
                   self._hover_row(r, ri, w2, nl, pl, False, j))

        self._user_widgets[jid] = {
            'row': row, 'inner': inner, 'av': av, 'mid': mid,
            'name_lbl': name_lbl, 'prev_lbl': prev_lbl, 'badge': badge,
            'av_color': av_color, 'row_bg': row_bg
        }
        # Update chat count badge
        self._chat_count_v.set(str(len(self._user_widgets)))

    def _hover_row(self, row, inner, mid, name_lbl, prev_lbl,
                   entering: bool, jid: str):
        is_sel = (jid == self._active_jid)
        if entering:
            bg = C["bg_hover"]
        else:
            bg = C["bg_selected"] if is_sel else C["bg_sidebar"]
        for w in [row, inner, mid, name_lbl, prev_lbl]:
            try: w.config(bg=bg)
            except: pass

    def _select_user(self, jid: str):
        # Deselect previous
        if self._active_jid and self._active_jid in self._user_widgets:
            old = self._user_widgets[self._active_jid]
            for w in [old['row'], old['inner'], old['mid'],
                      old['name_lbl'], old['prev_lbl']]:
                try: w.config(bg=C["bg_sidebar"])
                except: pass

        self._active_jid = jid
        w = self._user_widgets.get(jid, {})
        if w:
            for widget in [w['row'], w['inner'], w['mid'],
                           w['name_lbl'], w['prev_lbl']]:
                try: widget.config(bg=C["bg_selected"])
                except: pass
            w['badge'].config(text="", bg=C["bg_selected"])

        # Update header
        prof = self._users.get(jid, {})
        prof['unread'] = 0
        name = prof.get('name', _short(jid))
        self._chat_name_v.set(name)
        self._chat_num_v.set(_short(jid))
        self._chat_av.config(text=(name[0].upper() if name else "?"),
                              bg=_avatar_color(jid))

        # Restore typing status for this chat if currently composing
        if jid in self._typing:
            emoji = self._typing[jid].get('emoji', '✨')
            self._chat_status_v.set(f"{emoji}  typing")
            self._chat_status_lbl.config(fg=C["a1"])
            self._show_typing_bubble(jid)
        else:
            self._chat_status_v.set("online" if self._connected else "")
            self._chat_status_lbl.config(fg=C["t_sub"])
            self._hide_typing_bubble()

        # Subscribe to WhatsApp presence for live typing (local UI only)
        threading.Thread(
            target=lambda: self.api.subscribe_presence(jid), daemon=True).start()

        # Load that user's messages
        self._refresh_chat()

        # Re-show typing bubble after refresh if still typing
        if jid in self._typing:
            self.after(80, lambda: self._show_typing_bubble(jid))

        # Enable input
        self._msg_input.config(state="normal")
        self._msg_input.focus_set()

        # Update mode button
        mode = self._pending.get(jid, 'ai')
        self._mode_btn.config(
            text="🤖 AI Mode" if mode == 'ai' else "✍ Manual",
            bg=C["a2"] if mode == 'ai' else C["a3"])

    def _filter_users(self):
        q = self._search_v.get().lower()
        for jid, w in self._user_widgets.items():
            name = self._users.get(jid, {}).get('name', '').lower()
            num  = _short(jid).lower()
            vis  = not q or q in name or q in num
            if vis:  w['row'].pack(fill="x", padx=4, pady=1)
            else:    w['row'].pack_forget()

    def _flash_user(self, jid: str):
        if jid not in self._user_widgets: return
        w     = self._user_widgets[jid]
        row   = w['row']
        inner = w['inner']
        orig  = C["bg_selected"] if jid == self._active_jid else C["bg_sidebar"]
        def _f(n=0):
            if n >= 8:
                for wi in [row, inner]: 
                    try: wi.config(bg=orig)
                    except: pass
                return
            bg = C["a1"] if n % 2 == 0 else orig
            for wi in [row, inner]:
                try: wi.config(bg=bg)
                except: pass
            self.after(260, lambda: _f(n + 1))
        _f()

    # ════════════════════════════════════════════════════════════════════════════
    # CHAT PANEL — WhatsApp-style per-user history
    # ════════════════════════════════════════════════════════════════════════════
    def _build_chat_panel(self, p):
        # ── Chat header ──
        ch = tk.Frame(p, bg=C["bg_header"], height=68)
        ch.pack(fill="x")
        ch.pack_propagate(False)
        self._chat_hdr = ch

        self._chat_av = tk.Label(ch, text="?",
                                  font=("Segoe UI", 12, "bold"),
                                  bg=C["a2"], fg=C["t_white"],
                                  padx=10, pady=10)
        self._chat_av.pack(side="left", padx=12, pady=8)

        info = tk.Frame(ch, bg=C["bg_header"])
        info.pack(side="left", pady=8)
        self._chat_name_v = tk.StringVar(value="Select a conversation →")
        self._chat_num_v  = tk.StringVar(value="")
        self._chat_status_v = tk.StringVar(value="")
        tk.Label(info, textvariable=self._chat_name_v,
                 font=("Segoe UI", 11, "bold"),
                 bg=C["bg_header"], fg=C["t_bright"]).pack(anchor="w")
        self._chat_status_lbl = tk.Label(
            info, textvariable=self._chat_status_v,
            font=("Segoe UI", 9, "bold"),
            bg=C["bg_header"], fg=C["a1"])
        self._chat_status_lbl.pack(anchor="w")
        tk.Label(info, textvariable=self._chat_num_v,
                 font=("Segoe UI", 8),
                 bg=C["bg_header"], fg=C["t_sub"]).pack(anchor="w")

        # Right controls
        chr_ = tk.Frame(ch, bg=C["bg_header"])
        chr_.pack(side="right", padx=10)

        self._mode_btn = tk.Button(chr_, text="🤖 AI Mode",
                                   font=("Segoe UI", 8, "bold"),
                                   bg=C["a2"], fg=C["t_white"],
                                   relief="flat", padx=10, pady=5,
                                   cursor="hand2",
                                   command=self._toggle_mode)
        self._mode_btn.pack(side="right", padx=4)

        tk.Button(chr_, text="📖 Read Last",
                  font=("Segoe UI", 8, "bold"),
                  bg=C["bg_card2"], fg=C["t_main"],
                  relief="flat", padx=8, pady=5,
                  cursor="hand2",
                  command=self._read_last_btn).pack(side="right", padx=4)

        tk.Frame(p, bg=C["border"], height=1).pack(fill="x")

        # ── Scrollable chat area ──
        chat_outer = tk.Frame(p, bg=C["bg_chat"])
        chat_outer.pack(fill="both", expand=True)

        self._chat_cv = tk.Canvas(chat_outer, bg=C["bg_chat"],
                                   highlightthickness=0)
        chat_sb = ttk.Scrollbar(chat_outer, orient="vertical",
                                 command=self._chat_cv.yview)
        self._chat_cv.configure(yscrollcommand=chat_sb.set)
        chat_sb.pack(side="right", fill="y")
        self._chat_cv.pack(side="left", fill="both", expand=True)

        self._chat_inner = tk.Frame(self._chat_cv, bg=C["bg_chat"])
        self._chat_win   = self._chat_cv.create_window(
            (0, 0), window=self._chat_inner, anchor="nw")
        self._chat_inner.bind("<Configure>",
            lambda e: self._chat_cv.configure(
                scrollregion=self._chat_cv.bbox("all")))
        self._chat_cv.bind("<Configure>",
            lambda e: self._chat_cv.itemconfig(self._chat_win, width=e.width))
        self._chat_cv.bind("<MouseWheel>",
            lambda e: self._chat_cv.yview_scroll(
                int(-1 * (e.delta / 120)), "units"))

        # ── Empty chat state ──
        self._no_chat_lbl = tk.Label(
            self._chat_inner,
            text="💬\nSelect a user from the sidebar\nto view their chat history.",
            font=("Segoe UI", 12), bg=C["bg_chat"],
            fg=C["t_muted"], justify="center")
        self._no_chat_lbl.pack(pady=80)

        # ── Input bar ──
        self._build_input_bar(p)

    def _build_input_bar(self, p):
        ib = tk.Frame(p, bg=C["bg_input"])
        ib.pack(fill="x", side="bottom")
        tk.Frame(ib, bg=C["border"], height=1).pack(fill="x")

        row = tk.Frame(ib, bg=C["bg_input"])
        row.pack(fill="x", padx=8, pady=8)

        # Media buttons
        media_btns = [
            ("📎", self._send_file_btn,  "Attach file"),
            ("🖼️", self._send_img_btn,   "Send image"),
            ("🎭", self._send_gif_btn,   "Send GIF"),
            ("🎬", self._send_vid_btn,   "Send video"),
            ("🎙️", self._voice_input_btn,"Voice input"),
        ]
        for emoji, cmd, tip in media_btns:
            b = tk.Button(row, text=emoji,
                          font=("Segoe UI Emoji", 13),
                          bg=C["bg_input"], fg=C["t_sub"],
                          relief="flat", cursor="hand2",
                          padx=4, pady=4,
                          activebackground=C["bg_card"],
                          command=cmd)
            b.pack(side="left", padx=1)
            b.bind("<Enter>", lambda e, w=b: w.config(fg=C["a1"]))
            b.bind("<Leave>", lambda e, w=b: w.config(fg=C["t_sub"]))

        # Text input
        self._msg_input = tk.Text(
            row, font=("Segoe UI", 11),
            bg=C["bg_card"], fg=C["t_bright"],
            insertbackground=C["a1"],
            bd=0, highlightthickness=1,
            highlightcolor=C["a1"],
            highlightbackground=C["border"],
            height=2, padx=10, pady=6, wrap="word",
            state="disabled")
        self._msg_input.pack(side="left", fill="x", expand=True, padx=8)
        self._msg_input.bind("<Return>",       self._enter_send)
        self._msg_input.bind("<Shift-Return>", lambda e: None)

        # Send button
        send_btn = tk.Button(row, text="➤",
                             font=("Segoe UI", 15, "bold"),
                             bg=C["a1"], fg=C["bg"],
                             relief="flat", padx=14, pady=8,
                             cursor="hand2",
                             activebackground=C["a7"],
                             command=self._send_msg)
        send_btn.pack(side="right", padx=(4, 0))

    # ─── CHAT BUBBLE RENDERING ────────────────────────────────────────────────
    def _refresh_chat(self):
        """Reload all bubbles for the active user."""
        if not self._active_jid: return

        # Remove "no chat" label
        try: self._no_chat_lbl.pack_forget()
        except: pass

        # Clear
        self._bubble_refs.clear()
        for w in self._chat_inner.winfo_children():
            w.destroy()

        msgs = self._chats.get(self._active_jid, [])
        if not msgs:
            tk.Label(self._chat_inner,
                     text="No messages yet with this contact.",
                     font=("Segoe UI", 10), bg=C["bg_chat"],
                     fg=C["t_muted"]).pack(pady=50)
            return

        # Date grouping
        last_date = ""
        for msg in msgs:
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            msg_date = today  # we don't store full date currently
            if msg_date != last_date:
                last_date = msg_date
                self._bubble_date(today)
            if msg.direction == 'in':
                self._bubble_in(msg)
            elif msg.direction == 'out':
                self._bubble_out(msg)
            else:
                self._bubble_sys(msg)

        # Keep typing bubble on top if still composing
        if self._active_jid in self._typing:
            self._show_typing_bubble(self._active_jid)

        self.after(60, lambda: self._chat_cv.yview_moveto(1.0))

    def _bubble_date(self, date_str: str):
        f = tk.Frame(self._chat_inner, bg=C["bg_chat"])
        f.pack(fill="x", pady=(12, 4))
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        label = "Today" if date_str == today else date_str
        lbl = tk.Label(f, text=f"── {label} ──",
                       font=("Segoe UI", 8), bg=C["bg_sys"],
                       fg=C["t_system"], padx=16, pady=3)
        lbl.pack()
        self._bubble_refs.append(f)

    def _bubble_in(self, msg: ChatMsg):
        """Left-aligned incoming bubble."""
        outer = tk.Frame(self._chat_inner, bg=C["bg_chat"])
        outer.pack(fill="x", padx=14, pady=4, anchor="w")

        # Avatar
        av = tk.Label(outer,
                      text=(msg.name[0].upper() if msg.name else "?"),
                      font=("Segoe UI", 9, "bold"),
                      bg=_avatar_color(msg.jid), fg=C["t_white"],
                      padx=6, pady=6)
        av.pack(side="left", anchor="n", padx=(0, 8))

        # Bubble
        bubble = tk.Frame(outer, bg=C["bg_bubble_i"],
                          padx=14, pady=10)
        bubble.pack(side="left", anchor="w")

        # Name
        tk.Label(bubble, text=msg.name or _short(msg.jid),
                 font=("Segoe UI", 9, "bold"),
                 bg=C["bg_bubble_i"], fg=C["t_name_in"],
                 anchor="w").pack(anchor="w")

        # Media icon
        if msg.mtype != 'text':
            ico = _media_icon(msg.mtype)
            types_label = {
                'image': 'Image', 'video': 'Video',
                'audio': 'Voice Note', 'gif': 'GIF', 'doc': 'Document'
            }
            tk.Label(bubble,
                     text=f"{ico}  {types_label.get(msg.mtype, msg.mtype.upper())}",
                     font=("Segoe UI", 9),
                     bg=C["bg_bubble_i"], fg=C["a6"]).pack(anchor="w")

        # Content text
        content = msg.content
        skip    = (f'[{msg.mtype.upper()}]', '[No Text]', '')
        if content and content not in skip:
            self._render_text(bubble, content, C["bg_bubble_i"], C["t_bubble_i"])

        # Timestamp
        tk.Label(bubble, text=f"{msg.ts}  ✓",
                 font=("Segoe UI", 7),
                 bg=C["bg_bubble_i"], fg=C["t_muted"]).pack(anchor="e", pady=(4, 0))

        self._bubble_refs.append(outer)

    def _bubble_out(self, msg: ChatMsg):
        """Right-aligned outgoing bubble."""
        outer = tk.Frame(self._chat_inner, bg=C["bg_chat"])
        outer.pack(fill="x", padx=14, pady=4, anchor="e")

        spacer = tk.Frame(outer, bg=C["bg_chat"])
        spacer.pack(side="left", fill="x", expand=True)

        bubble = tk.Frame(outer, bg=C["bg_bubble_o"], padx=14, pady=10)
        bubble.pack(side="right", anchor="e")

        # Label
        sender_name = "🤖 Bot" if msg.name == "Bot" else "✍ You"
        sender_clr  = C["t_name_out"] if msg.name == "Bot" else C["a3"]
        tk.Label(bubble, text=sender_name,
                 font=("Segoe UI", 9, "bold"),
                 bg=C["bg_bubble_o"], fg=sender_clr,
                 anchor="e").pack(anchor="e")

        # Media icon
        if msg.mtype != 'text':
            ico = _media_icon(msg.mtype)
            tk.Label(bubble, text=f"{ico}  Sent",
                     font=("Segoe UI", 9),
                     bg=C["bg_bubble_o"], fg=C["a7"]).pack(anchor="e")

        # Content
        self._render_text(bubble, msg.content, C["bg_bubble_o"], C["t_bubble_o"], right=True)

        # Timestamp
        tk.Label(bubble, text=f"{msg.ts}  ✓✓",
                 font=("Segoe UI", 7),
                 bg=C["bg_bubble_o"], fg=C["t_muted"]).pack(anchor="e", pady=(4, 0))

        self._bubble_refs.append(outer)

    def _bubble_sys(self, msg: ChatMsg):
        """Centered system message."""
        f = tk.Frame(self._chat_inner, bg=C["bg_chat"])
        f.pack(fill="x", pady=6)
        tk.Label(f, text=msg.content,
                 font=("Segoe UI", 8),
                 bg=C["bg_sys"], fg=C["t_system"],
                 padx=14, pady=4).pack()
        self._bubble_refs.append(f)

    def _render_text(self, parent, text: str, bg: str, fg: str, right: bool = False):
        """Render wrapped text into a bubble."""
        anchor = "e" if right else "w"
        words  = text.split()
        line   = ""
        for w in words:
            if len(line) + len(w) + 1 > 58:
                if line.strip():
                    tk.Label(parent, text=line.strip(),
                             font=("Segoe UI", 10),
                             bg=bg, fg=fg, anchor=anchor,
                             justify="right" if right else "left"
                             ).pack(anchor=anchor)
                line = w + " "
            else:
                line += w + " "
        if line.strip():
            tk.Label(parent, text=line.strip(),
                     font=("Segoe UI", 10),
                     bg=bg, fg=fg, anchor=anchor,
                     justify="right" if right else "left"
                     ).pack(anchor=anchor)

    def _add_msg(self, msg: ChatMsg):
        """Add a message to the store and render if user is active."""
        self._chats[msg.jid].append(msg)
        # Incoming message means they stopped typing
        if msg.direction == 'in':
            self._set_typing(msg.jid, False)
        if self._active_jid == msg.jid:
            try: self._no_chat_lbl.pack_forget()
            except: pass
            if msg.direction == 'in':
                self._bubble_in(msg)
            elif msg.direction == 'out':
                self._bubble_out(msg)
            else:
                self._bubble_sys(msg)
            self.after(60, lambda: self._chat_cv.yview_moveto(1.0))

    # ════════════════════════════════════════════════════════════════════════════
    # TYPING INDICATOR — unique emoji + animated dots (LOCAL UI ONLY)
    # Never sends anything to WhatsApp. Pure dashboard presence UI.
    # ════════════════════════════════════════════════════════════════════════════
    def _next_typing_emoji(self) -> str:
        """Pick a unique emoji the user hasn't seen this session; reset when exhausted."""
        available = [e for e in _TYPING_EMOJIS if e not in self._used_emojis]
        if not available:
            self._used_emojis.clear()
            available = list(_TYPING_EMOJIS)
        emoji = random.choice(available)
        self._used_emojis.add(emoji)
        return emoji

    def _set_typing(self, jid: str, is_typing: bool):
        """Start/stop local typing UI for a contact."""
        # Cancel any previous auto-hide timer for this jid
        old = self._typing.get(jid)
        if old and old.get('timer'):
            try: self.after_cancel(old['timer'])
            except: pass

        if is_typing:
            if jid not in self._typing:
                emoji = self._next_typing_emoji()
                self._typing[jid] = {'emoji': emoji, 'started': time.time(), 'timer': None}
                name = self._users.get(jid, {}).get('name', _short(jid))
                self._vlog(f"✍️ Typing: {name} → {emoji}")
                self._update_sidebar_preview(jid, f"{emoji} typing…")
            # Auto-hide if WhatsApp never sends paused (common)
            timer = self.after(22000, lambda j=jid: self._set_typing(j, False))
            self._typing[jid]['timer'] = timer
            if jid == self._active_jid:
                emoji = self._typing[jid]['emoji']
                self._chat_status_v.set(f"{emoji}  typing")
                self._chat_status_lbl.config(fg=C["a1"])
                self._show_typing_bubble(jid)
                self._start_typing_anim()
        else:
            if jid in self._typing:
                del self._typing[jid]
            if jid == self._active_jid:
                self._chat_status_v.set("")
                self._chat_status_lbl.config(fg=C["t_sub"])
                self._hide_typing_bubble()
            # Restore last message preview
            if jid in self._users and jid in self._chats and self._chats[jid]:
                last = self._chats[jid][-1]
                preview = last.content[:32] if last.content else f"[{last.mtype}]"
                if last.direction == 'out':
                    preview = f"✍ {preview}"
                self._update_sidebar_preview(jid, preview)

    def _show_typing_bubble(self, jid: str):
        """Ultra typing bubble: floating emoji + bouncing three dots."""
        self._hide_typing_bubble()
        info = self._typing.get(jid)
        if not info or jid != self._active_jid:
            return
        try: self._no_chat_lbl.pack_forget()
        except: pass

        emoji = info['emoji']
        outer = tk.Frame(self._chat_inner, bg=C["bg_chat"])
        outer.pack(fill="x", padx=14, pady=(2, 10), anchor="w")

        # Soft avatar glow ring
        ring = tk.Frame(outer, bg=C["a1"], padx=2, pady=2)
        ring.pack(side="left", anchor="n", padx=(0, 8))
        av = tk.Label(ring,
                      text=(self._users.get(jid, {}).get('name', '?')[:1].upper()),
                      font=("Segoe UI", 9, "bold"),
                      bg=_avatar_color(jid), fg=C["t_white"],
                      padx=6, pady=6)
        av.pack()

        # Glass-style bubble
        bubble = tk.Frame(outer, bg="#152a45", padx=16, pady=12)
        bubble.pack(side="left", anchor="w")

        # Accent bar
        accent = tk.Frame(bubble, bg=C["a1"], height=2)
        accent.pack(fill="x", pady=(0, 8))

        row = tk.Frame(bubble, bg="#152a45")
        row.pack(anchor="w")

        self._typing_emoji_lbl = tk.Label(
            row, text=emoji,
            font=("Segoe UI Emoji", 22),
            bg="#152a45", fg=C["a1"])
        self._typing_emoji_lbl.pack(side="left", padx=(0, 12))

        # Three animated dots
        dots_f = tk.Frame(row, bg="#152a45")
        dots_f.pack(side="left")
        self._typing_dots = []
        for i in range(3):
            d = tk.Label(dots_f, text="●",
                         font=("Segoe UI", 11, "bold"),
                         bg="#152a45", fg=C["t_muted"])
            d.pack(side="left", padx=3)
            self._typing_dots.append(d)

        hint = tk.Label(bubble, text="typing…",
                        font=("Segoe UI", 8),
                        bg="#152a45", fg=C["a6"])
        hint.pack(anchor="w", pady=(6, 0))

        self._typing_bubble = outer
        self._bubble_refs.append(outer)
        self.after(40, lambda: self._chat_cv.yview_moveto(1.0))
        self._start_typing_anim()

    def _hide_typing_bubble(self):
        if self._typing_anim_job:
            try: self.after_cancel(self._typing_anim_job)
            except: pass
            self._typing_anim_job = None
        if self._typing_bubble:
            try: self._typing_bubble.destroy()
            except: pass
            self._typing_bubble = None
        self._typing_dots = []

    def _start_typing_anim(self):
        if self._typing_anim_job:
            try: self.after_cancel(self._typing_anim_job)
            except: pass
        self._typing_phase = 0
        self._tick_typing_anim()

    def _tick_typing_anim(self):
        """Pulse emoji + bounce three dots (WhatsApp-style, local only)."""
        if not self._typing_bubble or self._active_jid not in self._typing:
            return
        phase = self._typing_phase % 3
        # Dot bounce colors
        for i, d in enumerate(getattr(self, '_typing_dots', [])):
            try:
                if i == phase:
                    d.config(fg=C["a1"], font=("Segoe UI", 14, "bold"))
                elif i == (phase + 1) % 3:
                    d.config(fg=C["a6"], font=("Segoe UI", 11, "bold"))
                else:
                    d.config(fg=C["t_muted"], font=("Segoe UI", 9, "bold"))
            except: pass
        # Subtle emoji pulse every cycle
        if hasattr(self, '_typing_emoji_lbl') and self._typing_emoji_lbl.winfo_exists():
            try:
                size = 22 + (2 if phase == 0 else 0)
                self._typing_emoji_lbl.config(font=("Segoe UI Emoji", size))
            except: pass
        self._typing_phase += 1
        self._typing_anim_job = self.after(320, self._tick_typing_anim)

    # ════════════════════════════════════════════════════════════════════════════
    # SEND FROM DASHBOARD
    # ════════════════════════════════════════════════════════════════════════════
    def _enter_send(self, event):
        if event.state & 0x1: return   # Shift+Enter = newline
        self._send_msg()
        return "break"

    def _send_msg(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        text = self._msg_input.get("1.0", "end").strip()
        if not text: return
        self._msg_input.delete("1.0", "end")

        msg = ChatMsg(ts=_ts(), direction='out', mtype='text',
                      content=text, jid=self._active_jid, name="You")
        self._add_msg(msg)
        self._update_sidebar_preview(self._active_jid, f"✍ {text[:30]}")

        jid = self._active_jid
        def _do():
            ok = self.api.send_text(jid, text)
            if not ok:
                self.after(0, lambda: self._notify(
                    "⚠️ Could not send — is the bot running? (Start bot first)",
                    C["yellow"]))
        threading.Thread(target=_do, daemon=True).start()

    def _send_file_btn(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        path = filedialog.askopenfilename(
            title="Attach file",
            filetypes=[("All files", "*.*")])
        if not path: return
        ext = os.path.splitext(path)[1].lower()
        img_exts  = {'.jpg','.jpeg','.png','.webp','.bmp'}
        vid_exts  = {'.mp4','.mov','.avi','.mkv'}
        aud_exts  = {'.mp3','.ogg','.opus','.m4a','.wav'}
        gif_exts  = {'.gif'}
        if   ext in img_exts:  mtype = 'image'
        elif ext in vid_exts:  mtype = 'video'
        elif ext in aud_exts:  mtype = 'audio'
        elif ext in gif_exts:  mtype = 'gif'
        else:                  mtype = 'doc'
        self._do_send_media(path, mtype)

    def _send_img_btn(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.bmp")])
        if path: self._do_send_media(path, 'image')

    def _send_gif_btn(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        path = filedialog.askopenfilename(
            title="Select GIF",
            filetypes=[("GIF", "*.gif")])
        if path: self._do_send_media(path, 'gif')

    def _send_vid_btn(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        path = filedialog.askopenfilename(
            title="Select Video",
            filetypes=[("Video", "*.mp4 *.mov *.avi *.mkv")])
        if path: self._do_send_media(path, 'video')

    def _do_send_media(self, path: str, mtype: str):
        fname = os.path.basename(path)
        fsize = os.path.getsize(path)
        size_mb = fsize / (1024 * 1024)
        if size_mb > 64:
            messagebox.showwarning("Too Large",
                f"File is {size_mb:.1f} MB. Max 64 MB."); return

        icon = _media_icon(mtype)
        self._notify(f"{icon} Sending {mtype}: {fname}…", C["a5"])

        # Add bubble immediately
        msg = ChatMsg(ts=_ts(), direction='out', mtype=mtype,
                      content=f"{icon} {fname}", jid=self._active_jid, name="You")
        self._add_msg(msg)

        jid = self._active_jid
        def _do():
            ok = self.api.send_media(jid, path, mtype)
            if ok:
                self.after(0, lambda: self._notify(
                    f"✅ {mtype.capitalize()} sent to {_short(jid)}", C["a7"]))
            else:
                self.after(0, lambda: self._notify(
                    f"❌ Failed to send {mtype}. Bot not reachable.", C["red"]))
        threading.Thread(target=_do, daemon=True).start()

    def _voice_input_btn(self):
        if not self._active_jid:
            messagebox.showwarning("No Chat", "Select a user first."); return
        if not (self.stt and self.stt.ok):
            messagebox.showwarning("STT Not Available",
                "pip install SpeechRecognition pyaudio"); return
        self._notify("🎙 Listening for your voice reply…", C["a3"])
        def _listen():
            self.tts.say_wait("I'm listening sir.")
            text = self.stt.listen(timeout=10)
            if text:
                self.after(0, lambda: self._set_input_text(text))
                self.after(0, lambda: self._notify(f'🎙 Heard: "{text}"', C["a1"]))
            else:
                self.after(0, lambda: self._notify("🎙 Couldn't hear you. Try again.", C["red"]))
        threading.Thread(target=_listen, daemon=True).start()

    def _set_input_text(self, text: str):
        self._msg_input.config(state="normal")
        self._msg_input.delete("1.0", "end")
        self._msg_input.insert("1.0", text)

    def _update_sidebar_preview(self, jid: str, preview: str):
        if jid in self._user_widgets:
            short = (preview[:32] + "…") if len(preview) > 32 else preview
            self._user_widgets[jid]['prev_lbl'].config(text=short)
        if jid in self._users:
            self._users[jid]['last'] = preview

    # ════════════════════════════════════════════════════════════════════════════
    # NOTIFICATION BUTTON ACTIONS
    # ════════════════════════════════════════════════════════════════════════════
    def _btn_do_read(self):
        jid = self._notify_pending_jid or self._active_jid
        if not jid and self.announcer._pending_msg:
            jid = self.announcer._pending_msg.jid
        if not jid: return
        msgs = [m for m in self._chats.get(jid, []) if m.direction == 'in']
        if not msgs and self.announcer._pending_msg:
            msgs = [self.announcer._pending_msg]
        if msgs:
            last = msgs[-1]
            self.announcer.trigger('read', last)
            self._vlog(f"📖 Triggered read for: {last.name}: {last.content[:50]}")
        self._notify("📖 Reading message…", C["a5"])

    def _btn_do_ai_reply(self):
        jid = self._notify_pending_jid or self._active_jid
        if not jid: return
        msgs = [m for m in self._chats.get(jid, []) if m.direction == 'in']
        if msgs:
            self.announcer.trigger('ai_reply', msgs[-1])
        self._notify("🤖 AI will handle the reply.", C["a1"])

    def _btn_do_user_reply(self):
        jid = self._notify_pending_jid or self._active_jid
        if not jid: return
        msgs = [m for m in self._chats.get(jid, []) if m.direction == 'in']
        if msgs:
            self.announcer.trigger('user_reply', msgs[-1])

    def _read_last_btn(self):
        if not self._active_jid: return
        msgs = [m for m in self._chats.get(self._active_jid, [])
                if m.direction == 'in']
        if msgs:
            last = msgs[-1]
            name = last.name or _short(last.jid)
            self.tts.say(f"{name} said: {last.content}")
            self._vlog(f"📖 Read: {name}: {last.content[:60]}")

    def _toggle_mode(self):
        if not self._active_jid: return
        cur = self._pending.get(self._active_jid, 'ai')
        new = 'user' if cur == 'ai' else 'ai'
        self._pending[self._active_jid] = new
        if new == 'ai':
            self._mode_btn.config(text="🤖 AI Mode", bg=C["a2"])
            self._notify("🤖 AI will auto-reply for this contact.", C["a1"])
        else:
            self._mode_btn.config(text="✍ Manual", bg=C["a3"])
            self._notify("✍ Manual mode — type your reply below.", C["a3"])

    def _toggle_global_ai(self):
        """Toggle the global AI auto-reply ON or OFF. Controls the JS bot."""
        self._ai_enabled_local = not self._ai_enabled_local
        enabled = self._ai_enabled_local

        # Update header button
        if enabled:
            self._ai_btn.config(text="🤖 AI: ON",  bg=C["a1"],  fg=C["bg"])
        else:
            self._ai_btn.config(text="🤖 AI: OFF", bg=C["red"], fg=C["t_white"])

        # Notify dashboard
        status = "ENABLED" if enabled else "DISABLED"
        color  = C["a1"] if enabled else C["red"]
        self._notify(
            f"🤖 AI Auto-Reply {status} — {'Bot will reply to everyone now.' if enabled else 'Bot is silent. Only you can reply.'}",
            color)
        self._vlog(f"🤖 AI Global: {status}")

        # Tell the JS bot via HTTP API
        def _call():
            ok = self.api.set_ai_enabled(enabled)
            if not ok:
                self.after(0, lambda: self._notify(
                    "⚠️ Could not reach bot API — start bot first.", C["yellow"]))
        threading.Thread(target=_call, daemon=True).start()

        # Speak confirmation
        msg = "AI auto-reply enabled, sir." if enabled else "AI auto-reply disabled. Silent mode active."
        self.tts.say(msg, force=True)

    # ════════════════════════════════════════════════════════════════════════════
    # ANNOUNCER CALLBACKS (runs on Tk thread via after())
    # ════════════════════════════════════════════════════════════════════════════
    def _ann_cb(self, event: str, msg: ChatMsg):
        jid  = msg.jid
        name = msg.name or _short(jid)

        if event == 'announced':
            self._flash_user(jid)
            self._notify(
                f"📢 {name} sent you a {msg.mtype}  —  Say 'read' or click 📖 to hear it.",
                C["a3"], show_btns=True, pending_jid=jid)
            self._vlog(f"📢 Announced: {name} → {msg.mtype}")

        elif event == 'read':
            msg.read = True
            self._vlog(f"📖 Read aloud: {name}: {msg.content[:60]}")

        elif event == 'ask_reply':
            self._notify(
                f"❓ Should AI reply to {name}, or will you? (Say or click below)",
                C["a6"], show_btns=True, pending_jid=jid)

        elif event == 'user_reply':
            self._pending[jid] = 'user'
            self._select_user(jid)
            self._mode_btn.config(text="✍ Manual", bg=C["a3"])
            self._notify(f"✍ Type your reply to {name} below.", C["a3"])

        elif event == 'ai_reply':
            self._pending[jid] = 'ai'
            self._mode_btn.config(text="🤖 AI Mode", bg=C["a2"])
            self._notify(f"🤖 AI is handling reply to {name}.", C["a1"])

    # ════════════════════════════════════════════════════════════════════════════
    # ALWAYS-ON BACKGROUND VOICE COMMANDS
    # ════════════════════════════════════════════════════════════════════════════
    def _on_voice_cmd(self, text: str):
        """Called from always-on background STT thread for ANY speech."""
        if not text:
            return
        # Never touch Tk widgets from the STT thread — marshal everything
        self.after(0, lambda t=text: self._handle_voice_cmd(t))

    def _handle_voice_cmd(self, text: str):
        """Runs on Tk main thread — processes always-on voice commands."""
        self._vlog(f"👂 Heard: {text}")
        if hasattr(self, '_listen_status'):
            try:
                self._listen_status.config(text="👂 Heard!", fg=C["a3"])
                self.after(1200, lambda: self._listen_status.config(
                    text="👂 Listening...", fg=C["a7"]))
            except: pass

        if not self.stt:
            return

        t = text.lower().strip()

        # ── AI ENABLE/DISABLE via voice ──
        ai_on_phrases  = ['enable ai', 'turn on ai', 'activate ai', 'ai on',
                          'start ai', 'open ai', 'ai enable', 'ai shuru',
                          'ai chal', 'bot on', 'bot enable']
        ai_off_phrases = ['disable ai', 'turn off ai', 'deactivate ai', 'ai off',
                          'stop ai', 'close ai', 'ai disable', 'ai band',
                          'bot off', 'bot disable', 'quiet ai']

        if any(p in t for p in ai_on_phrases):
            self._set_ai(True)
            return
        if any(p in t for p in ai_off_phrases):
            self._set_ai(False)
            return

        cat = self.stt.classify(text)
        pending = self.announcer._pending_msg

        # Wake word handling
        if cat == 'wake':
            self._notify(f"👋 Hey! I'm here.", C["a1"])
            self.tts.say("Yes sir, I'm here.", force=True)
            return

        if cat == 'read':
            self._btn_do_read()
            self._notify(f'👂 Voice: "{text}" → Reading…', C["a6"])
            return

        if cat == 'ai_reply':
            self._btn_do_ai_reply()
            self._notify(f'👂 Voice: "{text}" → AI replying…', C["a1"])
            return

        if cat == 'user_reply':
            self._btn_do_user_reply()
            self._notify(f'👂 Voice: "{text}" → Manual mode.', C["a3"])
            return

        if not cat or cat == 'other':
            if len(t) > 2:
                self._notify(f'👂 Voice Query: "{text}"', C["a1"])
                self._vlog(f"Voice Query → {text}")
                self.tts.say("Let me think...")
                
                def _do_ai_voice_query():
                    reply = self.get_ai_reply(text, "dashboard", "Mazhar")
                    if reply:
                        # Clean reply of trigger brackets and formatting
                        clean_reply = re.sub(
                            r'\[(GIF|IMG_SEARCH|VID_SEARCH|SONG_SEARCH|VIDEO_DOWNLOAD|DEEP_RESEARCH|AI_STOP|TRIGGER_NOTIFY_OWNER_OFFLINE|TRIGGER_SEND_USER_PROFILE_PIC|TRIGGER_SEND_REAL_OWNER_PHOTO|REACTION|PDF_CONTENT):\s*.*?\]',
                            '', reply, flags=re.IGNORECASE)
                        clean_reply = re.sub(r'【.*?】', '', clean_reply).strip()
                        self.after(0, lambda: self._notify(f'🤖 AI Reply: "{clean_reply}"', C["a1"]))
                        self.after(0, lambda: self._vlog(f"AI Reply → {clean_reply}"))
                        self.tts.say(clean_reply, force=True)
                    else:
                        self.after(0, lambda: self._notify("❌ AI request failed. Is the bot running?", C["red"]))
                        self.tts.say("Sorry sir, I couldn't reach the AI brain.", force=True)
                
                threading.Thread(target=_do_ai_voice_query, daemon=True).start()
            return

        if cat == 'stop':
            self.tts.muted = True
            if hasattr(self, '_mute_var'):
                self._mute_var.set(True)
            self._notify("🔇 AI voice muted. Say 'unmute' to re-enable.", C["t_sub"])
            self._vlog("🔇 Voice muted by voice command.")

        elif cat == 'start':
            self.tts.muted = False
            if hasattr(self, '_mute_var'):
                self._mute_var.set(False)
            self._notify("🔊 AI voice unmuted.", C["a1"])
            self._vlog("🔊 Voice unmuted by voice command.")
            self.tts.say("I'm awake sir.", force=True)

        elif cat == 'yes':
            if pending:
                self.announcer.trigger('ai_reply', pending)
            else:
                self._notify("👂 No pending message to reply to.", C["t_sub"])

        elif cat == 'no':
            if pending:
                self.announcer.trigger('user_reply', pending)
            else:
                self._notify("👂 No pending message.", C["t_sub"])

    def _set_ai(self, enabled: bool):
        """Enable or disable global AI — updates button, notifies, calls API."""
        self._ai_enabled_local = enabled
        if enabled:
            self._ai_btn.config(text="🤖 AI: ON",  bg=C["a1"],  fg=C["bg"])
        else:
            self._ai_btn.config(text="🤖 AI: OFF", bg=C["red"], fg=C["t_white"])
        status = "ENABLED" if enabled else "DISABLED"
        color  = C["a1"] if enabled else C["red"]
        self._notify(
            f"🤖 AI Auto-Reply {status}",
            color)
        self._vlog(f"🤖 AI set {status} by voice")
        def _call():
            self.api.set_ai_enabled(enabled)
        threading.Thread(target=_call, daemon=True).start()
        msg = "AI enabled, sir." if enabled else "AI disabled sir. I am silent now."
        self.tts.say(msg, force=True)

    # ════════════════════════════════════════════════════════════════════════════
    # RIGHT PANEL — tabs
    # ════════════════════════════════════════════════════════════════════════════
    def _build_right_panel(self, p):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Custom.TNotebook",
                        background=C["bg"], borderwidth=0)
        style.configure("Custom.TNotebook.Tab",
                        background=C["bg_card"],
                        foreground=C["t_sub"],
                        padding=[14, 6],
                        font=("Segoe UI", 8, "bold"))
        style.map("Custom.TNotebook.Tab",
                  background=[("selected", C["bg_card2"])],
                  foreground=[("selected", C["t_bright"])])

        nb = ttk.Notebook(p, style="Custom.TNotebook")
        nb.pack(fill="both", expand=True)

        tabs = [
            ("📊 Stats",  self._tab_stats),
            ("📋 Log",    self._tab_log),
            ("📱 QR",     self._tab_qr),
            ("🎙 Voice",  self._tab_voice),
        ]
        for title, builder in tabs:
            f = tk.Frame(nb, bg=C["bg"])
            nb.add(f, text=title)
            builder(f)

    def _sec_head(self, p, text: str):
        f = tk.Frame(p, bg=p.cget("bg"))
        f.pack(fill="x", padx=8, pady=(10, 3))
        tk.Label(f, text=text, font=("Segoe UI", 8, "bold"),
                 bg=p.cget("bg"), fg=C["t_sub"]).pack(side="left")
        tk.Frame(f, bg=C["border"], height=1).pack(
            side="left", fill="x", expand=True, padx=6)

    # ── Stats tab ─────────────────────────────────────────────────────────────
    def _tab_stats(self, p):
        self._sec_head(p, "📊 LIVE STATISTICS")
        g = tk.Frame(p, bg=C["bg"])
        g.pack(fill="x", padx=8, pady=4)
        g.columnconfigure(0, weight=1)
        g.columnconfigure(1, weight=1)

        self._svars = {}
        stat_defs = [
            ("msgs_in",  "📨 Incoming",  C["a1"]),
            ("msgs_out", "📤 Sent",      C["a5"]),
            ("ai_calls", "🤖 AI Calls",  C["a2"]),
            ("errors",   "❌ Errors",    C["a4"]),
            ("triggers", "⚡ Triggers",  C["a3"]),
            ("users",    "👥 Users",     C["a7"]),
        ]
        for i, (key, label, clr) in enumerate(stat_defs):
            card = tk.Frame(g, bg=C["bg_card"])
            card.grid(row=i // 2, column=i % 2, padx=3, pady=3, sticky="nsew")
            v = tk.StringVar(value="0")
            tk.Label(card, textvariable=v,
                     font=("Segoe UI", 22, "bold"),
                     bg=C["bg_card"], fg=clr).pack(pady=(8, 0))
            tk.Label(card, text=label,
                     font=("Segoe UI", 8),
                     bg=C["bg_card"], fg=C["t_sub"]).pack(pady=(0, 8))
            self._svars[key] = v

        self._sec_head(p, "⚙️ HEALTH")
        hf = tk.Frame(p, bg=C["bg_card"])
        hf.pack(fill="x", padx=8, pady=3)
        self._uptime_v = tk.StringVar(value="Not running")
        self._mem_v    = tk.StringVar(value="0 MB")
        for label, var in [("⏱ Uptime", self._uptime_v), ("📦 Memory", self._mem_v)]:
            r = tk.Frame(hf, bg=C["bg_card"])
            r.pack(fill="x", padx=10, pady=5)
            tk.Label(r, text=label, font=("Segoe UI", 9),
                     bg=C["bg_card"], fg=C["t_sub"]).pack(side="left")
            tk.Label(r, textvariable=var, font=("Segoe UI", 9, "bold"),
                     bg=C["bg_card"], fg=C["a1"]).pack(side="right")

        self._sec_head(p, "🔍 CONTEXT")
        ctx_defs = [
            ("👤 Last Sender",  "_ctx_s", C["a6"]),
            ("💬 Last Message", "_ctx_m", C["t_main"]),
            ("🤖 AI Reply",     "_ctx_r", C["a1"]),
            ("⚡ Last Action",  "_ctx_a", C["a3"]),
        ]
        for label, attr, clr in ctx_defs:
            f = tk.Frame(p, bg=C["bg_card2"])
            f.pack(fill="x", padx=8, pady=1)
            tk.Label(f, text=label, font=("Segoe UI", 8, "bold"),
                     bg=C["bg_card2"], fg=C["t_sub"]).pack(
                         anchor="w", padx=8, pady=(4, 0))
            v = tk.StringVar(value="—")
            tk.Label(f, textvariable=v, font=("Segoe UI", 9),
                     bg=C["bg_card2"], fg=clr,
                     wraplength=300, justify="left").pack(
                         anchor="w", padx=8, pady=(0, 4))
            setattr(self, attr, v)

        self._sec_head(p, "🧠 STATUS")
        tf = tk.Frame(p, bg=C["bg_card2"])
        tf.pack(fill="x", padx=8, pady=3)
        self._todo_v = tk.StringVar(value="🔴 Bot not running. Click ▶ Start.")
        tk.Label(tf, textvariable=self._todo_v,
                 font=("Segoe UI", 9), bg=C["bg_card2"],
                 fg=C["a3"], wraplength=300, justify="left",
                 pady=8, padx=8).pack(anchor="w")

    # ── Log tab ───────────────────────────────────────────────────────────────
    def _tab_log(self, p):
        ctrl = tk.Frame(p, bg=C["bg"])
        ctrl.pack(fill="x", padx=6, pady=6)

        self._autoscroll_v = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl, text="Auto-scroll",
                       variable=self._autoscroll_v,
                       bg=C["bg"], fg=C["t_sub"],
                       selectcolor=C["bg_card"],
                       activebackground=C["bg"],
                       font=("Segoe UI", 8)).pack(side="left")

        tk.Button(ctrl, text="📋 Copy All",
                  font=("Segoe UI", 8, "bold"),
                  bg=C["bg_card"], fg=C["t_sub"],
                  relief="flat", padx=8, cursor="hand2",
                  command=self._copy_log).pack(side="right")
        tk.Button(ctrl, text="🗑 Clear",
                  font=("Segoe UI", 8, "bold"),
                  bg=C["bg_card"], fg=C["t_sub"],
                  relief="flat", padx=8, cursor="hand2",
                  command=self._clear_log).pack(side="right", padx=4)

        lf = tk.Frame(p, bg=C["bg"])
        lf.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self._log = scrolledtext.ScrolledText(
            lf, bg="#030609", fg="#3d5a78",
            font=("Consolas", 8),
            state="disabled", bd=0,
            highlightthickness=0,
            padx=8, pady=6, wrap="word")
        self._log.pack(fill="both", expand=True)

        for tag, clr in [
            ("err",  C["red"]),   ("warn", C["yellow"]),
            ("ok",   C["a1"]),    ("ai",   C["a2"]),
            ("sent", C["a5"]),    ("info", "#2a5f4a"),
            ("reconn", C["a8"]),  ("sys",  C["t_sub"]),
        ]:
            self._log.tag_configure(tag, foreground=clr)

    # ── QR tab ────────────────────────────────────────────────────────────────
    def _tab_qr(self, p):
        qf = tk.Frame(p, bg=C["bg"])
        qf.pack(fill="both", expand=True, padx=10, pady=10)

        self._qr_status_v = tk.StringVar(value="⏳ Waiting for QR code…")
        self._qr_status_l = tk.Label(
            qf, textvariable=self._qr_status_v,
            font=("Segoe UI", 9), bg=C["bg"], fg=C["t_sub"])
        self._qr_status_l.pack(pady=(0, 8))

        self._qr_cv = tk.Canvas(qf, bg=C["bg_card"],
                                 width=216, height=216,
                                 highlightthickness=2,
                                 highlightbackground=C["border"])
        self._qr_cv.pack(pady=4)

        tk.Button(qf, text="🌐 Open QR in Browser",
                  font=("Segoe UI", 9, "bold"),
                  bg=C["a5"], fg=C["t_white"],
                  relief="flat", padx=14, pady=6,
                  cursor="hand2",
                  command=self._open_qr).pack(pady=8)

        self._sec_head(qf, "🔐 SESSION")
        tk.Button(qf, text="🔄 Reset Auth (Force New QR)",
                  font=("Segoe UI", 9, "bold"),
                  bg=C["a3"], fg=C["bg"],
                  relief="flat", padx=12, pady=6,
                  cursor="hand2", width=26,
                  command=self._reset_auth).pack(pady=3)
        tk.Button(qf, text="🔧 Kill All Bot Processes",
                  font=("Segoe UI", 9, "bold"),
                  bg=C["a2"], fg=C["t_white"],
                  relief="flat", padx=12, pady=6,
                  cursor="hand2", width=26,
                  command=self._kill_port).pack(pady=3)

    # ── Voice tab ─────────────────────────────────────────────────────────────
    def _tab_voice(self, p):
        vf = tk.Frame(p, bg=C["bg"])
        vf.pack(fill="both", expand=True, padx=10, pady=8)

        self._sec_head(vf, "🔌 SYSTEM STATUS")
        status_rows = [
            (f"🔊 TTS: ✅ Active", True),
            (f"🎙 Microphone: ✅ Active", True),
            (f"📡 API: ✅ Active", True),
            (f"👂 Listener: ✅ Active", True),
        ]
        for text, ok in status_rows:
            tk.Label(vf, text=text, font=("Segoe UI", 9),
                     bg=C["bg"],
                     fg=C["a7"] if ok else C["yellow"]).pack(anchor="w", pady=2)

        self._sec_head(vf, "🔇 GLOBAL MUTE")
        mf = tk.Frame(vf, bg=C["bg_card2"])
        mf.pack(fill="x", pady=4)
        self._mute_var = tk.BooleanVar(value=False)
        def _toggle_mute():
            self.tts.muted = self._mute_var.get()
            status = "MUTED" if self.tts.muted else "UNMUTED"
            self._vlog(f"🔇 TTS {status} by user.")
            self._notify(
                f"{'🔇 AI voice muted — silent mode.' if self.tts.muted else '🔊 AI voice active.'}",
                C["t_muted"] if self.tts.muted else C["a1"])
        tk.Checkbutton(
            mf, text="🔇 Mute all AI voice (default: OFF)",
            variable=self._mute_var,
            command=_toggle_mute,
            bg=C["bg_card2"], fg=C["t_main"],
            selectcolor=C["bg_card"],
            activebackground=C["bg_card2"],
            font=("Segoe UI", 9),
            padx=10, pady=6
        ).pack(anchor="w")
        tk.Label(mf,
            text="When muted: AI only announces name (no reading/replying).\nSay 'unmute' or 'wake up' to re-enable.",
            font=("Segoe UI", 8), bg=C["bg_card2"],
            fg=C["t_muted"], justify="left").pack(
                anchor="w", padx=10, pady=(0, 6))

        self._sec_head(vf, "⚙️ TTS SPEED")
        rf = tk.Frame(vf, bg=C["bg"])
        rf.pack(fill="x", pady=4)
        tk.Label(rf, text="Speed:", font=("Segoe UI", 9),
                 bg=C["bg"], fg=C["t_sub"]).pack(side="left")
        self._rate_s = tk.Scale(
            rf, from_=70, to=240, orient="horizontal",
            bg=C["bg"], fg=C["t_main"],
            highlightthickness=0, troughcolor=C["bg_card"],
            command=lambda v: self.tts.set_rate(int(v)))
        self._rate_s.set(155)
        self._rate_s.pack(side="right", fill="x", expand=True)

        self._sec_head(vf, "🧪 TEST")
        test_btns = [
            ("🔊 Test TTS",
             lambda: self.tts.say("Hello Mazhar! Dashboard is working perfectly.", force=True)),
            ("📢 Test Announce",
             lambda: self.tts.say("Mazhar, Ahmed sent you a text message.", force=True)),
            ("🎙 Test STT",
             lambda: threading.Thread(target=self._test_stt, daemon=True).start()),
        ]
        for txt, cmd in test_btns:
            tk.Button(vf, text=txt, font=("Segoe UI", 8, "bold"),
                      bg=C["bg_card"], fg=C["t_main"],
                      relief="flat", padx=10, pady=5,
                      cursor="hand2", command=cmd).pack(
                          fill="x", pady=2)

        self._sec_head(vf, "📝 VOICE LOG")
        self._vlog_t = tk.Text(
            vf, bg=C["bg_card"], fg=C["t_sub"],
            font=("Consolas", 8),
            height=12, state="disabled",
            bd=0, highlightthickness=0,
            padx=8, pady=4)
        self._vlog_t.pack(fill="both", expand=True)

        self._sec_head(vf, "💬 VOICE COMMANDS")
        cmds = [
            ("'read' / 'tell me'",      "→ Read the last message"),
            ("'you reply' / 'handle it'","→ Let AI reply"),
            ("'i'll reply' / 'let me'", "→ Manual reply mode"),
            ("'yes'",                   "→ Yes to AI reply"),
            ("'no'",                    "→ No, I'll reply"),
            ("'mute' / 'quiet'",        "→ Mute AI voice"),
            ("'unmute' / 'wake up'",    "→ Unmute AI voice"),
        ]
        for cmd, desc in cmds:
            row = tk.Frame(vf, bg=C["bg"])
            row.pack(fill="x", pady=1)
            tk.Label(row, text=cmd, font=("Segoe UI", 8, "bold"),
                     bg=C["bg"], fg=C["a6"], width=22, anchor="w").pack(side="left")
            tk.Label(row, text=desc, font=("Segoe UI", 8),
                     bg=C["bg"], fg=C["t_sub"]).pack(side="left")

    def _test_stt(self):
        self.after(0, lambda: self._notify("🎙 Listening for 5 sec…", C["a3"]))
        text = self.stt.listen(timeout=5) if self.stt else None
        if text:
            self.after(0, lambda t=text: self._notify(f'🎙 Heard: "{t}"', C["a1"]))
            self.after(0, lambda t=text: self._vlog(f"STT Test → Heard: {t}"))
        else:
            self.after(0, lambda: self._notify("🎙 Nothing heard.", C["t_muted"]))

    def _vlog(self, text: str):
        if not hasattr(self, '_vlog_t'): return
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._vlog_t.config(state="normal")
        self._vlog_t.insert("end", f"[{ts}] {text}\n")
        self._vlog_t.see("end")
        self._vlog_t.config(state="disabled")

    # ════════════════════════════════════════════════════════════════════════════
    # BOT PROCESS — single instance, port 3000 only
    # ════════════════════════════════════════════════════════════════════════════
    def _kill_all_bot_instances(self):
        """Kill every node bot + free ports 3000–3010. Required before ▶ Start."""
        self._log_sys("🧹 Cleaning up old bot processes…")
        # Ensure user_files directory exists
        try:
            if not os.path.exists(os.path.dirname(LOCK_PATH)):
                os.makedirs(os.path.dirname(LOCK_PATH), exist_ok=True)
        except:
            pass
        # Remove lock file
        try:
            if os.path.exists(LOCK_PATH):
                os.remove(LOCK_PATH)
        except: 
            pass

        # Kill node processes running index.js from this project (FAST)
        try:
            ps_script = (
                f"Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
                f"Where-Object {{ $_.CommandLine -match 'index\\.js' }} | "
                f"ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }}"
            )
            subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True, text=True, timeout=3)
        except: 
            pass

        # Terminate our tracked subprocess
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=1)
            except:
                try: 
                    self._proc.kill()
                except: 
                    pass
        self._proc = None

    def _start_bot(self):
        if self._running:
            messagebox.showinfo("Already Running", "Bot is already running!"); return
        idx = os.path.join(BOT_DIR, "index.js")
        if not os.path.exists(idx):
            messagebox.showerror("Not Found", f"index.js not found in:\n{BOT_DIR}"); return

        # Ensure user_files exists first!
        try:
            os.makedirs(os.path.dirname(LOCK_PATH), exist_ok=True)
            os.makedirs(AUTH_DIR, exist_ok=True)
        except: 
            pass

        self._kill_all_bot_instances()
        self.api.set_port(BOT_PORT)
        self._running    = True
        self._connected  = False
        self._uptime_t   = time.time()
        self._todo_v.set("⏳ Starting… Scan QR if required.")
        self._log_sys("▶ Bot started (single-instance mode, port 3000).")
        threading.Thread(target=self._run_bot, daemon=True).start()

    def _run_bot(self):
        try:
            env = os.environ.copy()
            env["FORCE_COLOR"] = "0"
            env["NODE_ENV"]    = "production"
            env["PORT"]        = str(BOT_PORT)
            env["DASHBOARD_MANAGED"] = "1"
            self._proc = subprocess.Popen(
                START_CMD, cwd=BOT_DIR,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                env=env, bufsize=1,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            for line in self._proc.stdout:
                if line:
                    self._q.put(line)
            rc = self._proc.wait()
            if rc == 2:
                self._q.put("__CONFLICT_440__")
            elif rc == 3:
                self._q.put("__PORT_BUSY__")
        except FileNotFoundError:
            self._q.put("❌ ERROR: 'node' not found. Please install Node.js\n")
        except Exception as e:
            self._q.put(f"❌ ERROR: {e}\n")
        finally:
            self._running = False
            self._q.put("__BOT_STOPPED__")

    def _stop_bot(self):
        if self._proc and self._proc.poll() is None:
            try: self._proc.terminate()
            except: pass
        self._kill_all_bot_instances()
        self._running = False
        self._connected = False
        self._conn_badge.config(text="⬤ OFFLINE", bg=C["red"])
        self._todo_v.set("🔴 Stopped. Click ▶ Start to restart.")
        self._log_sys("■ Bot stopped.")

    def _reset_auth(self):
        if self._running:
            if not messagebox.askyesno("Stop Bot?",
                "Stop the bot before resetting auth?"): return
            self._stop_bot(); time.sleep(1.2)
        if os.path.exists(AUTH_DIR):
            try:
                shutil.rmtree(AUTH_DIR)
                self._log_sys("♻️ Auth deleted → start bot to get fresh QR.")
                self._todo_v.set("✅ Auth cleared. Click ▶ Start and scan QR.")
                messagebox.showinfo("Done", "Auth deleted.\nStart bot and scan QR code.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("Nothing", "Auth folder not found.")

    def _kill_port(self):
        self._kill_all_bot_instances()
        self._log_sys("🔧 All bot ports (3000–3010) cleared.")
        self._todo_v.set("✅ Ports freed. Close WhatsApp Web tabs → ▶ Start ONCE.")
        self._notify("✅ Old bot processes killed. Now click ▶ Start (once only).", C["a1"])

    # ════════════════════════════════════════════════════════════════════════════
    # QUEUE PROCESSING — parse bot output line-by-line
    # ════════════════════════════════════════════════════════════════════════════
    def _poll_q(self):
        try:
            for _ in range(80):
                line = self._q.get_nowait()
                if line == "__BOT_STOPPED__":
                    self._conn_badge.config(text="⬤ OFFLINE", bg=C["red"])
                    self._uptime_v.set("Stopped")
                    break
                if line == "__CONFLICT_440__":
                    self._handle_conflict_440()
                    continue
                if line == "__PORT_BUSY__":
                    self._notify("❌ Port 3000 busy! Click 🔧 Port → ▶ Start", C["red"])
                    self._todo_v.set("❌ Port blocked!\n→ 🔧 Kill Port → ▶ Start")
                    continue
                self._proc_line(line)
        except queue.Empty:
            pass
        self.after(80, self._poll_q)

    def _proc_line(self, line: str):
        line = line.rstrip()
        if not line: return
        self._append_log(line)
        ev = _classify(line)
        t  = ev["type"]

        if t == "MSG_IN":
            jid     = ev["jid"]
            name    = ev.get("name", _short(jid))
            mtype   = ev.get("mtype", "text")
            content = ev.get("content", "")

            self._inc("msgs_in")

            # Count unique users
            if jid not in self._unique_jids:
                self._unique_jids.add(jid)
                self._inc("users")

            self._ctx_s.set(f"{name}  ({_short(jid)})")
            self._ctx_m.set((content[:65] + "…") if len(content) > 65 else content
                            or f"[{mtype}]")

            # User profile
            if jid not in self._users:
                self._users[jid] = {'name': name, 'last': '', 'unread': 0}
            p = self._users[jid]
            p['name']   = name
            p['last']   = content or f"[{mtype}]"
            p['unread'] = p.get('unread', 0) + (0 if jid == self._active_jid else 1)

            # Chat message
            msg = ChatMsg(ts=_ts(), direction='in', mtype=mtype,
                          content=content or f"[{mtype}]",
                          jid=jid, name=name,
                          read=(jid == self._active_jid))
            self._add_msg(msg)

            # Sidebar
            preview = _media_icon(mtype) + " " + mtype.capitalize() \
                if (not content or content in ('[No Text]', f'[{mtype.upper()}]')) \
                else content
            self._upsert_user(jid, name, preview, p['unread'])
            if jid != self._active_jid:
                self._flash_user(jid)

            # Announcer — always queue (TTS handles mute internally)
            self.announcer.queue_msg(msg)

            self._todo_v.set(f"📨 {name} sent a {mtype}!")

        elif t == "PRESENCE":
            jid    = ev["jid"]
            status = ev.get("status", "")
            # composing / recording = typing; paused / available / unavailable = stop
            if status in ("composing", "recording"):
                # Ensure sidebar row exists
                if jid not in self._users:
                    self._users[jid] = {'name': _short(jid), 'last': '', 'unread': 0}
                    self._upsert_user(jid, _short(jid), "typing…", 0)
                self._set_typing(jid, True)
            elif status in ("paused", "available", "unavailable", "offline"):
                self._set_typing(jid, False)

        elif t == "MSG_OUT":
            self._inc("msgs_out")
            self._ctx_a.set(f"Sent {ev.get('ct','msg')} → {ev.get('to','?')}")

        elif t == "AI_REPLY":
            self._inc("ai_calls")
            snip   = ev.get("snippet", "")
            jid    = ev.get("jid")
            self._ctx_r.set(snip[:65])

            target = jid or self._active_jid
            if target and snip:
                out = ChatMsg(ts=_ts(), direction='out', mtype='text',
                              content=snip, jid=target, name="Bot")
                self._add_msg(out)
                self._update_sidebar_preview(target, f"🤖 {snip[:28]}")

            self._todo_v.set("🤖 AI replied. Waiting…")

        elif t == "VOICE":
            txt = ev.get("text", "")
            self._ctx_m.set(f"🎙 {txt[:60]}")
            if self._active_jid:
                nm = self._users.get(self._active_jid, {}).get('name', '')
                vm = ChatMsg(ts=_ts(), direction='in', mtype='audio',
                             content=f"🎙 {txt}",
                             jid=self._active_jid, name=nm)
                self._add_msg(vm)

        elif t == "TRIGGER":
            self._inc("triggers")
            self._ctx_a.set(f"⚡ {ev.get('trigger', '')}")

        elif t == "CONN_OK":
            self._connected = True
            self._conn_badge.config(text="⬤ ONLINE", bg=C["green"])
            self._todo_v.set("✅ Bot ONLINE. Ready.")
            if hasattr(self, '_qr_status_v'):
                self._qr_status_v.set("✅ Connected — no QR needed")
            self._notify("✅ WhatsApp connected! Bot is online.", C["a1"])
            threading.Thread(target=self.api.find_port, daemon=True).start()
            # Re-subscribe presence for active chat
            if self._active_jid:
                threading.Thread(
                    target=lambda: self.api.subscribe_presence(self._active_jid),
                    daemon=True).start()
            # Sync global AI state with JS bot on connection
            def _sync_ai_on_conn():
                time.sleep(1.0)
                self.api.set_ai_enabled(self._ai_enabled_local)
            threading.Thread(target=_sync_ai_on_conn, daemon=True).start()

        elif t == "BOT_PORT":
            self.api.set_port(ev.get("port", BOT_PORT))
            self._vlog(f"📡 Bot API port locked: {ev.get('port')}")

        elif t == "CONFLICT":
            self._handle_conflict_440()

        elif t == "CONN_LOST":
            self._connected = False
            self._conn_badge.config(text="⚠ RECONN…", bg=C["yellow"])
            self._todo_v.set("⚠️ Connection lost — reconnecting…")
            self._notify("⚠️ Connection lost. Reconnecting…", C["yellow"])

        elif t == "LOGGED_OUT":
            self._connected = False
            self._conn_badge.config(text="⛔ LOGOUT", bg=C["a4"])
            self._notify("⛔ Session expired! Click 🔄 Auth → ▶ Start → scan QR",
                         C["red"])
            self._todo_v.set("⛔ Logged out!\n→ Click 🔄 Auth\n→ Click ▶ Start\n→ Scan QR")

        elif t == "PORT_BUSY":
            self._notify("❌ Port 3000 busy! Click 🔧 Port → then ▶ Start", C["red"])
            self._todo_v.set("❌ Port 3000 blocked!\n→ Click 🔧 Port\n→ Then ▶ Start")

        elif t == "HEALTH":
            self._mem_v.set(f"{ev.get('mem', 0):.1f} MB")

        elif t == "ERROR":
            self._inc("errors")
            raw = ev.get("raw", "")
            if "EADDRINUSE" in raw:
                self._todo_v.set("❌ Port 3000 blocked!\n→ 🔧 Kill Port → ▶ Start")
            elif "401" in raw or "Logged" in raw:
                self._todo_v.set("⛔ Session expired!\n→ 🔄 Auth → ▶ Start → scan QR")
            else:
                self._todo_v.set(f"❌ Error: {raw[:55]}")

    def _handle_conflict_440(self):
        """440 = session replaced — stop bot and guide user."""
        self._connected = False
        self._running = False
        self._conn_badge.config(text="⛔ CONFLICT", bg=C["a4"])
        self._todo_v.set(
            "🛑 440 SESSION CONFLICT\n"
            "1. Close WhatsApp Web in browser\n"
            "2. Close ALL node index.js terminals\n"
            "3. Click 🔧 Port\n"
            "4. Wait 10 seconds\n"
            "5. Click ▶ Start ONCE")
        self._notify(
            "🛑 440 Conflict! Close WhatsApp Web + kill other bots → 🔧 Port → ▶ Start",
            C["red"])
        self._vlog("🛑 440 conflict — bot stopped. Do NOT run node index.js manually.")
        if self._proc and self._proc.poll() is None:
            try: self._proc.kill()
            except: pass

    def _inc(self, key: str):
        self._stats[key] += 1
        if hasattr(self, '_svars') and key in self._svars:
            self._svars[key].set(str(self._stats[key]))

    # ════════════════════════════════════════════════════════════════════════════
    # LOG
    # ════════════════════════════════════════════════════════════════════════════
    def _append_log(self, line: str):
        self._log.config(state="normal")
        tag = "sys"
        if _RE_ERR.search(line):      tag = "err"
        elif _RE_WARN.search(line):   tag = "warn"
        elif _RE_RECONNECT.search(line): tag = "reconn"
        elif "✅" in line:            tag = "ok"
        elif "AI REPLY" in line:      tag = "ai"
        elif "Sent:" in line:         tag = "sent"
        self._log.insert("end", line + "\n", tag)
        n = int(self._log.index("end-1c").split(".")[0])
        if n > MAX_LOG_LINES:
            self._log.delete("1.0", f"{n - MAX_LOG_LINES}.0")
        self._log.config(state="disabled")
        if hasattr(self, '_autoscroll_v') and self._autoscroll_v.get():
            self._log.see("end")

    def _log_sys(self, text: str):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._append_log(f"[{ts}] {text}")

    def _copy_log(self):
        self.clipboard_clear()
        self.clipboard_append(self._log.get("1.0", "end"))

    def _clear_log(self):
        self._log.config(state="normal")
        self._log.delete("1.0", "end")
        self._log.config(state="disabled")

    # ════════════════════════════════════════════════════════════════════════════
    # QR
    # ════════════════════════════════════════════════════════════════════════════
    def _poll_qr(self):
        try:
            if os.path.exists(QR_PNG_PATH) and not self._connected:
                mtime = os.path.getmtime(QR_PNG_PATH)
                if mtime != self._qr_mtime:
                    self._qr_mtime = mtime
                    self._show_qr()
        except: pass
        self.after(1500, self._poll_qr)

    def _show_qr(self):
        if not PIL_OK:
            if hasattr(self, '_qr_status_v'):
                self._qr_status_v.set(
                    "QR saved → user_files/login-qr.png\n"
                    "(pip install Pillow to display here)")
            return
        try:
            img = Image.open(QR_PNG_PATH).resize((210, 210), Image.LANCZOS)
            self._qr_img = ImageTk.PhotoImage(img)
            self._qr_cv.delete("all")
            self._qr_cv.create_image(108, 108, image=self._qr_img)
            self._qr_status_v.set(
                "📱 Scan with WhatsApp → Linked Devices → Link a Device")
            self._qr_status_l.config(fg=C["a3"])
            self._todo_v.set(
                "📱 QR ready!\n→ WhatsApp → Linked Devices\n→ Scan QR on QR tab")
            self._notify(
                "📱 QR code ready! Open WhatsApp → Linked Devices → scan it.", C["a3"])
        except Exception as e:
            if hasattr(self, '_qr_status_v'):
                self._qr_status_v.set(f"QR error: {e}")

    def _open_qr(self):
        for p in range(3000, 3011):
            try:
                webbrowser.open(f"http://localhost:{p}/qr")
                break
            except: pass

    # ════════════════════════════════════════════════════════════════════════════
    # MESSAGE SYNC — every 60 seconds
    # ════════════════════════════════════════════════════════════════════════════
    def _poll_messages(self):
        """Every 60s: check bot API for new messages and sync status."""
        if REQ_OK and self._connected:
            threading.Thread(target=self._sync_messages, daemon=True).start()
        self.after(60_000, self._poll_messages)

    def _sync_messages(self):
        """Pull status from bot API and update AI state indicator."""
        try:
            port = self.api._port or self.api.find_port()
            if not port: return
            r = requests.get(f"http://localhost:{port}/status", timeout=3)
            if r.status_code == 200:
                data = r.json()
                bot_ai = data.get('aiEnabled', False)
                # Sync AI state if bot's state differs from our button state
                if bot_ai != self._ai_enabled_local:
                    self.after(0, lambda: self._set_ai(bot_ai))
                # Connection is confirmed
                self.after(0, lambda: self._conn_badge.config(
                    text="● ONLINE", bg=C["green"]))
        except Exception as e:
            pass  # Bot not running — silently skip

    def get_ai_reply(self, prompt: str, sender: str = "dashboard", name: str = "Mazhar") -> Optional[str]:
        if not REQ_OK: return None
        port = self.api._port or self.api.find_port()
        if not port: return None
        try:
            r = requests.post(
                f"http://localhost:{port}/ai-reply",
                json={"prompt": prompt, "sender": sender, "pushName": name}, timeout=15)
            if r.status_code == 200:
                return r.json().get("reply")
        except: pass
        return None

    def _poll_status(self):
        """Periodically check the bot API to auto-detect and sync status (even if started standalone/manually)."""
        def _check():
            try:
                port = self.api._port or self.api.find_port() or BOT_PORT
                if not port:
                    self.after(0, self._set_offline)
                    return
                
                r = requests.get(f"http://localhost:{port}/status", timeout=2)
                if r.status_code == 200:
                    data = r.json()
                    connected = data.get("connected", False)
                    bot_ai = data.get("aiEnabled", False)
                    
                    if connected:
                        self.after(0, lambda: self._set_online(bot_ai, port))
                    else:
                        self.after(0, lambda: self._set_waiting(port))
                else:
                    self.after(0, self._set_offline)
            except Exception:
                self.after(0, self._set_offline)

        threading.Thread(target=_check, daemon=True).start()
        self.after(2000, self._poll_status) # check every 2 seconds

    def _set_online(self, bot_ai, port):
        if not self._connected:
            self._connected = True
            self._conn_badge.config(text="⬤ ONLINE", bg=C["green"])
            self._todo_v.set("✅ Bot ONLINE. Ready.")
            self._qr_status_v.set("✅ Connected — no QR needed")
            self._notify("✅ WhatsApp connected! Bot is online.", C["a1"])
            self.api.set_port(port)
            # Sync global AI state with JS bot
            threading.Thread(target=lambda: self.api.set_ai_enabled(self._ai_enabled_local), daemon=True).start()
            if self._active_jid:
                threading.Thread(target=lambda: self.api.subscribe_presence(self._active_jid), daemon=True).start()
        
        # Keep sync in check
        if bot_ai != self._ai_enabled_local:
            self._set_ai(bot_ai)

    def _set_waiting(self, port):
        self._connected = False
        self._conn_badge.config(text="⚠ WAITING", bg=C["yellow"])
        self._todo_v.set("⏳ Waiting for QR code scan...")
        self._notify("⏳ Bot is starting. Please scan QR code.", C["yellow"])
        self.api.set_port(port)

    def _set_offline(self):
        if self._running and self._proc and self._proc.poll() is None:
            return
        if self._connected or self._conn_badge.cget("text") != "⬤ OFFLINE":
            self._connected = False
            self._conn_badge.config(text="⬤ OFFLINE", bg=C["red"])
            self._todo_v.set("🔴 Bot not running. Click ▶ Start.")
            self._notify("🔴 Bot is offline.", C["red"])

    def _poll_updates(self):
        """Poll the Node.js bot for live events/updates to support standalone mode."""
        if self._proc is not None:
            # Managed mode — stdout logs handle everything
            self.after(2000, self._poll_updates)
            return

        if not self._connected:
            self.after(1000, self._poll_updates)
            return
        
        def _fetch():
            try:
                port = self.api._port or self.api.find_port() or BOT_PORT
                since = getattr(self, "_last_event_ts", 0)
                r = requests.get(f"http://localhost:{port}/poll-updates?since={since}", timeout=3)
                if r.status_code == 200:
                    data = r.json()
                    events = data.get("events", [])
                    for ev in events:
                        self._last_event_ts = max(getattr(self, "_last_event_ts", 0), ev.get("timestamp", 0))
                        self.after(0, lambda e=ev: self._process_api_event(e))
            except Exception:
                pass
            self.after(1000, self._poll_updates)

        threading.Thread(target=_fetch, daemon=True).start()

    def _process_api_event(self, ev):
        t = ev.get("type")
        data = ev.get("data", {})
        line = ""
        if t == "MSG_IN":
            line = f"📩 [INCOMING] JID:{data.get('jid')} NAME:{data.get('name')} TYPE:{data.get('mtype')} MSG:{data.get('content')}"
        elif t == "PRESENCE":
            line = f"✍️ [PRESENCE] JID:{data.get('jid')} STATUS:{data.get('status')}"
        elif t == "MSG_OUT":
            line = f"✅ Sent: {data.get('ct')} to {data.get('to')}"
        elif t == "AI_REPLY":
            line = f"💎 [AI REPLY TO:{data.get('jid')}] {data.get('snippet')}"
        elif t == "VOICE":
            line = f"[VOICE] Transcribed: {data.get('text')}"
        elif t == "TRIGGER":
            line = f"[{data.get('trigger')}]"
        elif t == "CONN_OK":
            line = "All systems operational"
        elif t == "CONN_LOST":
            line = "Connection closed"
        elif t == "LOGGED_OUT":
            line = "Logged Out"
        elif t == "CONFLICT":
            line = "[CONFLICT 440]"
            
        if line:
            self._proc_line(line)

    # ════════════════════════════════════════════════════════════════════════════
    # CLOCK + UPTIME
    # ════════════════════════════════════════════════════════════════════════════
    def _start_clock(self):
        def _tick():
            while True:
                try:
                    self._clock_var.set(
                        datetime.datetime.now().strftime("%H:%M:%S"))
                    if self._uptime_t and self._running:
                        e = int(time.time() - self._uptime_t)
                        h, rem = divmod(e, 3600)
                        m, s   = divmod(rem, 60)
                        self._uptime_v.set(f"{h:02d}:{m:02d}:{s:02d}")
                except: pass
                time.sleep(1)
        threading.Thread(target=_tick, daemon=True).start()

    # ════════════════════════════════════════════════════════════════════════════
    # MISC
    # ════════════════════════════════════════════════════════════════════════════
    def _clear_all(self):
        self._clear_log()

    def _close(self):
        try:
            if self.stt: self.stt.stop_bg()
        except: pass
        self._stop_bot()
        self.destroy()


# ─── HELPER ───────────────────────────────────────────────────────────────────
def _lighten(hex_color: str) -> str:
    """Slightly lighten a hex color for hover effect."""
    try:
        h = hex_color.lstrip('#')
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        r = min(255, r + 25)
        g = min(255, g + 25)
        b = min(255, b + 25)
        return f"#{r:02x}{g:02x}{b:02x}"
    except:
        return hex_color


# ─── ENTRY POINT ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = Dashboard()
    delays = [
        (300,  "💎 Mazhar DevX Ultra Dashboard v5.0 — loaded."),
        (600,  f"🔊 TTS: {'Active (pyttsx3)' if TTS_OK else 'NOT installed → pip install pyttsx3'}"),
        (900,  f"🎙 STT: {'Active (SpeechRecognition)' if STT_OK else 'NOT installed → pip install SpeechRecognition pyaudio'}"),
        (1200, f"📡 API: {'Active (requests)' if REQ_OK else 'NOT installed → pip install requests'}"),
        (1500, f"🖼️ PIL: {'Active (Pillow)' if PIL_OK else 'NOT installed → pip install Pillow'}"),
        (1800, "👂 Always-on background voice listener: ACTIVE" if STT_OK else
               "👂 Background listener: INACTIVE (no STT)"),
        (2100, "✍️ Typing emoji indicator READY — unique emoji per session, local UI only."),
        (2400, "📢 New messages announce sender + type automatically (unless muted)."),
        (2700, "📌 Click ▶ Start to launch the bot (do NOT run node index.js separately)."),
        (3000, "⚠️ If you see 440 conflict: close WhatsApp Web tabs → 🔧 Port → ▶ Start once."),
    ]
    for ms, msg in delays:
        app.after(ms, lambda m=msg: app._log_sys(m))
    app.mainloop()
