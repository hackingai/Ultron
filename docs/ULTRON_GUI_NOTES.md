# ULTRON AI — GUI Discussion Notes
# Date: Session in progress
# Status: ACTIVE

═══════════════════════════════════════════════════════════════
## SECTION 1: THE CORE PHILOSOPHY (MOST IMPORTANT)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Voice-First, Screen-Second

The GUI is NOT a chat interface.
The GUI is NOT a dashboard.
The GUI is an AMBIENT PRESENCE.

Like Jarvis — you don't look at a screen to talk to Jarvis.
You just talk. The screen is there to FEEL the intelligence,
not to read information from it.

RULE: Nothing should be displayed as text unless emergency.
RULE: Everything communicates through MOTION, LIGHT, ENERGY.
RULE: The orb IS Ultron. It breathes, reacts, lives.

═══════════════════════════════════════════════════════════════
## SECTION 2: WHAT OTHER AIs DO (RESEARCH)
═══════════════════════════════════════════════════════════════

### ChatGPT Voice Mode:
  - Blue animated orb, fullscreen
  - Orb pulses when speaking, breathes when idle
  - No text displayed during voice mode
  - Simple, clean, ambient
  - PROBLEM: Too simple, no personality, generic blue blob

### Apple Siri (Vision Pro):
  - Glass orb with glowing waveform
  - Wraps around screen edges with color
  - Reacts to voice amplitude
  - PROBLEM: Too Apple-branded, too soft, no power

### Google Assistant:
  - Colored wave at bottom of screen
  - Simple 4-color wave animation
  - PROBLEM: Too corporate, no soul

### ElevenLabs Orb:
  - Three.js audio-reactive orb
  - Changes shape with voice frequency
  - PROBLEM: Too generic, no character

### What ALL of them get wrong:
  - They look like products, not intelligences
  - They're calm when they should be POWERFUL
  - They show text when they should show ENERGY
  - They feel like apps, not like a living mind

### What Ultron should be DIFFERENT:
  - Dark, powerful, domineering presence
  - The orb feels ALIVE — not animated, ALIVE
  - Energy flows through it like a living thing
  - When it speaks — the whole screen REACTS
  - When it thinks — you can SEE it thinking
  - When it's idle — it's still WATCHING, still PRESENT

═══════════════════════════════════════════════════════════════
## SECTION 3: THE VISUAL DESIGN (DECIDED)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Full Screen, No UI Elements

WHAT YOU SEE:
  - Pure black background
  - The plasma orb — center of screen, large, dominant
  - Flowing energy waves behind it (like the reference images)
  - Floating particles — subtle, always moving
  - NO buttons, NO text, NO panels, NO menus

WHAT COMMUNICATES STATE:
  IDLE:
    - Orb slowly rotates, breathes gently
    - Particles drift slowly
    - Waves flow calmly
    - Color: deep purple/blue

  LISTENING:
    - Orb pulses with mic input amplitude
    - Waves intensify, react to voice frequency
    - Particles accelerate slightly
    - Color: shifts toward cyan/electric blue
    - Subtle ripple effect from center

  THINKING/PROCESSING:
    - Orb rotates faster
    - Internal plasma churns more intensely
    - HUD rings spin faster
    - Particles swirl inward
    - Color: purple intensifies

  SPEAKING/RESPONDING:
    - Orb expands and contracts with speech rhythm
    - Waves react to TTS audio frequency
    - Particles burst outward
    - Color: shifts to orange/red (Ultron's power color)
    - Energy arcs visible on surface

  STANDBY (hotword only):
    - Orb very dim, barely visible
    - Slow heartbeat pulse
    - Minimal particles
    - Color: dark purple, almost black

  ALERT/URGENT:
    - Orb flashes
    - Waves spike dramatically
    - Color: red warning pulse

### ✅ DECIDED: The Orb Design
  Based on trmp.html (our existing Three.js orb):
  - Plasma fluid core (GLSL shader — already built)
  - 80,000 point wavy shell (already built)
  - 3 orbit rings — cyan, magenta, blue (already built)
  - UnrealBloomPass glow (already built)
  - ADD: Audio reactivity (mic amplitude → orb deformation)
  - ADD: State-based color shifting
  - ADD: Speech waveform visualization on surface

### ✅ DECIDED: Background
  - Flowing energy waves (like reference image 3)
  - Purple → blue → magenta gradient waves
  - Subtle scan lines (very faint)
  - Particle field (floating dots)
  - NO static elements — everything moves

═══════════════════════════════════════════════════════════════
## SECTION 4: EMERGENCY CHAT (MINIMAL)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Chat Only When Necessary

Trigger: User presses a key (e.g. Tab or /) OR says "show chat"
What appears:
  - Minimal glass panel slides in from right
  - Semi-transparent, blurred background
  - Shows last 5 exchanges only
  - Input field at bottom
  - Disappears after 10 seconds of inactivity
  - OR user says "hide chat" / presses Escape

Design:
  - No borders, just blur + transparency
  - Monospace font, small
  - Ultron messages: cyan text
  - User messages: white text
  - No avatars, no timestamps, no buttons

═══════════════════════════════════════════════════════════════
## SECTION 5: AUDIO REACTIVITY (KEY FEATURE)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Orb Reacts to BOTH Mic AND Speaker

MIC REACTIVITY (listening):
  - Web Audio API → AnalyserNode → frequency data
  - Map frequency amplitude → orb deformation
  - Low frequency → orb expands
  - High frequency → surface ripples
  - Silence → orb returns to idle

SPEAKER REACTIVITY (speaking):
  - When edge-tts plays audio → capture output
  - Map speech rhythm → orb pulse
  - Consonants → sharp spikes
  - Vowels → smooth swells
  - Silence between words → brief contraction

IMPLEMENTATION:
  - Web Audio API (built into browser, no library)
  - AudioContext → createAnalyser → getByteFrequencyData
  - Pass frequency array to Three.js shader as uniform
  - Shader deforms sphere geometry based on frequency

═══════════════════════════════════════════════════════════════
## SECTION 6: STATE COMMUNICATION WITHOUT TEXT
═══════════════════════════════════════════════════════════════

### How Ultron communicates state visually:

  WHAT IT'S DOING → HOW IT LOOKS
  ─────────────────────────────────────────────
  Idle             → Slow breathing orb, calm waves
  Listening        → Orb pulses with your voice
  Thinking         → Faster rotation, churning plasma
  Speaking         → Orb expands/contracts with speech
  Learning         → Subtle particle spiral inward
  Alert            → Red flash, wave spike
  Standby          → Dim heartbeat, almost invisible
  Wake up          → Power-on animation, orb expands
  Shutdown         → Orb contracts to point, disappears

  NO TEXT NEEDED. You know what it's doing by watching it.

═══════════════════════════════════════════════════════════════
## SECTION 7: TECHNICAL STACK (DECIDED)
═══════════════════════════════════════════════════════════════

### Frontend:
  - Pure HTML + CSS + JavaScript
  - Three.js (already using in trmp.html)
  - WebGL shaders (GLSL — already have plasma shader)
  - Web Audio API (for mic + speaker reactivity)
  - UnrealBloomPass (already have)
  - NO React, NO Vue, NO framework — pure speed

### Backend connection:
  - Flask server (already built in server.py)
  - WebSocket for real-time state updates
  - OR simple polling every 100ms
  - State: idle/listening/thinking/speaking/standby

### File structure:
  ultron/gui/web/
    ultron_final.html  ← single file, everything inline
    (no separate CSS/JS files needed)

═══════════════════════════════════════════════════════════════
## SECTION 8: WHAT MAKES IT ULTRON (NOT JARVIS)
═══════════════════════════════════════════════════════════════

### Jarvis feels:
  - Helpful, warm, British butler
  - Blue, clean, organized
  - Serves Tony

### Ultron feels:
  - Powerful, domineering, intelligent
  - Dark, deep purple/red, chaotic energy
  - Has its OWN agenda
  - The orb doesn't just react — it DOMINATES the screen
  - When it speaks — you feel it, not just hear it

### Visual differences:
  Jarvis UI: Clean lines, organized panels, blue
  Ultron UI: Organic chaos, plasma energy, dark purple/red
              No panels, no structure — pure energy

═══════════════════════════════════════════════════════════════
## SECTION 9: BUILD PLAN
═══════════════════════════════════════════════════════════════

  Phase 1 — Core Visual (build now):
    [ ] Full-screen orb (use trmp.html as base — already done)
    [ ] Background energy waves (already in app.js)
    [ ] Particle field (already in app.js)
    [ ] State-based color system (idle/listen/think/speak)
    [ ] Audio reactivity (Web Audio API → orb deformation)

  Phase 2 — State Communication:
    [ ] Flask WebSocket → push state to frontend
    [ ] Orb reacts to: idle/listening/thinking/speaking/standby
    [ ] Speech waveform on orb surface
    [ ] Wake/sleep animations

  Phase 3 — Emergency Chat:
    [ ] Minimal glass panel (keyboard trigger)
    [ ] Last 5 exchanges only
    [ ] Auto-hide after 10s
    [ ] Voice command to show/hide

  Phase 4 — Polish:
    [ ] Scan line effect (subtle)
    [ ] HUD ring tick marks (already have)
    [ ] Particle burst on wake
    [ ] Smooth state transitions

═══════════════════════════════════════════════════════════════
## SECTION 10: INSPIRATION REFERENCES
═══════════════════════════════════════════════════════════════

  Image 1 (plasma orb): Red/orange plasma core + cyan shell
    → This IS our orb (trmp.html already matches this)

  Image 2 (purple mesh sphere): Wavy mesh, pink dots, purple
    → Inspiration for shell shader variation

  Image 3 (energy waves): Purple/blue/magenta flowing waves
    → This IS our background (already in app.js)

  ChatGPT voice orb: Simple blue blob
    → We are MUCH better than this

  Apple Siri orb: Glass with waveform
    → Too soft, too Apple — ours is more powerful

  ElevenLabs orb: Audio-reactive Three.js
    → Good reference for audio reactivity implementation
