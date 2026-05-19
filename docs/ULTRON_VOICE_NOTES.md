# ULTRON AI — Voice Schematics Discussion Notes
# Date: Session in progress
# Status: ACTIVE

═══════════════════════════════════════════════════════════════
## SECTION 1: HOTWORD / WAKE WORD SYSTEM (KEY DECISION)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Three-State System

STATE 1 — ACTIVE (fully online)
  - Ultron is listening and responding normally
  - Triggered by: startup OR hotword detection

STATE 2 — STANDBY (hotword only)
  - Triggered by: user says "bye" / "offline" / "standby"
  - Ultron says: "Going to standby sir. Say 'Hey Ultron' to wake me."
  - Only listens for hotword: "Hey Ultron" / "Ultron" / "Wake up"
  - Does NOT respond to anything else
  - Low CPU usage — just mic monitoring
  - When hotword detected → back to STATE 1

STATE 3 — FULLY OFFLINE (exit)
  - Triggered by: user says "exit" / "shutdown Ultron" / "close"
  - Ultron says: "Goodbye sir. Shutting down completely."
  - Stops ALL threads, closes everything
  - No hotword detection — fully stopped

### Hotword Detection Method:
  - Use SpeechRecognition with short 2-second listen windows
  - No external library needed (no Porcupine/Snowboy)
  - Lightweight loop: listen 2s → check for hotword → repeat
  - If hotword found → wake up → full mode

═══════════════════════════════════════════════════════════════
## SECTION 2: VOICE — THE PROBLEM WITH CURRENT VOICE
═══════════════════════════════════════════════════════════════

### Current State (BAD):
  - pyttsx3 SAPI5 → Microsoft David / Zira
  - Sounds robotic, flat, old Windows TTS
  - Rate: 170 WPM — too fast, no personality
  - No variation — same tone for everything
  - Does NOT sound like Ultron/Jarvis at all

### What Ultron Should Sound Like:
  - Deep, authoritative, slightly British
  - Calm and precise — like a highly intelligent system
  - Not too robotic — natural but clearly AI
  - Slight metallic/digital quality
  - Reference: Paul Bettany's Jarvis voice
  - Reference: James Spader's Ultron voice (deeper, more menacing)
  - We want: Jarvis warmth + Ultron depth

═══════════════════════════════════════════════════════════════
## SECTION 3: BEST VOICE SOLUTION — RESEARCH RESULT
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: edge-tts (Microsoft Neural Voices)
  - pip install edge-tts
  - Uses Microsoft Edge's neural TTS service
  - FREE — no API key needed
  - Quality: MUCH better than pyttsx3 SAPI5
  - Sounds natural and deep
  - Works on Windows, needs internet for first use
  - Can cache audio for offline use

### Best Voices for Ultron (from research):

  OPTION 1 — en-GB-RyanNeural (RECOMMENDED)
    - British male, deep and authoritative
    - Closest to Jarvis/Ultron voice
    - Natural, not robotic
    - Perfect for an AI assistant

  OPTION 2 — en-US-GuyNeural
    - American male, deep and confident
    - Professional, clear
    - Good fallback

  OPTION 3 — en-GB-ThomasNeural
    - British male, slightly warmer
    - Good for casual/familiar mode

  OPTION 4 — en-US-ChristopherNeural
    - Deep American male
    - Authoritative, serious

### Voice Strategy — Changes Based on State:
  FORMAL mode (new user, <50 interactions):
    Voice: en-GB-RyanNeural
    Rate: -10% (slightly slower, more deliberate)
    Pitch: -5% (slightly deeper)

  CASUAL mode (50-200 interactions):
    Voice: en-GB-RyanNeural
    Rate: normal
    Pitch: normal

  ALERT/URGENT mode (battery warning, error):
    Voice: en-GB-RyanNeural
    Rate: +15% (faster, urgent)
    Pitch: normal

  EXPLANATION mode (teaching, long answers):
    Voice: en-GB-RyanNeural
    Rate: -20% (slower, clearer)
    Pitch: normal

  STANDBY/WAKE mode:
    Voice: en-GB-RyanNeural
    Short acknowledgment only: "Online sir."

═══════════════════════════════════════════════════════════════
## SECTION 4: SPEECH RATE SCHEMATICS
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Dynamic Speech Rate

  Normal conversation:    rate = +0%   (default)
  Explaining something:   rate = -15%  (slower, clearer)
  Urgent alert:           rate = +20%  (faster, urgent)
  Reading long text:      rate = -10%  (slightly slower)
  Greeting/wake:          rate = +0%   (normal)
  Tired user detected:    rate = -20%  (softer, slower)
  Excited/good news:      rate = +10%  (slightly faster)

### edge-tts rate format:
  rate="+0%"   → normal
  rate="-15%"  → 15% slower
  rate="+20%"  → 20% faster

═══════════════════════════════════════════════════════════════
## SECTION 5: AUDIO CUES (SOUND EFFECTS)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Subtle Audio Cues

  Listening start:  short ascending beep (like Iron Man HUD)
  Response start:   subtle click/chime
  Task complete:    soft confirmation tone
  Error:            low warning tone
  Wake from standby: ascending power-on sound
  Going to standby:  descending power-off sound

  Implementation: winsound.Beep() for simple tones
  Or: pre-recorded .wav files (very small, <50KB each)

═══════════════════════════════════════════════════════════════
## SECTION 6: IMPLEMENTATION PLAN
═══════════════════════════════════════════════════════════════

### Files to modify/create:
  modules/voice.py → upgrade speak() to use edge-tts
  brain/hotword_detector.py → new file, standby mode
  modules/audio_cues.py → new file, sound effects

### edge-tts speak() upgrade:
  - Primary: edge-tts (neural, high quality)
  - Fallback: pyttsx3 (if no internet)
  - Cache: save generated audio to avoid re-generating same phrases
  - Common phrases pre-cached: "Yes sir", "Done sir", "On it sir", etc.

### Hotword detection loop:
  while in_standby:
      audio = listen(timeout=2)
      if "ultron" in audio or "hey ultron" in audio:
          wake_up()
          break

═══════════════════════════════════════════════════════════════
## SECTION 7: VOICE PERSONALITY MAPPING
═══════════════════════════════════════════════════════════════

### How voice changes with familiarity:

  LEVEL 1 (0-50 interactions) — FORMAL:
    "Yes sir, I'll handle that immediately."
    "Understood sir. Processing your request."
    "Right away sir."

  LEVEL 2 (50-200) — PROFESSIONAL:
    "Got it, on it."
    "Sure, let me handle that."
    "Done. Anything else?"

  LEVEL 3 (200-500) — FAMILIAR:
    "On it."
    "Sure thing."
    "Done. Want me to do anything else with that?"

  LEVEL 4 (500+) — COMPANION:
    Uses your name: "On it, [name]."
    References past: "Like last time, I'll..."
    Light humor when appropriate

═══════════════════════════════════════════════════════════════
## SECTION 8: WHAT TO BUILD
═══════════════════════════════════════════════════════════════

  [ ] Install edge-tts: pip install edge-tts
  [ ] Upgrade modules/voice.py → edge-tts primary, pyttsx3 fallback
  [ ] Build brain/hotword_detector.py → standby mode
  [ ] Add three-state system to ultron.py (active/standby/exit)
  [ ] Add dynamic speech rate based on context
  [ ] Add audio cues (winsound)
  [ ] Pre-cache common phrases for speed
  [ ] Test en-GB-RyanNeural voice
