"""
ULTRON AI — Final GUI
PyQt5 + OpenGL + PyAudio

Visual:
  - Ref 2/3: Fluid animated plasma orb (cyan/magenta/purple)
             Dense dotted particle shell
             Tilted orbital rings
  - Ref 6:   Audio wave rings that expand outward when speaking/listening

States: idle / listening / thinking / speaking / standby
Run:    python gui/ultron_gui_final.py
"""

import sys
import math
import time
import random
import threading
import numpy as np

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
from PyQt5.QtCore    import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui     import (QPainter, QColor, QPen, QBrush,
                              QRadialGradient, QLinearGradient,
                              QFont, QPainterPath, QConicalGradient)

# ── Audio ──────────────────────────────────────────────────────────────────────
try:
    import pyaudio
    AUDIO_OK = True
except ImportError:
    AUDIO_OK = False


# ════════════════════════════════════════════════════════════════════════════════
# STATE MANAGER
# ════════════════════════════════════════════════════════════════════════════════
class StateManager(QObject):
    state_changed = pyqtSignal(str)

    STATES = ['idle', 'listening', 'thinking', 'speaking', 'standby']

    # Colors per state  (orb_inner, orb_outer, ring_color, wave_color)
    STATE_COLORS = {
        'idle':      ('#7b2ff7', '#00c6ff', '#00c6ff', '#7b2ff7'),
        'listening': ('#ff00cc', '#00d4ff', '#00d4ff', '#ff00cc'),
        'thinking':  ('#aa00ff', '#cc44ff', '#cc44ff', '#aa00ff'),
        'speaking':  ('#00c6ff', '#ffffff', '#00c6ff', '#ffffff'),
        'standby':   ('#1a0033', '#220044', '#110022', '#110022'),
    }

    def __init__(self):
        super().__init__()
        self._state = 'idle'
        self.audio_level = 0.0   # 0.0 – 1.0

    @property
    def state(self):
        return self._state

    def set_state(self, s):
        if s in self.STATES and s != self._state:
            self._state = s
            self.state_changed.emit(s)

    def colors(self):
        return self.STATE_COLORS.get(self._state, self.STATE_COLORS['idle'])


STATE = StateManager()


# ════════════════════════════════════════════════════════════════════════════════
# MIC MONITOR
# ════════════════════════════════════════════════════════════════════════════════
class MicMonitor(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.level = 0.0
        self._running = True

    def run(self):
        if not AUDIO_OK:
            return
        try:
            pa = pyaudio.PyAudio()
            stream = pa.open(format=pyaudio.paInt16, channels=1,
                             rate=16000, input=True, frames_per_buffer=512)
            while self._running:
                data = np.frombuffer(stream.read(512, exception_on_overflow=False),
                                     dtype=np.int16).astype(np.float32)
                rms = float(np.sqrt(np.mean(data ** 2))) / 32768.0
                self.level = min(1.0, rms * 8.0)
                time.sleep(0.02)
            stream.stop_stream(); stream.close(); pa.terminate()
        except Exception:
            pass

    def stop(self):
        self._running = False


# ════════════════════════════════════════════════════════════════════════════════
# PARTICLE  (background floating dots)
# ════════════════════════════════════════════════════════════════════════════════
class Particle:
    def __init__(self, W, H):
        self.W = W; self.H = H
        self.reset()

    def reset(self):
        self.x  = random.uniform(0, self.W)
        self.y  = random.uniform(0, self.H)
        self.vx = random.uniform(-0.15, 0.15)
        self.vy = random.uniform(-0.25, -0.05)
        self.r  = random.uniform(0.8, 2.2)
        self.a  = random.randint(20, 90)
        self.col = random.choice(['#00c6ff', '#7b2ff7', '#ff00cc', '#cc44ff'])

    def tick(self):
        self.x += self.vx; self.y += self.vy
        if self.y < 0 or self.x < 0 or self.x > self.W:
            self.reset(); self.y = self.H


# ════════════════════════════════════════════════════════════════════════════════
# AUDIO WAVE RING  (Reference 6 — expands outward)
# ════════════════════════════════════════════════════════════════════════════════
class WaveRing:
    def __init__(self, radius, color, speed=1.2, width=2.0):
        self.base_r = radius
        self.r      = radius
        self.color  = QColor(color)
        self.speed  = speed
        self.width  = width
        self.alpha  = 255
        self.alive  = True

    def tick(self, dt):
        self.r     += self.speed * dt * 60
        fade_ratio  = max(0, 1.0 - (self.r - self.base_r) / (self.base_r * 0.8))
        self.alpha  = int(fade_ratio * 200)
        if self.alpha <= 0:
            self.alive = False


# ════════════════════════════════════════════════════════════════════════════════
# MAIN CANVAS
# ════════════════════════════════════════════════════════════════════════════════
class OrbCanvas(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 600)
        self.setAttribute(Qt.WA_OpaquePaintEvent)

        # Time
        self._t      = 0.0
        self._last   = time.time()
        self._pulse  = 0.0
        self._pdir   = 1

        # Particles
        self._parts  = []

        # Orb rings (orbital paths)
        self._ring_angles = [0.0, 0.0, 0.0, 0.0]
        self._ring_speeds = [0.4, -0.65, 0.3, -0.5]

        # Audio wave rings (ref 6)
        self._wave_rings: list[WaveRing] = []
        self._wave_spawn_t = 0.0

        # Waveform samples
        self._wv_samples = [0.0] * 180
        self._wv_phase   = 0.0

        # Mic
        self._mic = MicMonitor()
        self._mic.start()

        # Timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)   # ~60 fps

    # ── Tick ──────────────────────────────────────────────────────────────────
    def _tick(self):
        now  = time.time()
        dt   = min(now - self._last, 0.05)
        self._last = now
        self._t   += dt

        # Pulse
        self._pulse += 0.022 * self._pdir
        if self._pulse >= 1: self._pdir = -1
        if self._pulse <= 0: self._pdir =  1

        # Ring angles
        state = STATE.state
        spd_mul = {'idle':1,'listening':2,'thinking':3,'speaking':2.2,'standby':0.3}.get(state,1)
        for i in range(4):
            self._ring_angles[i] += self._ring_speeds[i] * spd_mul * dt

        # Particles
        W, H = self.width(), self.height()
        if len(self._parts) < 100:
            for _ in range(100 - len(self._parts)):
                self._parts.append(Particle(W, H))
        for p in self._parts:
            p.W = W; p.H = H; p.tick()

        # Audio level
        if state in ('listening', 'speaking'):
            STATE.audio_level = self._mic.level
        else:
            STATE.audio_level *= 0.9

        # Waveform
        self._wv_phase += 0.09
        self._wv_samples.pop(0)
        al = STATE.audio_level
        if state in ('listening', 'speaking') and al > 0.01:
            v = (math.sin(self._wv_phase)*0.55
                 + math.sin(self._wv_phase*2.7)*0.28
                 + math.sin(self._wv_phase*0.5)*0.17) * (0.3 + al * 0.7)
        else:
            v = math.sin(self._wv_phase) * 0.03
        self._wv_samples.append(v)

        # Spawn audio wave rings (ref 6)
        if state in ('listening', 'speaking') and al > 0.05:
            self._wave_spawn_t += dt
            interval = max(0.08, 0.25 - al * 0.2)
            if self._wave_spawn_t >= interval:
                self._wave_spawn_t = 0
                cx, cy = W/2, H/2
                orb_r  = min(W, H) * 0.28
                colors = ['#00c6ff', '#cc44ff', '#00aaff']
                for i, c in enumerate(colors):
                    self._wave_rings.append(
                        WaveRing(orb_r + i*8, c,
                                 speed=1.8 + al*2.0 + i*0.4,
                                 width=2.5 - i*0.5)
                    )

        # Update wave rings
        for wr in self._wave_rings:
            wr.tick(dt)
        self._wave_rings = [wr for wr in self._wave_rings if wr.alive]

        self.update()

    # ── Paint ─────────────────────────────────────────────────────────────────
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        W, H = self.width(), self.height()
        cx, cy = W / 2, H / 2

        # ── Background ────────────────────────────────────────────────────────
        p.fillRect(0, 0, W, H, QColor('#000000'))

        # Subtle background gradient glow
        bg = QRadialGradient(cx, cy, min(W, H) * 0.7)
        bg.setColorAt(0,   QColor(30, 5, 60, 40))
        bg.setColorAt(0.5, QColor(10, 2, 30, 20))
        bg.setColorAt(1,   QColor(0,  0,  0,  0))
        p.setBrush(bg); p.setPen(Qt.NoPen)
        p.drawEllipse(int(cx - W*0.7), int(cy - H*0.7), int(W*1.4), int(H*1.4))

        # ── Particles ─────────────────────────────────────────────────────────
        for pt in self._parts:
            c = QColor(pt.col); c.setAlpha(pt.a)
            p.setBrush(c); p.setPen(Qt.NoPen)
            p.drawEllipse(int(pt.x - pt.r), int(pt.y - pt.r),
                          int(pt.r*2), int(pt.r*2))

        # ── Orb radius ────────────────────────────────────────────────────────
        state = STATE.state
        al    = STATE.audio_level
        base_r = min(W, H) * 0.28
        orb_r  = base_r * (1.0 + self._pulse * 0.04 + al * 0.06)

        inner_col, outer_col, ring_col, wave_col = STATE.colors()

        # ── Outer ambient glow ────────────────────────────────────────────────
        for i in range(6, 0, -1):
            g = QRadialGradient(cx, cy, orb_r + i * 22)
            c1 = QColor(outer_col); c1.setAlpha(max(0, 18 - i*2))
            c2 = QColor(0, 0, 0, 0)
            g.setColorAt(0, c1); g.setColorAt(1, c2)
            p.setBrush(g); p.setPen(Qt.NoPen)
            p.drawEllipse(int(cx - orb_r - i*22), int(cy - orb_r - i*22),
                          int((orb_r + i*22)*2), int((orb_r + i*22)*2))

        # ── Audio wave rings (Ref 6 — expanding outward) ──────────────────────
        for wr in self._wave_rings:
            c = QColor(wr.color); c.setAlpha(wr.alpha)
            pen = QPen(c, wr.width)
            p.setPen(pen); p.setBrush(Qt.NoBrush)
            p.drawEllipse(int(cx - wr.r), int(cy - wr.r),
                          int(wr.r*2), int(wr.r*2))

        # ── Orbital rings (Ref 2/3 — tilted electron orbits) ──────────────────
        ring_cfgs = [
            # (rx_scale, ry_scale, color, alpha, width, angle_idx)
            (1.85, 0.38, '#00c6ff', 160, 1.8, 0),   # large cyan, nearly flat
            (1.55, 0.55, '#cc44ff', 140, 1.5, 1),   # magenta, tilted
            (1.40, 0.62, '#dd22ff', 120, 1.3, 2),   # magenta, more tilted
            (2.10, 0.28, '#0099ff', 100, 1.2, 3),   # wide cyan, very flat
        ]
        for rx_s, ry_s, col, alpha, lw, ai in ring_cfgs:
            self._draw_dotted_ring(p, cx, cy, orb_r*rx_s, orb_r*ry_s,
                                   self._ring_angles[ai], col, alpha, lw)

        # ── Orb core (Ref 2/3 — fluid plasma) ────────────────────────────────
        self._draw_orb_core(p, cx, cy, orb_r, inner_col, outer_col)

        # ── Particle shell (Ref 2/3 — dense dotted stripes) ──────────────────
        self._draw_particle_shell(p, cx, cy, orb_r)

        # ── Status ring ───────────────────────────────────────────────────────
        sc = QColor(outer_col)
        sc.setAlpha(int(80 + self._pulse * 80))
        p.setPen(QPen(sc, 2.0)); p.setBrush(Qt.NoBrush)
        p.drawEllipse(int(cx - orb_r*0.97), int(cy - orb_r*0.97),
                      int(orb_r*0.97*2), int(orb_r*0.97*2))

        # ── Waveform (bottom) ─────────────────────────────────────────────────
        if state in ('listening', 'speaking'):
            self._draw_waveform(p, W, H)

        # ── Status label ──────────────────────────────────────────────────────
        self._draw_status(p, cx, cy, state, outer_col)

        p.end()

    # ── Dotted orbital ring ────────────────────────────────────────────────────
    def _draw_dotted_ring(self, p, cx, cy, rx, ry, angle_offset, color, alpha, lw):
        """Draw a dotted elliptical ring — like electron orbit."""
        c = QColor(color); c.setAlpha(alpha)
        p.setPen(Qt.NoPen); p.setBrush(c)
        dot_count = int(rx * 2.2)
        for i in range(dot_count):
            a = (i / dot_count) * math.pi * 2 + angle_offset
            x = cx + rx * math.cos(a)
            y = cy + ry * math.sin(a)
            # Vary dot size slightly
            sz = lw * (0.7 + 0.3 * math.sin(a * 3 + self._t))
            p.drawEllipse(int(x - sz), int(y - sz), int(sz*2), int(sz*2))

    # ── Orb core ───────────────────────────────────────────────────────────────
    def _draw_orb_core(self, p, cx, cy, r, inner_col, outer_col):
        """Fluid plasma orb — radial gradient with animated noise-like variation."""
        # Multiple layered gradients to simulate fluid plasma
        layers = [
            (r * 1.0, inner_col, 180),
            (r * 0.75, inner_col, 220),
            (r * 0.45, '#ffffff', 80),
        ]
        for radius, col, alpha in layers:
            # Slightly offset center for depth
            ox = cx - r * 0.12 * math.sin(self._t * 0.7)
            oy = cy - r * 0.10 * math.cos(self._t * 0.5)
            g = QRadialGradient(ox, oy, radius)
            c1 = QColor(col); c1.setAlpha(alpha)
            c2 = QColor(outer_col); c2.setAlpha(0)
            g.setColorAt(0, c1); g.setColorAt(1, c2)
            p.setBrush(g); p.setPen(Qt.NoPen)
            p.drawEllipse(int(cx - radius), int(cy - radius),
                          int(radius*2), int(radius*2))

        # Conical gradient for swirling plasma effect (Ref 2/3)
        cg = QConicalGradient(cx, cy, self._t * 25 % 360)
        cg.setColorAt(0.0,  QColor(inner_col[0:7] + 'aa' if len(inner_col)==7 else inner_col))
        cg.setColorAt(0.25, QColor(outer_col))
        cg.setColorAt(0.5,  QColor(inner_col))
        cg.setColorAt(0.75, QColor('#cc44ff'))
        cg.setColorAt(1.0,  QColor(inner_col))
        # Clip to circle
        path = QPainterPath()
        path.addEllipse(cx - r*0.9, cy - r*0.9, r*1.8, r*1.8)
        p.save()
        p.setClipPath(path)
        p.setBrush(cg); p.setPen(Qt.NoPen)
        p.setOpacity(0.35)
        p.drawEllipse(int(cx - r*0.9), int(cy - r*0.9), int(r*1.8), int(r*1.8))
        p.setOpacity(1.0)
        p.restore()

    # ── Particle shell ─────────────────────────────────────────────────────────
    def _draw_particle_shell(self, p, cx, cy, r):
        """Dense dotted striped shell — Ref 2/3 style."""
        shell_r = r * 1.05
        # Draw horizontal latitude stripes of dots
        lat_count = 28
        for li in range(lat_count):
            lat = -math.pi/2 + (li / (lat_count-1)) * math.pi
            ring_r = shell_r * math.cos(lat)
            ring_y = cy + shell_r * math.sin(lat)
            if ring_r < 2:
                continue
            # Number of dots proportional to ring circumference
            dot_n = max(8, int(ring_r * 2.8))
            for di in range(dot_n):
                a = (di / dot_n) * math.pi * 2 + self._t * 0.15 * (1 if li%2==0 else -1)
                x = cx + ring_r * math.cos(a)
                y = ring_y + ring_r * 0.02 * math.sin(a * 3)  # slight wave
                # Color: cyan at poles, pink at equator
                t_val = abs(math.sin(lat))
                r_c = int(0   + t_val * 200)
                g_c = int(180 + t_val * 30)
                b_c = int(255)
                alpha = int(120 + 60 * t_val)
                c = QColor(r_c, g_c, b_c, alpha)
                p.setBrush(c); p.setPen(Qt.NoPen)
                sz = 1.2 + 0.4 * t_val
                p.drawEllipse(int(x - sz), int(y - sz), int(sz*2), int(sz*2))

    # ── Waveform ───────────────────────────────────────────────────────────────
    def _draw_waveform(self, p, W, H):
        """Reference 6 style — multi-layer wave at bottom."""
        cy = H - 80
        n  = len(self._wv_samples)
        step = W / n

        layers = [
            ('#00c6ff', 2.5, 1.0),
            ('#cc44ff', 1.8, 0.75),
            ('#0099ff', 1.2, 0.5),
        ]
        for col, lw, amp in layers:
            path = QPainterPath()
            for i, s in enumerate(self._wv_samples):
                x = i * step
                y = cy - s * 55 * amp
                if i == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            # Glow
            gc = QColor(col); gc.setAlpha(25)
            p.setPen(QPen(gc, lw * 5)); p.drawPath(path)
            # Main line
            mc = QColor(col); mc.setAlpha(200)
            p.setPen(QPen(mc, lw)); p.drawPath(path)

    # ── Status label ───────────────────────────────────────────────────────────
    def _draw_status(self, p, cx, cy, state, color):
        c = QColor(color); c.setAlpha(160)
        p.setPen(c)
        f = QFont('Consolas', 10, QFont.Bold)
        p.setFont(f)
        p.drawText(int(cx - 60), int(cy + self.height()*0.32),
                   120, 20, Qt.AlignCenter, state.upper())
        # Sub label
        c2 = QColor(color); c2.setAlpha(70)
        p.setPen(c2)
        f2 = QFont('Consolas', 7)
        p.setFont(f2)
        p.drawText(int(cx - 80), int(cy + self.height()*0.32 + 18),
                   160, 16, Qt.AlignCenter, 'ULTRON AI v2.0')

    def closeEvent(self, e):
        self._mic.stop()
        super().closeEvent(e)


# ════════════════════════════════════════════════════════════════════════════════
# MAIN WINDOW
# ════════════════════════════════════════════════════════════════════════════════
class UltronWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('ULTRON AI')
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.showFullScreen()

        self.canvas = OrbCanvas(self)
        self.setCentralWidget(self.canvas)

        # Key bindings for testing
        # 1=idle 2=listening 3=thinking 4=speaking 5=standby  Esc=exit
        self.setFocusPolicy(Qt.StrongFocus)

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key_1:      STATE.set_state('idle')
        elif k == Qt.Key_2:    STATE.set_state('listening')
        elif k == Qt.Key_3:    STATE.set_state('thinking')
        elif k == Qt.Key_4:    STATE.set_state('speaking')
        elif k == Qt.Key_5:    STATE.set_state('standby')
        elif k == Qt.Key_Escape: self.close()

    # Allow dragging (in case not fullscreen)
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_pos = e.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.LeftButton and hasattr(self, '_drag_pos'):
            self.move(e.globalPos() - self._drag_pos)


# ════════════════════════════════════════════════════════════════════════════════
# PYTHON BRIDGE  (called from ultron.py)
# ════════════════════════════════════════════════════════════════════════════════
_app_instance = None
_win_instance = None

def launch_gui():
    """Launch GUI in a separate thread. Call from ultron.py."""
    global _app_instance, _win_instance
    _app_instance = QApplication.instance() or QApplication(sys.argv)
    _win_instance = UltronWindow()
    _app_instance.exec_()

def set_gui_state(state: str):
    """Called from ultron.py to update orb state."""
    if _win_instance:
        STATE.set_state(state)

def set_audio_level(level: float):
    """Called from ultron.py to push audio amplitude."""
    STATE.audio_level = max(0.0, min(1.0, level))


# ════════════════════════════════════════════════════════════════════════════════
# STANDALONE RUN
# ════════════════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print("""
  ULTRON AI GUI
  ─────────────────────────────
  Keys:
    1 → IDLE
    2 → LISTENING
    3 → THINKING
    4 → SPEAKING
    5 → STANDBY
    Esc → Exit
  ─────────────────────────────
""")
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    win = UltronWindow()
    sys.exit(app.exec_())
