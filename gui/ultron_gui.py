# ULTRON AI v2
"""
ULTRON AI v2 — Personal Intelligence System
Premium dark cyberpunk GUI — PyQt5
Run: python gui/ultron_gui.py
"""
import sys, math, random, threading, datetime, os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# ── Palette ────────────────────────────────────────────────────────────────────
BG0   = QColor(6,   4,  16)
BG1   = QColor(12,  8,  28)
BG2   = QColor(18, 12,  40)
BG3   = QColor(24, 16,  52)
PUR   = QColor(130, 40, 220)
PUR2  = QColor(160, 70, 255)
CYAN  = QColor(  0,210,255)
PINK  = QColor(210, 40,190)
BLUE  = QColor( 50, 90,255)
GREEN = QColor(  0,220,140)
GOLD  = QColor(255,190, 40)
WHITE = QColor(210,200,240)
DIM   = QColor( 80, 65,110)
GLASS = QColor( 22, 14, 50,180)

def rgba(c, a): r=QColor(c); r.setAlpha(a); return r

# ── Particle ───────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self,W,H):
        self.W,self.H=W,H; self.reset()
    def reset(self):
        self.x=random.uniform(0,self.W); self.y=random.uniform(0,self.H)
        self.vx=random.uniform(-0.2,0.2); self.vy=random.uniform(-0.4,-0.05)
        self.sz=random.uniform(1,2.5); self.a=random.randint(30,120)
        self.col=random.choice([PUR,CYAN,PINK,BLUE])
        self.life=random.uniform(0.6,1.0); self.decay=random.uniform(0.002,0.005)
    def tick(self):
        self.x+=self.vx; self.y+=self.vy; self.life-=self.decay
        self.a=int(self.life*120)
        if self.life<=0 or self.y<0 or not(0<=self.x<=self.W):
            self.reset(); self.y=self.H

# ── AI Core ────────────────────────────────────────────────────────────────────
class AICore(QWidget):
    STATUS_COLORS = {"IDLE":CYAN,"LISTENING":PINK,"PROCESSING":PUR2,"RESPONDING":GREEN,"OFFLINE":DIM}
    def __init__(self,p=None):
        super().__init__(p); self.setMinimumSize(280,280)
        self.angle=0.0; self.pulse=0.0; self.pdir=1; self.wave=0.0
        self.status="IDLE"; self.scol=CYAN; self.rings=[0.0,0.0,0.0]
        self.rspeeds=[0.7,-1.1,0.45]; self.nodes=[]
        for _ in range(18):
            a=random.uniform(0,2*math.pi); r=random.uniform(0.55,0.85)
            self.nodes.append([a,r,random.uniform(0,2*math.pi)])
        self.parts=[Particle(280,280) for _ in range(50)]
        for p in self.parts: p.y=random.uniform(0,280)
        t=QTimer(self); t.timeout.connect(self._tick); t.start(16)
    def set_status(self,s):
        self.status=s; self.scol=self.STATUS_COLORS.get(s,CYAN); self.update()
    def _tick(self):
        self.angle=(self.angle+0.4)%360; self.wave=(self.wave+0.025)%(2*math.pi)
        self.pulse+=0.018*self.pdir
        if self.pulse>=1: self.pdir=-1
        if self.pulse<=0: self.pdir=1
        for i in range(3): self.rings[i]=(self.rings[i]+self.rspeeds[i])%360
        for n in self.nodes: n[2]=(n[2]+0.008)%(2*math.pi)
        W,H=self.width(),self.height()
        for p in self.parts: p.W=W; p.H=H; p.tick()
        self.update()
    def paintEvent(self,ev):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W,H=self.width(),self.height(); cx,cy=W/2,H/2
        R=min(W,H)*0.33
        p.fillRect(0,0,W,H,BG0)
        # particles
        for pt in self.parts:
            c=QColor(pt.col); c.setAlpha(pt.a)
            p.setPen(Qt.NoPen); p.setBrush(c)
            p.drawEllipse(QPointF(pt.x,pt.y),pt.sz,pt.sz)
        # outer glow
        for i in range(6,0,-1):
            g=QRadialGradient(cx,cy,R+i*14)
            g.setColorAt(0,QColor(130,40,220,max(0,28-i*4)))
            g.setColorAt(1,QColor(0,0,0,0))
            p.setBrush(g); p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(cx,cy),R+i*14,R+i*14)
        # HUD rings
        cfgs=[(R*1.5,2,PUR,100,10,self.rings[0]),(R*1.3,1.5,CYAN,70,14,self.rings[1]),(R*1.72,1,PINK,50,7,self.rings[2])]
        for rr,pw,col,al,gap,ang in cfgs:
            c=QColor(col); c.setAlpha(al)
            p.setPen(QPen(c,pw,Qt.SolidLine,Qt.RoundCap)); p.setBrush(Qt.NoBrush)
            for s in range(0,360,gap*2):
                st=(s+ang)%360
                p.drawArc(QRectF(cx-rr,cy-rr,rr*2,rr*2),int(st*16),int(gap*16))
        # tick marks
        for i in range(48):
            ta=math.radians(i*7.5+self.angle*0.25)
            inn=R*1.45; out=R*(1.58 if i%4==0 else 1.52)
            c=QColor(CYAN if i%4==0 else PUR); c.setAlpha(90 if i%4==0 else 40)
            p.setPen(QPen(c,1.2))
            p.drawLine(QPointF(cx+inn*math.cos(ta),cy+inn*math.sin(ta)),QPointF(cx+out*math.cos(ta),cy+out*math.sin(ta)))
        # neural mesh
        mc=QColor(PUR); mc.setAlpha(45); p.setPen(QPen(mc,0.7)); p.setBrush(Qt.NoBrush)
        for lat in range(-80,90,18):
            lr=math.radians(lat); rr2=R*math.cos(lr); yp=cy+R*math.sin(lr)
            if rr2>0: p.drawEllipse(QPointF(cx,yp),rr2,rr2*0.28)
        for lon in range(0,180,18):
            lr=math.radians(lon+self.angle*0.15); path=QPainterPath(); first=True
            for lat in range(-90,91,5):
                la=math.radians(lat)
                x=cx+R*math.cos(la)*math.cos(lr); y=cy+R*math.sin(la)
                if first: path.moveTo(x,y); first=False
                else: path.lineTo(x,y)
            p.drawPath(path)
        # neural nodes + connections
        npos=[]
        for n in self.nodes:
            a=n[0]+n[2]; r=n[1]*R
            nx=cx+r*math.cos(a); ny=cy+r*math.sin(a)*0.6+cy*0.0
            ny=cy+(r*math.sin(a))*0.55
            npos.append((nx,ny))
        nc=QColor(CYAN); nc.setAlpha(25); p.setPen(QPen(nc,0.6))
        for i in range(len(npos)):
            for j in range(i+1,len(npos)):
                dx=npos[i][0]-npos[j][0]; dy=npos[i][1]-npos[j][1]
                if math.sqrt(dx*dx+dy*dy)<R*0.7:
                    p.drawLine(QPointF(*npos[i]),QPointF(*npos[j]))
        for nx,ny in npos:
            nc2=QColor(CYAN); nc2.setAlpha(120)
            p.setPen(Qt.NoPen); p.setBrush(nc2)
            p.drawEllipse(QPointF(nx,ny),2,2)
        # core sphere
        pr=R*(0.94+self.pulse*0.06)
        cg=QRadialGradient(cx-R*0.18,cy-R*0.18,pr)
        cg.setColorAt(0,QColor(170,90,255,210)); cg.setColorAt(0.4,QColor(90,30,190,160))
        cg.setColorAt(0.75,QColor(30,8,90,110)); cg.setColorAt(1,QColor(0,0,20,60))
        p.setBrush(cg); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(cx,cy),pr,pr)
        # status ring
        al=int(90+self.pulse*90); sc=QColor(self.scol); sc.setAlpha(al)
        p.setPen(QPen(sc,2.5)); p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(cx,cy),R*0.97,R*0.97)
        # energy wave
        wc=QColor(CYAN); wc.setAlpha(70); p.setPen(QPen(wc,1.5)); p.setBrush(Qt.NoBrush)
        wp=QPainterPath(); first=True
        for d in range(0,361,3):
            rd=math.radians(d); wv=math.sin(rd*4+self.wave)*R*0.07
            rx=(R+wv)*math.cos(rd); ry=(R+wv)*math.sin(rd)*0.38
            ar=math.radians(self.angle*0.08)
            px=cx+rx*math.cos(ar)-ry*math.sin(ar); py=cy+rx*math.sin(ar)+ry*math.cos(ar)
            if first: wp.moveTo(px,py); first=False
            else: wp.lineTo(px,py)
        p.drawPath(wp)
        # status label
        sc2=QColor(self.scol); p.setPen(sc2)
        f=QFont("Consolas",10,QFont.Bold); p.setFont(f)
        p.drawText(QRectF(cx-70,cy-12,140,24),Qt.AlignCenter,self.status)
        wc2=QColor(WHITE); wc2.setAlpha(80); p.setPen(wc2)
        f2=QFont("Consolas",7); p.setFont(f2)
        p.drawText(QRectF(cx-60,cy+16,120,16),Qt.AlignCenter,"ULTRON AI v2.0")
        p.end()

# ── Waveform ───────────────────────────────────────────────────────────────────
class Waveform(QWidget):
    def __init__(self,p=None):
        super().__init__(p); self.setFixedHeight(56)
        self.samples=[0.0]*140; self.active=False; self.phase=0.0
        t=QTimer(self); t.timeout.connect(self._tick); t.start(28)
    def set_active(self,v): self.active=v
    def _tick(self):
        self.phase+=0.12
        if self.active:
            for _ in range(2):
                self.samples.pop(0)
                self.samples.append(math.sin(self.phase)*random.uniform(0.2,0.95))
        else:
            self.samples.pop(0); self.samples.append(math.sin(self.phase)*0.04)
        self.update()
    def paintEvent(self,ev):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W,H=self.width(),self.height(); cy=H/2
        p.fillRect(0,0,W,H,BG1)
        # grid
        gc=QColor(DIM); gc.setAlpha(25); p.setPen(QPen(gc,1))
        for y in [H*0.25,H*0.5,H*0.75]: p.drawLine(0,int(y),W,int(y))
        # wave path
        n=len(self.samples); step=W/n
        path=QPainterPath()
        for i,s in enumerate(self.samples):
            x=i*step; y=cy-s*(H*0.42)
            if i==0: path.moveTo(x,y)
            else: path.lineTo(x,y)
        # glow
        if self.active:
            gc2=QColor(CYAN); gc2.setAlpha(22)
            p.setPen(QPen(gc2,7,Qt.SolidLine,Qt.RoundCap)); p.drawPath(path)
        # main line
        g=QLinearGradient(0,0,W,0)
        if self.active:
            g.setColorAt(0,PUR); g.setColorAt(0.5,CYAN); g.setColorAt(1,PINK)
        else:
            g.setColorAt(0,QColor(DIM)); g.setColorAt(1,QColor(DIM))
        p.setPen(QPen(QBrush(g),1.8,Qt.SolidLine,Qt.RoundCap)); p.drawPath(path)
        p.end()

# ── Metric Bar ─────────────────────────────────────────────────────────────────
class MetricBar(QWidget):
    def __init__(self,label,color=CYAN,p=None):
        super().__init__(p); self.label=label; self.color=color
        self.value=0.0; self.target=0.0; self.setFixedHeight(38)
        t=QTimer(self); t.timeout.connect(self._tick); t.start(50)
    def set_value(self,v): self.target=max(0.0,min(1.0,v))
    def _tick(self):
        diff=self.target-self.value
        if abs(diff)>0.001: self.value+=diff*0.12; self.update()
    def paintEvent(self,ev):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W,H=self.width(),self.height()
        p.fillRect(0,0,W,H,Qt.transparent)
        # label + value
        p.setPen(QColor(DIM)); f=QFont("Consolas",8); p.setFont(f)
        p.drawText(0,0,80,16,Qt.AlignLeft|Qt.AlignVCenter,self.label)
        vc=QColor(self.color)
        p.setPen(vc); f2=QFont("Consolas",8,QFont.Bold); p.setFont(f2)
        p.drawText(W-50,0,50,16,Qt.AlignRight|Qt.AlignVCenter,f"{int(self.value*100)}%")
        # track
        tc=QColor(BG3); p.setBrush(tc); p.setPen(Qt.NoPen)
        p.drawRoundedRect(0,20,W,10,5,5)
        # fill
        fw=int((W-2)*self.value)
        if fw>0:
            g=QLinearGradient(0,0,W,0)
            g.setColorAt(0,QColor(self.color)); g.setColorAt(1,QColor(CYAN))
            p.setBrush(g); p.drawRoundedRect(1,21,fw,8,4,4)
            # glow tip
            gc=QColor(self.color); gc.setAlpha(60)
            p.setBrush(gc); p.drawEllipse(QPointF(fw,25),6,6)
        p.end()

# ── Glass Card ─────────────────────────────────────────────────────────────────
class GlassCard(QFrame):
    def __init__(self,p=None):
        super().__init__(p)
        self.setStyleSheet("""
            QFrame{background:rgba(22,14,50,180);border:1px solid rgba(130,40,220,70);border-radius:14px;}
        """)
        sh=QGraphicsDropShadowEffect(); sh.setBlurRadius(24)
        sh.setColor(QColor(130,40,220,60)); sh.setOffset(0,0); self.setGraphicsEffect(sh)

# ── Quick Command Card ─────────────────────────────────────────────────────────
class CmdCard(QPushButton):
    def __init__(self,icon,title,cmd,p=None):
        super().__init__(p); self.icon_txt=icon; self.title=title; self.cmd=cmd
        self.setFixedHeight(72); self.setCursor(Qt.PointingHandCursor)
        self._hovered=False; self.setMouseTracking(True)
        self.setStyleSheet("background:transparent;border:none;")
    def enterEvent(self,e): self._hovered=True; self.update()
    def leaveEvent(self,e): self._hovered=False; self.update()
    def paintEvent(self,ev):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W,H=self.width(),self.height()
        # bg
        if self._hovered:
            bg=QColor(PUR); bg.setAlpha(50)
            border=QColor(CYAN); border.setAlpha(160)
            p.setBrush(bg)
        else:
            bg=QColor(BG2); bg.setAlpha(160)
            border=QColor(PUR); border.setAlpha(60)
            p.setBrush(bg)
        p.setPen(QPen(border,1.2)); p.drawRoundedRect(1,1,W-2,H-2,10,10)
        # icon
        f=QFont("Segoe UI Emoji",18); p.setFont(f)
        ic=QColor(CYAN if self._hovered else WHITE)
        p.setPen(ic); p.drawText(QRectF(0,0,50,H),Qt.AlignCenter,self.icon_txt)
        # title
        f2=QFont("Consolas",10,QFont.Bold if self._hovered else QFont.Normal)
        p.setFont(f2); tc=QColor(CYAN if self._hovered else WHITE)
        p.setPen(tc); p.drawText(QRectF(52,8,W-60,H//2-4),Qt.AlignLeft|Qt.AlignVCenter,self.title)
        # cmd hint
        f3=QFont("Consolas",8); p.setFont(f3)
        dc=QColor(DIM); p.setPen(dc)
        p.drawText(QRectF(52,H//2+2,W-60,H//2-6),Qt.AlignLeft|Qt.AlignVCenter,self.cmd)
        # hover glow line
        if self._hovered:
            gc=QColor(CYAN); gc.setAlpha(180)
            p.setPen(QPen(gc,2)); p.drawLine(1,H-2,W-1,H-2)
        p.end()

# ── Chat Bubble ────────────────────────────────────────────────────────────────
class ChatBubble(QWidget):
    def __init__(self,text,role="ultron",p=None):
        super().__init__(p); self.role=role; self.text=text
        self._opacity=0.0; self._anim=QPropertyAnimation(self,b"windowOpacity")
        layout=QHBoxLayout(self); layout.setContentsMargins(8,4,8,4)
        lbl=QLabel(text); lbl.setWordWrap(True); lbl.setMaximumWidth(520)
        if role=="ultron":
            lbl.setStyleSheet("""QLabel{color:#00d2ff;font-family:Consolas;font-size:12px;
                padding:10px 14px;background:rgba(18,8,45,200);
                border-radius:12px 12px 12px 2px;
                border:1px solid rgba(0,210,255,50);}""")
            pfx=QLabel("⬡"); pfx.setStyleSheet("color:#8228dc;font-size:15px;padding:0 5px;")
            pfx.setAlignment(Qt.AlignTop); layout.addWidget(pfx); layout.addWidget(lbl); layout.addStretch()
        else:
            lbl.setStyleSheet("""QLabel{color:#d8c8ff;font-family:Consolas;font-size:12px;
                padding:10px 14px;background:rgba(50,18,90,200);
                border-radius:12px 12px 2px 12px;
                border:1px solid rgba(130,40,220,50);}""")
            pfx=QLabel("◈"); pfx.setStyleSheet("color:#00d2ff;font-size:15px;padding:0 5px;")
            pfx.setAlignment(Qt.AlignTop); layout.addStretch(); layout.addWidget(lbl); layout.addWidget(pfx)
        # fade in
        eff=QGraphicsOpacityEffect(self); self.setGraphicsEffect(eff)
        anim=QPropertyAnimation(eff,b"opacity"); anim.setDuration(300)
        anim.setStartValue(0.0); anim.setEndValue(1.0); anim.start(QAbstractAnimation.DeleteWhenStopped)

# ── Sidebar Button ─────────────────────────────────────────────────────────────
class SideBtn(QPushButton):
    def __init__(self,icon,tip,p=None):
        super().__init__(p); self.icon_txt=icon; self.tip=tip
        self.active=False; self._hov=False
        self.setFixedSize(58,58); self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(tip); self.setStyleSheet("background:transparent;border:none;")
    def set_active(self,v): self.active=v; self.update()
    def enterEvent(self,e): self._hov=True; self.update()
    def leaveEvent(self,e): self._hov=False; self.update()
    def paintEvent(self,ev):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W,H=self.width(),self.height()
        if self.active:
            bg=QColor(PUR); bg.setAlpha(90)
            p.setBrush(bg); p.setPen(QPen(QColor(PUR2),1.5))
            p.drawRoundedRect(5,5,W-10,H-10,8,8)
        elif self._hov:
            bg=QColor(PUR); bg.setAlpha(35)
            p.setBrush(bg); p.setPen(QPen(QColor(PUR),0.8))
            p.drawRoundedRect(5,5,W-10,H-10,8,8)
        c=QColor(CYAN if self.active else (WHITE if self._hov else DIM))
        p.setPen(c); f=QFont("Segoe UI Emoji",17); p.setFont(f)
        p.drawText(QRectF(0,0,W,H),Qt.AlignCenter,self.icon_txt)
        if self.active:
            lc=QColor(CYAN); lc.setAlpha(220)
            p.setPen(QPen(lc,3,Qt.SolidLine,Qt.RoundCap))
            p.drawLine(W-3,12,W-3,H-12)
        p.end()

# ── Main Window ────────────────────────────────────────────────────────────────
class UltronV2(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ULTRON AI v2 — Personal Intelligence System")
        self.setMinimumSize(1280,780); self.resize(1480,880)
        self._setup_palette(); self._build(); self._start_timers()

    def _setup_palette(self):
        pal=QPalette()
        pal.setColor(QPalette.Window,BG0); pal.setColor(QPalette.WindowText,WHITE)
        pal.setColor(QPalette.Base,BG1); pal.setColor(QPalette.Text,WHITE)
        pal.setColor(QPalette.Button,BG1); pal.setColor(QPalette.ButtonText,WHITE)
        self.setPalette(pal)
        self.setStyleSheet("""
            QMainWindow{background:rgb(6,4,16);}
            QScrollArea{background:transparent;border:none;}
            QScrollBar:vertical{background:rgba(22,14,50,80);width:5px;border-radius:2px;}
            QScrollBar::handle:vertical{background:rgba(130,40,220,140);border-radius:2px;}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}
            QToolTip{background:rgba(22,14,50,230);color:#00d2ff;border:1px solid rgba(130,40,220,100);
                     font-family:Consolas;font-size:11px;padding:4px 8px;border-radius:6px;}
        """)

    def _build(self):
        cw=QWidget(); self.setCentralWidget(cw)
        root=QHBoxLayout(cw); root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        root.addWidget(self._sidebar())
        main=QWidget(); ml=QVBoxLayout(main); ml.setContentsMargins(0,0,0,0); ml.setSpacing(0)
        ml.addWidget(self._topbar())
        body=QHBoxLayout(); body.setContentsMargins(12,12,12,8); body.setSpacing(12)
        body.addWidget(self._left_panel())
        body.addWidget(self._center_panel(),stretch=1)
        body.addWidget(self._right_panel())
        ml.addLayout(body,stretch=1)
        ml.addWidget(self._bottom_bar())
        root.addWidget(main)

    def _sidebar(self):
        sb=QWidget(); sb.setFixedWidth(70)
        sb.setStyleSheet("QWidget{background:rgba(12,8,28,230);border-right:1px solid rgba(130,40,220,50);}")
        l=QVBoxLayout(sb); l.setContentsMargins(6,14,6,14); l.setSpacing(6)
        logo=QLabel("⬡"); logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("color:#8228dc;font-size:26px;padding:6px 0;")
        l.addWidget(logo)
        div=QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color:rgba(130,40,220,50);"); l.addWidget(div); l.addSpacing(6)
        self.sb_btns=[]
        for icon,tip in [("🏠","Home"),("🎙","Voice"),("⚡","Commands"),("🖥","System"),("🧠","Brain"),("⚙","Settings")]:
            b=SideBtn(icon,tip); b.clicked.connect(lambda _,t=tip:self._sb_click(t))
            l.addWidget(b,alignment=Qt.AlignCenter); self.sb_btns.append(b)
        self.sb_btns[0].set_active(True)
        l.addStretch()
        v=QLabel("v2"); v.setAlignment(Qt.AlignCenter)
        v.setStyleSheet("color:rgba(130,40,220,100);font-size:8px;font-family:Consolas;"); l.addWidget(v)
        return sb

    def _topbar(self):
        bar=QWidget(); bar.setFixedHeight(50)
        bar.setStyleSheet("QWidget{background:rgba(12,8,28,210);border-bottom:1px solid rgba(130,40,220,55);}")
        l=QHBoxLayout(bar); l.setContentsMargins(18,0,18,0)
        title=QLabel("ULTRON AI")
        title.setStyleSheet("color:#8228dc;font-family:Consolas;font-size:17px;font-weight:bold;letter-spacing:5px;")
        l.addWidget(title)
        sub=QLabel("Personal Intelligence System")
        sub.setStyleSheet("color:rgba(130,40,220,110);font-family:Consolas;font-size:9px;margin-left:10px;")
        l.addWidget(sub); l.addStretch()
        self.clock_lbl=QLabel()
        self.clock_lbl.setStyleSheet("color:#00d2ff;font-family:Consolas;font-size:12px;")
        l.addWidget(self.clock_lbl); l.addSpacing(20)
        self.status_lbl=QLabel("● IDLE")
        self.status_lbl.setStyleSheet("color:#00d2ff;font-family:Consolas;font-size:11px;")
        l.addWidget(self.status_lbl)
        return bar

    def _left_panel(self):
        panel=GlassCard(); panel.setFixedWidth(320)
        l=QVBoxLayout(panel); l.setContentsMargins(14,14,14,14); l.setSpacing(12)
        self.core=AICore(); l.addWidget(self.core,alignment=Qt.AlignCenter)
        # divider
        d=QFrame(); d.setFrameShape(QFrame.HLine)
        d.setStyleSheet("color:rgba(130,40,220,40);"); l.addWidget(d)
        # stats
        self.stat_vals={}
        for key,col,init in [("KNOWLEDGE",CYAN,"0 facts"),("MOOD",PINK,"Neutral"),
                              ("ENERGY",GREEN,"100%"),("BOND",PUR2,"0%"),("UPTIME",GOLD,"00:00:00")]:
            row=QWidget(); rl=QHBoxLayout(row); rl.setContentsMargins(2,1,2,1)
            kl=QLabel(key); kl.setStyleSheet(f"color:rgba(130,40,220,170);font-family:Consolas;font-size:9px;letter-spacing:1px;")
            vl=QLabel(init); vl.setStyleSheet(f"color:{self._qcss(col)};font-family:Consolas;font-size:10px;font-weight:bold;")
            vl.setAlignment(Qt.AlignRight)
            rl.addWidget(kl); rl.addStretch(); rl.addWidget(vl)
            l.addWidget(row); self.stat_vals[key]=vl
        d2=QFrame(); d2.setFrameShape(QFrame.HLine)
        d2.setStyleSheet("color:rgba(130,40,220,40);"); l.addWidget(d2)
        # metric bars
        self.bars={}
        for name,col in [("CPU",CYAN),("RAM",PUR2),("DISK",PINK)]:
            mb=MetricBar(name,col); l.addWidget(mb); self.bars[name]=mb
        # brain activity mini label
        bal=QLabel("BRAIN ACTIVITY"); bal.setStyleSheet("color:rgba(130,40,220,120);font-family:Consolas;font-size:8px;letter-spacing:2px;")
        l.addWidget(bal)
        self.brain_bar=MetricBar("NEURAL",PUR2); l.addWidget(self.brain_bar)
        l.addStretch()
        return panel

    def _qcss(self,c):
        return f"rgb({c.red()},{c.green()},{c.blue()})"

    def _center_panel(self):
        panel=GlassCard(); l=QVBoxLayout(panel); l.setContentsMargins(0,0,0,0); l.setSpacing(0)
        # header
        hdr=QWidget(); hdr.setFixedHeight(40)
        hdr.setStyleSheet("background:rgba(130,40,220,18);border-bottom:1px solid rgba(130,40,220,40);border-radius:0;")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(14,0,14,0)
        ht=QLabel("CONVERSATION"); ht.setStyleSheet("color:rgba(130,40,220,190);font-family:Consolas;font-size:9px;letter-spacing:3px;")
        hl.addWidget(ht); hl.addStretch()
        clr=QPushButton("CLEAR"); clr.setStyleSheet("""
            QPushButton{color:rgba(130,40,220,140);background:transparent;
            border:1px solid rgba(130,40,220,50);border-radius:4px;
            font-family:Consolas;font-size:9px;padding:2px 8px;}
            QPushButton:hover{background:rgba(130,40,220,30);color:#00d2ff;}""")
        clr.clicked.connect(self._clear_chat); hl.addWidget(clr)
        l.addWidget(hdr)
        # scroll
        self.chat_scroll=QScrollArea(); self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setStyleSheet("background:transparent;border:none;")
        self.chat_cont=QWidget(); self.chat_lay=QVBoxLayout(self.chat_cont)
        self.chat_lay.setContentsMargins(10,10,10,10); self.chat_lay.setSpacing(8)
        self.chat_lay.addStretch(); self.chat_scroll.setWidget(self.chat_cont)
        l.addWidget(self.chat_scroll,stretch=1)
        self._add_msg("ULTRON v2 online. All systems operational. Neural core active. How can I assist you sir?","ultron")
        return panel

    def _right_panel(self):
        panel=GlassCard(); panel.setFixedWidth(250)
        l=QVBoxLayout(panel); l.setContentsMargins(12,12,12,12); l.setSpacing(8)
        lbl=QLabel("QUICK COMMANDS")
        lbl.setStyleSheet("color:rgba(130,40,220,170);font-family:Consolas;font-size:9px;letter-spacing:2px;")
        l.addWidget(lbl)
        cmds=[("🌤","Weather","weather in my city"),("📰","Headlines","latest news"),
              ("��","System","system report"),("🧠","Brain","brain status"),
              ("⏰","Time","what time is it"),("🔋","Battery","battery status"),
              ("🎵","Music","play music"),("😄","Joke","tell me a joke"),
              ("🔍","Research","research"),("💊","Medical","medical info"),
              ("💰","Finance","finance info"),("🧘","Psychology","psychology")]
        for icon,title,cmd in cmds:
            c=CmdCard(icon,title,cmd); c.clicked.connect(lambda _,x=cmd:self._send_cmd(x))
            l.addWidget(c)
        l.addStretch()
        # sys info
        d=QFrame(); d.setFrameShape(QFrame.HLine)
        d.setStyleSheet("color:rgba(130,40,220,40);"); l.addWidget(d)
        self.sys_lbl=QLabel("CPU: --  RAM: --  Disk: --")
        self.sys_lbl.setStyleSheet("color:rgba(0,210,255,130);font-family:Consolas;font-size:9px;line-height:1.8;")
        self.sys_lbl.setWordWrap(True); l.addWidget(self.sys_lbl)
        return panel

    def _bottom_bar(self):
        bar=QWidget(); bar.setFixedHeight(116)
        bar.setStyleSheet("QWidget{background:rgba(12,8,28,210);border-top:1px solid rgba(130,40,220,55);}")
        l=QVBoxLayout(bar); l.setContentsMargins(14,6,14,10); l.setSpacing(6)
        self.wave=Waveform(); l.addWidget(self.wave)
        row=QHBoxLayout(); row.setSpacing(8)
        self.inp=QLineEdit(); self.inp.setPlaceholderText("Type a command or speak to ULTRON...")
        self.inp.setStyleSheet("""QLineEdit{background:rgba(22,14,50,190);color:#d8c8ff;
            border:1px solid rgba(130,40,220,90);border-radius:10px;
            font-family:Consolas;font-size:13px;padding:9px 16px;}
            QLineEdit:focus{border-color:rgba(0,210,255,170);background:rgba(30,18,70,210);}""")
        self.inp.returnPressed.connect(self._on_send); row.addWidget(self.inp)
        send=QPushButton("SEND  ▶"); send.setFixedSize(96,40)
        send.setStyleSheet("""QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 rgba(130,40,220,210),stop:1 rgba(0,120,255,210));
            color:white;border:none;border-radius:10px;font-family:Consolas;font-size:11px;font-weight:bold;}
            QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 rgba(160,70,255,230),stop:1 rgba(0,160,255,230));}
            QPushButton:pressed{background:rgba(90,20,160,200);}""")
        send.clicked.connect(self._on_send); row.addWidget(send)
        self.mic_btn=QPushButton("🎙"); self.mic_btn.setFixedSize(40,40); self.mic_btn.setCheckable(True)
        self.mic_btn.setStyleSheet("""QPushButton{background:rgba(22,14,50,190);
            border:1px solid rgba(130,40,220,90);border-radius:10px;font-size:17px;}
            QPushButton:checked{background:rgba(210,40,190,110);border-color:rgba(210,40,190,200);}
            QPushButton:hover{background:rgba(130,40,220,70);}""")
        self.mic_btn.toggled.connect(self._toggle_mic); row.addWidget(self.mic_btn)
        l.addLayout(row)
        return bar

    def _left_panel(self):
        panel=GlassCard(); panel.setFixedWidth(320)
        l=QVBoxLayout(panel); l.setContentsMargins(12,12,12,12); l.setSpacing(10)
        self.core=AICore(); l.addWidget(self.core,alignment=Qt.AlignCenter)
        # divider
        d=QFrame(); d.setFrameShape(QFrame.HLine)
        d.setStyleSheet("color:rgba(130,40,220,40);"); l.addWidget(d)
        # stats
        self.stat_vals={}
        for key,col,init in [("KNOWLEDGE",CYAN,"0 facts"),("MOOD",PINK,"Neutral"),
                              ("ENERGY",GREEN,"100%"),("BOND",PUR2,"0%"),("UPTIME",GOLD,"00:00:00")]:
            row=QWidget(); rl=QHBoxLayout(row); rl.setContentsMargins(4,1,4,1)
            kl=QLabel(key); kl.setStyleSheet(f"color:rgba(130,40,220,160);font-family:Consolas;font-size:9px;letter-spacing:1px;")
            vl=QLabel(init); vl.setStyleSheet(f"color:{self._qcss(col)};font-family:Consolas;font-size:9px;font-weight:bold;")
            vl.setAlignment(Qt.AlignRight)
            rl.addWidget(kl); rl.addStretch(); rl.addWidget(vl)
            l.addWidget(row); self.stat_vals[key]=vl
        d2=QFrame(); d2.setFrameShape(QFrame.HLine)
        d2.setStyleSheet("color:rgba(130,40,220,40);"); l.addWidget(d2)
        # metric bars
        lbl2=QLabel("SYSTEM METRICS")
        lbl2.setStyleSheet("color:rgba(130,40,220,150);font-family:Consolas;font-size:8px;letter-spacing:2px;")
        l.addWidget(lbl2)
        self.cpu_bar=MetricBar("CPU",CYAN); l.addWidget(self.cpu_bar)
        self.ram_bar=MetricBar("RAM",PUR2); l.addWidget(self.ram_bar)
        self.dsk_bar=MetricBar("DISK",PINK); l.addWidget(self.dsk_bar)
        # brain activity mini label
        lbl3=QLabel("BRAIN ACTIVITY")
        lbl3.setStyleSheet("color:rgba(130,40,220,150);font-family:Consolas;font-size:8px;letter-spacing:2px;margin-top:4px;")
        l.addWidget(lbl3)
        self.brain_lbl=QLabel("● Idle — 0 facts loaded")
        self.brain_lbl.setStyleSheet("color:rgba(0,210,255,130);font-family:Consolas;font-size:9px;")
        self.brain_lbl.setWordWrap(True); l.addWidget(self.brain_lbl)
        l.addStretch()
        return panel

    def _qcss(self,c):
        return f"rgb({c.red()},{c.green()},{c.blue()})"

    def _center_panel(self):
        panel=GlassCard()
        l=QVBoxLayout(panel); l.setContentsMargins(0,0,0,0); l.setSpacing(0)
        # header
        hdr=QWidget(); hdr.setFixedHeight(40)
        hdr.setStyleSheet("background:rgba(130,40,220,18);border-bottom:1px solid rgba(130,40,220,40);border-radius:0;")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(14,0,14,0)
        hl.addWidget(self._hdr_lbl("CONVERSATION"))
        hl.addStretch()
        # status dots
        for col in ["#00d2ff","#8228dc","rgba(130,40,220,40)"]:
            dot=QLabel("●"); dot.setStyleSheet(f"color:{col};font-size:10px;padding:0 2px;")
            hl.addWidget(dot)
        hl.addSpacing(8)
        clr=QPushButton("CLEAR")
        clr.setStyleSheet("""QPushButton{color:rgba(130,40,220,140);background:transparent;
            border:1px solid rgba(130,40,220,50);border-radius:4px;
            font-family:Consolas;font-size:8px;padding:2px 8px;}
            QPushButton:hover{background:rgba(130,40,220,30);color:#00d2ff;}""")
        clr.clicked.connect(self._clear_chat); hl.addWidget(clr)
        l.addWidget(hdr)
        # scroll
        self.chat_scroll=QScrollArea(); self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setStyleSheet("background:transparent;border:none;")
        self.chat_w=QWidget(); self.chat_l=QVBoxLayout(self.chat_w)
        self.chat_l.setContentsMargins(10,10,10,10); self.chat_l.setSpacing(8)
        self.chat_l.addStretch(); self.chat_scroll.setWidget(self.chat_w)
        l.addWidget(self.chat_scroll,stretch=1)
        self._add_msg("ULTRON v2 online. All systems operational. Neural core active. How can I assist you sir?","ultron")
        return panel

    def _right_panel(self):
        panel=GlassCard(); panel.setFixedWidth(230)
        l=QVBoxLayout(panel); l.setContentsMargins(10,12,10,12); l.setSpacing(8)
        l.addWidget(self._hdr_lbl("QUICK COMMANDS"))
        cmds=[("🌤","Weather","weather in my city"),("��","Headlines","latest news"),
              ("💻","System","system report"),("🧠","Brain","brain status"),
              ("😄","Joke","tell me a joke"),("⏰","Time","what time is it"),
              ("🔋","Battery","battery status"),("🎵","Music","play music")]
        for icon,title,cmd in cmds:
            c=CmdCard(icon,title,cmd); c.clicked.connect(lambda _,x=cmd:self._send_cmd(x))
            l.addWidget(c)
        l.addStretch()
        l.addWidget(self._hdr_lbl("SYSTEM"))
        self.sys_lbl=QLabel("CPU: --  RAM: --  Disk: --")
        self.sys_lbl.setStyleSheet("color:rgba(0,210,255,130);font-family:Consolas;font-size:9px;line-height:1.8;")
        self.sys_lbl.setWordWrap(True); l.addWidget(self.sys_lbl)
        return panel

    def _hdr_lbl(self,txt):
        l=QLabel(txt)
        l.setStyleSheet("color:rgba(130,40,220,170);font-family:Consolas;font-size:8px;letter-spacing:2px;")
        return l

    def _bottom_bar(self):
        bar=QWidget(); bar.setFixedHeight(108)
        bar.setStyleSheet("QWidget{background:rgba(12,8,28,210);border-top:1px solid rgba(130,40,220,55);}")
        l=QVBoxLayout(bar); l.setContentsMargins(14,6,14,8); l.setSpacing(6)
        self.wave=Waveform(); l.addWidget(self.wave)
        row=QHBoxLayout(); row.setSpacing(8)
        self.inp=QLineEdit(); self.inp.setPlaceholderText("Type a command or speak to ULTRON...")
        self.inp.setStyleSheet("""QLineEdit{background:rgba(22,14,50,190);color:#d8c8ff;
            border:1px solid rgba(130,40,220,90);border-radius:9px;
            font-family:Consolas;font-size:13px;padding:8px 14px;}
            QLineEdit:focus{border-color:rgba(0,210,255,170);background:rgba(30,18,65,210);}""")
        self.inp.returnPressed.connect(self._on_send); row.addWidget(self.inp)
        send=QPushButton("SEND  ▶"); send.setFixedSize(96,38)
        send.setStyleSheet("""QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 rgba(130,40,220,200),stop:1 rgba(0,130,255,200));
            color:white;border:none;border-radius:9px;font-family:Consolas;font-size:11px;font-weight:bold;}
            QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 rgba(160,70,255,220),stop:1 rgba(0,170,255,220));}
            QPushButton:pressed{background:rgba(90,20,170,200);}""")
        send.clicked.connect(self._on_send); row.addWidget(send)
        self.mic_btn=QPushButton("🎙"); self.mic_btn.setFixedSize(38,38)
        self.mic_btn.setCheckable(True)
        self.mic_btn.setStyleSheet("""QPushButton{background:rgba(22,14,50,180);
            border:1px solid rgba(130,40,220,90);border-radius:9px;font-size:16px;}
            QPushButton:checked{background:rgba(210,40,190,100);border-color:rgba(210,40,190,200);}
            QPushButton:hover{background:rgba(130,40,220,70);}""")
        self.mic_btn.toggled.connect(self._toggle_mic); row.addWidget(self.mic_btn)
        l.addLayout(row)
        return bar

    # ── Logic ──────────────────────────────────────────────────────────────────
    def _start_timers(self):
        self._start=datetime.datetime.now()
        self._clock=QTimer(self); self._clock.timeout.connect(self._tick_clock); self._clock.start(1000)
        self._sys_t=QTimer(self); self._sys_t.timeout.connect(self._tick_sys); self._sys_t.start(4000)
        self._brain_t=QTimer(self); self._brain_t.timeout.connect(self._tick_brain); self._brain_t.start(8000)
        self._tick_clock(); self._tick_sys(); self._tick_brain()

    def _tick_clock(self):
        now=datetime.datetime.now()
        self.clock_lbl.setText(now.strftime("%H:%M:%S   %d %b %Y"))
        up=datetime.datetime.now()-self._start
        h,r=divmod(int(up.total_seconds()),3600); m,s=divmod(r,60)
        if "UPTIME" in self.stat_vals: self.stat_vals["UPTIME"].setText(f"{h:02d}:{m:02d}:{s:02d}")

    def _tick_sys(self):
        try:
            import psutil
            cpu=psutil.cpu_percent(interval=0)
            mem=psutil.virtual_memory()
            dsk=psutil.disk_usage("/")
            self.cpu_bar.set_value(cpu/100)
            self.ram_bar.set_value(mem.percent/100)
            self.dsk_bar.set_value(dsk.percent/100)
            self.sys_lbl.setText(f"CPU: {cpu:.0f}%   RAM: {mem.percent:.0f}%\nDisk: {dsk.percent:.0f}%   Free: {dsk.free//1024**3}GB")
        except Exception:
            pass

    def _tick_brain(self):
        try:
            import sys as _sys; _sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from brain.knowledge import total_facts
            from brain.emotions import get_mood,get_energy,get_bond
            n=total_facts()
            self.stat_vals["KNOWLEDGE"].setText(f"{n} facts")
            self.stat_vals["MOOD"].setText(get_mood().title())
            self.stat_vals["ENERGY"].setText(f"{get_energy()}%")
            self.stat_vals["BOND"].setText(f"{get_bond():.0f}%")
            self.brain_lbl.setText(f"● Active — {n} facts | mood: {get_mood()}")
        except Exception:
            self.brain_lbl.setText("● Initializing brain...")

    def _sb_click(self,tip):
        for b in self.sb_btns: b.set_active(b.tip==tip)

    def _add_msg(self,text,role="ultron"):
        bubble=ChatBubble(text,role)
        self.chat_l.insertWidget(self.chat_l.count()-1,bubble)
        QTimer.singleShot(60,lambda:self.chat_scroll.verticalScrollBar().setValue(
            self.chat_scroll.verticalScrollBar().maximum()))

    def _clear_chat(self):
        while self.chat_l.count()>1:
            item=self.chat_l.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        self._add_msg("Chat cleared. Ready sir.","ultron")

    def _set_status(self,s,col_css):
        self.status_lbl.setText(f"● {s}")
        self.status_lbl.setStyleSheet(f"color:{col_css};font-family:Consolas;font-size:11px;")
        self.core.set_status(s)

    def _on_send(self):
        text=self.inp.text().strip()
        if not text: return
        self.inp.clear(); self._add_msg(text,"user")
        self._set_status("PROCESSING","#8228dc")
        QTimer.singleShot(80,lambda:self._run_cmd(text))

    def _send_cmd(self,cmd):
        self.inp.setText(cmd); self._on_send()

    def _run_cmd(self,text):
        captured=[]
        def _worker():
            try:
                import sys as _sys
                _sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                import modules.voice as _v
                _orig=_v.speak
                def _cap(t): captured.append(str(t))
                _v.speak=_cap
                from ultron import _handle_single
                _handle_single(text)
                _v.speak=_orig
            except Exception as e:
                captured.append(f"Command processed: {text}")
            resp=" ".join(captured) if captured else f"Executed: {text}"
            QTimer.singleShot(0,lambda:self._on_resp(resp))
        threading.Thread(target=_worker,daemon=True).start()

    def _on_resp(self,resp):
        self._add_msg(resp,"ultron")
        self._set_status("IDLE","#00d2ff")
        self._tick_brain()

    def _toggle_mic(self,on):
        self.wave.set_active(on)
        if on:
            self._set_status("LISTENING","#d228be")
            threading.Thread(target=self._listen_voice,daemon=True).start()
        else:
            self._set_status("IDLE","#00d2ff")

    def _listen_voice(self):
        try:
            import sys as _sys
            _sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from modules.voice import listen
            result=listen()
            if result and result!="none":
                QTimer.singleShot(0,lambda:self._on_voice(result))
            else:
                QTimer.singleShot(0,lambda:self.mic_btn.setChecked(False))
        except Exception:
            QTimer.singleShot(0,lambda:self.mic_btn.setChecked(False))

    def _on_voice(self,text):
        self.mic_btn.setChecked(False)
        self.inp.setText(text); self._on_send()


# ── Launch ─────────────────────────────────────────────────────────────────────
def launch():
    app=QApplication(sys.argv)
    app.setApplicationName("ULTRON AI v2")
    app.setStyle("Fusion")
    win=UltronV2(); win.show()
    sys.exit(app.exec_())

if __name__=="__main__":
    launch()
