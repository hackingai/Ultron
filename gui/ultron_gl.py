"""
ULTRON AI — ModernGL GUI  (matches Gemini reference image exactly)
Orb: purple/cyan plasma + dotted shell
Rings: cyan horizontal + magenta tilted orbits
Background: dark with circular halos + star particles
Bottom: 3-layer sine waveform (cyan/magenta/blue)
Wave rings: expanding circles on audio activity

Run:  python gui/ultron_gl.py
Keys: 1=idle 2=listening 3=thinking 4=speaking 5=standby  Esc=exit
"""

import sys, math, time, random, threading
import numpy as np
import pygame
import moderngl

try:
    import pyaudio
    AUDIO_OK = True
except ImportError:
    AUDIO_OK = False

# ══════════════════════════════════════════════════════════════════════════════
# SHADERS
# ══════════════════════════════════════════════════════════════════════════════

BG_VERT = """
#version 330
in vec2 in_pos;
out vec2 uv;
void main(){ uv=in_pos*0.5+0.5; gl_Position=vec4(in_pos,0.0,1.0); }
"""

BG_FRAG = """
#version 330
uniform float time;
uniform float audio;
uniform float aspect;
in vec2 uv;
out vec4 fragColor;
void main(){
    vec2 p = uv*2.0-1.0;
    p.x *= aspect;
    float d = length(p);
    vec3 col = vec3(0.0);

    // Smooth thin concentric halos matching image
    float r1 = 0.55; // Inner purple
    float r2 = 0.75; // Cyan
    float r3 = 0.95; // Outer purple
    
    col += vec3(0.6, 0.1, 0.9) * smoothstep(0.03, 0.0, abs(d - r1)) * 0.5;
    col += vec3(0.0, 0.8, 1.0) * smoothstep(0.02, 0.0, abs(d - r2)) * 0.6;
    col += vec3(0.8, 0.1, 0.8) * smoothstep(0.04, 0.0, abs(d - r3)) * 0.4;
    
    // Faint outer glow
    col += vec3(0.2, 0.0, 0.4) * exp(-d * 2.5) * 0.4;

    // Background Waves (purple and cyan)
    float wave1 = sin(uv.x * 15.0 + time * 1.5) * 0.05 + 0.5;
    float wave2 = sin(uv.x * 12.0 - time * 1.2 + 2.0) * 0.04 + 0.45;
    
    float w1_mask = smoothstep(0.015, 0.0, abs(uv.y - wave1));
    float w2_mask = smoothstep(0.015, 0.0, abs(uv.y - wave2));
    
    col += vec3(0.6, 0.1, 0.9) * w1_mask * 0.5 * exp(-abs(uv.x)*2.0); // Purple wave, fades at edges
    col += vec3(0.0, 0.6, 0.9) * w2_mask * 0.4 * exp(-abs(uv.x)*2.0); // Cyan wave

    // Star particles (static noise)
    float star = fract(sin(dot(uv,vec2(127.1,311.7)))*43758.5453);
    if(star>0.998) col += vec3(0.6,0.7,1.0)*0.8;

    fragColor = vec4(col,1.0);
}
"""

ORB_VERT = """
#version 330
uniform mat4 mvp;
in vec3 in_pos;
in vec3 in_normal;
out vec3 vPos;
out vec3 vNorm;
void main(){ vPos=in_pos; vNorm=in_normal; gl_Position=mvp*vec4(in_pos,1.0); }
"""

ORB_FRAG = """
#version 330
uniform float time;
uniform float speed;
uniform float audio;
uniform vec3  col_inner;
uniform vec3  col_outer;
in vec3 vPos;
in vec3 vNorm;
out vec4 fragColor;

vec3 mod289v3(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 mod289v4(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289v4(((x*34.0)+1.0)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
float snoise(vec3 v){
    const vec2 C=vec2(1.0/6.0,1.0/3.0);
    const vec4 D=vec4(0.0,0.5,1.0,2.0);
    vec3 i=floor(v+dot(v,C.yyy));
    vec3 x0=v-i+dot(i,C.xxx);
    vec3 g=step(x0.yzx,x0.xyz);
    vec3 l=1.0-g;
    vec3 i1=min(g.xyz,l.zxy);
    vec3 i2=max(g.xyz,l.zxy);
    vec3 x1=x0-i1+C.xxx;
    vec3 x2=x0-i2+C.yyy;
    vec3 x3=x0-D.yyy;
    i=mod289v3(i);
    vec4 p=permute(permute(permute(
        i.z+vec4(0.0,i1.z,i2.z,1.0))
       +i.y+vec4(0.0,i1.y,i2.y,1.0))
       +i.x+vec4(0.0,i1.x,i2.x,1.0));
    float n_=0.142857142857;
    vec3 ns=n_*D.wyz-D.xzx;
    vec4 j=p-49.0*floor(p*ns.z*ns.z);
    vec4 x_=floor(j*ns.z);
    vec4 y_=floor(j-7.0*x_);
    vec4 x=x_*ns.x+ns.yyyy;
    vec4 y=y_*ns.x+ns.yyyy;
    vec4 h=1.0-abs(x)-abs(y);
    vec4 b0=vec4(x.xy,y.xy);
    vec4 b1=vec4(x.zw,y.zw);
    vec4 s0=floor(b0)*2.0+1.0;
    vec4 s1=floor(b1)*2.0+1.0;
    vec4 sh=-step(h,vec4(0.0));
    vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy;
    vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
    vec3 p0=vec3(a0.xy,h.x);
    vec3 p1=vec3(a0.zw,h.y);
    vec3 p2=vec3(a1.xy,h.z);
    vec3 p3=vec3(a1.zw,h.w);
    vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
    p0*=norm.x;p1*=norm.y;p2*=norm.z;p3*=norm.w;
    vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0);
    m=m*m;
    return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
}

void main(){
    vec3 p=normalize(vPos);
    float spd=speed*(1.0+audio*1.8);
    float n1=snoise(p*2.0+time*spd);
    float n2=snoise(p*4.0-time*spd*0.8);
    float n3=snoise(p*8.0+time*spd*1.2);
    float n=n1+n2*0.5+n3*0.25;

    // Better thresholding for liquid marble
    vec3 cDarkPurple = vec3(0.15, 0.0, 0.3);
    vec3 cPurple = vec3(0.4, 0.0, 0.8);
    vec3 cCyan = vec3(0.0, 0.8, 1.0);
    vec3 cMagenta = vec3(1.0, 0.0, 0.8);
    vec3 cOrange = vec3(1.0, 0.6, 0.1); 

    vec3 col = cDarkPurple;
    col = mix(col, cPurple, smoothstep(-0.8, -0.2, n));
    col = mix(col, cMagenta, smoothstep(-0.2, 0.2, n));
    col = mix(col, cCyan, smoothstep(0.1, 0.6, n));
    col = mix(col, cOrange, smoothstep(0.65, 1.0, n));
    
    // Fresnel rim glow
    float fresnel=pow(1.0-abs(dot(normalize(vNorm),vec3(0.0,0.0,1.0))),2.5);
    col += vec3(0.5, 0.0, 1.0) * fresnel * 0.8; // Purple/magenta rim
    col *= 1.0+audio*0.3;

    fragColor=vec4(col, 0.95-fresnel*0.2);
}
"""

SHELL_VERT = """
#version 330
uniform mat4 mvp;
uniform float time;
in vec3 in_pos;
out float vLat;
void main(){
    vLat = asin(normalize(in_pos).y);
    gl_PointSize = 1.5;
    gl_Position = mvp*vec4(in_pos,1.0);
}
"""

SHELL_FRAG = """
#version 330
uniform float time;
in float vLat;
out vec4 fragColor;
void main(){
    vec2 c=gl_PointCoord-0.5;
    if(dot(c,c)>0.25) discard;
    // Cyan at poles, magenta at equator (matches reference)
    float t=abs(sin(vLat));
    vec3 cyan=vec3(0.0,0.85,1.0);
    vec3 pink=vec3(0.85,0.15,1.0);
    vec3 col=mix(pink,cyan,t);
    fragColor=vec4(col,0.75);
}
"""

PT_VERT = """
#version 330
uniform mat4 mvp;
uniform float pt_size;
in vec3 in_pos;
void main(){ gl_PointSize=pt_size; gl_Position=mvp*vec4(in_pos,1.0); }
"""

PT_FRAG = """
#version 330
uniform vec4 pt_color;
out vec4 fragColor;
void main(){
    vec2 c=gl_PointCoord-0.5;
    if(dot(c,c)>0.25) discard;
    fragColor=pt_color;
}
"""

LINE_VERT = """
#version 330
in vec2 in_pos;
void main(){ gl_Position=vec4(in_pos,0.0,1.0); }
"""

LINE_FRAG = """
#version 330
uniform vec4 line_color;
out vec4 fragColor;
void main(){ fragColor=line_color; }
"""

# ══════════════════════════════════════════════════════════════════════════════
# GEOMETRY
# ══════════════════════════════════════════════════════════════════════════════

def make_sphere(r=1.0, stacks=80, slices=80):
    verts,norms,idx=[],[],[]
    for i in range(stacks+1):
        phi=math.pi*i/stacks
        for j in range(slices+1):
            theta=2*math.pi*j/slices
            x=math.sin(phi)*math.cos(theta)
            y=math.cos(phi)
            z=math.sin(phi)*math.sin(theta)
            verts+=[x*r,y*r,z*r]; norms+=[x,y,z]
    for i in range(stacks):
        for j in range(slices):
            a=i*(slices+1)+j
            idx+=[a,a+slices+1,a+1,a+1,a+slices+1,a+slices+2]
    return np.array(verts,dtype=np.float32),np.array(norms,dtype=np.float32),np.array(idx,dtype=np.int32)

def make_shell(lat_lines=35, lon_lines=45, r=1.06):
    pts = []
    # Latitudinal circles
    for i in range(1, lat_lines):
        phi = math.pi * i / lat_lines
        for j in range(250):
            theta = 2 * math.pi * j / 250
            x = math.sin(phi)*math.cos(theta)
            y = math.cos(phi)
            z = math.sin(phi)*math.sin(theta)
            pts.append([x*r, y*r, z*r])
    # Longitudinal lines
    for j in range(lon_lines):
        theta = 2 * math.pi * j / lon_lines
        for i in range(125):
            phi = math.pi * i / 125
            x = math.sin(phi)*math.cos(theta)
            y = math.cos(phi)
            z = math.sin(phi)*math.sin(theta)
            pts.append([x*r, y*r, z*r])
    return np.array(pts, dtype=np.float32).flatten()

def make_ring(rx,ry,n,tx=0.0,tz=0.0, thickness=0.08):
    pts=[]
    for i in range(n):
        a=2*math.pi*random.random()
        r_var = random.gauss(0, thickness) # thickness
        x = math.cos(a)*(rx + r_var)
        y = random.gauss(0, thickness/3)
        z = math.sin(a)*(ry + r_var)
        y2= y*math.cos(tx)-z*math.sin(tx)
        z2= y*math.sin(tx)+z*math.cos(tx)
        x2= x*math.cos(tz)+z2*math.sin(tz)
        z3=-x*math.sin(tz)+z2*math.cos(tz)
        pts+=[x2,y2,z3]
    return np.array(pts,dtype=np.float32)

def perspective(fov,aspect,near,far):
    f=1.0/math.tan(math.radians(fov)/2)
    return np.array([[f/aspect,0,0,0],[0,f,0,0],
        [0,0,(far+near)/(near-far),(2*far*near)/(near-far)],
        [0,0,-1,0]],dtype=np.float32)

def look_at(eye,center,up):
    f=np.array(center,dtype=np.float32)-np.array(eye,dtype=np.float32)
    f/=np.linalg.norm(f)
    r=np.cross(f,np.array(up,dtype=np.float32)); r/=np.linalg.norm(r)
    u=np.cross(r,f)
    m=np.eye(4,dtype=np.float32); m[0,:3]=r; m[1,:3]=u; m[2,:3]=-f
    t=np.eye(4,dtype=np.float32); t[:3,3]=-np.array(eye,dtype=np.float32)
    return m@t

def rot_y(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1]],dtype=np.float32)

def rot_x(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1]],dtype=np.float32)

def scale_mat(s):
    m=np.eye(4,dtype=np.float32); m[0,0]=m[1,1]=m[2,2]=s; return m

# ══════════════════════════════════════════════════════════════════════════════
# MIC
# ══════════════════════════════════════════════════════════════════════════════
class Mic(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.level=0.0; self._run=True
    def run(self):
        if not AUDIO_OK: return
        try:
            pa=pyaudio.PyAudio()
            st=pa.open(format=pyaudio.paInt16,channels=1,rate=16000,
                       input=True,frames_per_buffer=512)
            while self._run:
                d=np.frombuffer(st.read(512,exception_on_overflow=False),
                                dtype=np.int16).astype(np.float32)
                self.level=min(1.0,float(np.sqrt(np.mean(d**2)))/32768*10)
                time.sleep(0.02)
            st.stop_stream(); st.close(); pa.terminate()
        except: pass
    def stop(self): self._run=False

# ══════════════════════════════════════════════════════════════════════════════
# WAVE RING
# ══════════════════════════════════════════════════════════════════════════════
class WaveRing:
    def __init__(self,r0,color,spd):
        self.r=r0; self.r0=r0; self.color=color; self.spd=spd; self.alive=True; self.alpha=1.0
    def tick(self,dt):
        self.r+=self.spd*dt*60
        self.alpha=max(0.0,1.0-(self.r-self.r0)/2.5)
        if self.alpha<=0: self.alive=False

# ══════════════════════════════════════════════════════════════════════════════
# STATE CONFIG  (colors match reference image)
# ══════════════════════════════════════════════════════════════════════════════
STATES={
    'idle':     {'spd':0.22,'rot':1.0, 'inner':(0.40,0.0,0.80),'outer':(0.0,0.78,1.0)},
    'listening':{'spd':0.65,'rot':1.8, 'inner':(0.85,0.0,0.75),'outer':(0.0,0.85,1.0)},
    'thinking': {'spd':1.3, 'rot':3.0, 'inner':(0.55,0.0,0.90),'outer':(0.75,0.25,1.0)},
    'speaking': {'spd':0.85,'rot':2.0, 'inner':(0.0,0.70,1.0), 'outer':(1.0,1.0,1.0)},
    'standby':  {'spd':0.04,'rot':0.2, 'inner':(0.05,0.0,0.10),'outer':(0.0,0.04,0.10)},
}

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    W,H=1280,720
    pygame.init()
    pygame.display.set_caption('ULTRON AI')
    pygame.display.set_mode((W,H),pygame.OPENGL|pygame.DOUBLEBUF|pygame.RESIZABLE)
    ctx=moderngl.create_context()
    ctx.enable(moderngl.BLEND|moderngl.DEPTH_TEST|moderngl.PROGRAM_POINT_SIZE)

    bg_prog   =ctx.program(vertex_shader=BG_VERT,   fragment_shader=BG_FRAG)
    orb_prog  =ctx.program(vertex_shader=ORB_VERT,  fragment_shader=ORB_FRAG)
    shell_prog=ctx.program(vertex_shader=SHELL_VERT, fragment_shader=SHELL_FRAG)
    pt_prog   =ctx.program(vertex_shader=PT_VERT,   fragment_shader=PT_FRAG)
    line_prog =ctx.program(vertex_shader=LINE_VERT,  fragment_shader=LINE_FRAG)

    # Background quad
    quad=np.array([-1,-1,1,-1,-1,1,1,1],dtype=np.float32)
    bg_vao=ctx.vertex_array(bg_prog,[(ctx.buffer(quad),'2f','in_pos')])

    # Orb sphere
    sv,sn,si=make_sphere(1.0,80,80)
    orb_vao=ctx.vertex_array(orb_prog,[
        (ctx.buffer(sv),'3f','in_pos'),
        (ctx.buffer(sn),'3f','in_normal'),
    ],ctx.buffer(si))

    # Shell
    shell_data=make_shell(100000,1.06)
    shell_vao=ctx.vertex_array(shell_prog,[(ctx.buffer(shell_data),'3f','in_pos')])

    # Rings matching reference image exactly:
    # 1. Pink/Magenta ring, steep tilt
    # 2. Cyan ring, shallow tilt
    # 3. Cyan ring, nearly horizontal
    ring_cfgs=[
        (1.5, 1.5, 15000, 0.8, -0.2, (1.0, 0.1, 0.6, 0.8), 0.05),   # Magenta steep
        (1.8, 1.8, 20000, -0.4, 0.3, (0.0, 0.8, 1.0, 0.6), 0.08),   # Cyan shallow
        (2.1, 2.1, 25000, 0.1, 0.0, (0.0, 0.9, 1.0, 0.5), 0.1),     # Cyan horizontal
    ]
    ring_vaos,ring_colors=[],[]
    for rx,ry,n,tx,tz,col,thickness in ring_cfgs:
        vbo=ctx.buffer(make_ring(rx,ry,n,tx,tz,thickness))
        ring_vaos.append(ctx.vertex_array(pt_prog,[(vbo,'3f','in_pos')]))
        ring_colors.append(col)

    # Dynamic line VBO for wave rings + waveform
    MAX_LINE_VERTS=512
    line_vbo=ctx.buffer(reserve=MAX_LINE_VERTS*8)
    line_vao=ctx.vertex_array(line_prog,[(line_vbo,'2f','in_pos')])

    # Camera — pulled back to show full orb + rings
    proj=perspective(45,W/H,0.1,100)
    view=look_at([0,0,8.5],[0,0,0],[0,1,0])

    # State
    state='idle'; t=0.0; last=time.time()
    ry_ang=0.0; rx_ang=0.0
    ring_angs=[0.0]*4
    ring_spds=[0.38,-0.62,0.28,-0.48]
    pulse=0.0; pdir=1; audio=0.0
    wave_rings=[]; wv_spawn=0.0
    wv_samp=[0.0]*200; wv_phase=0.0
    mic=Mic(); mic.start()
    clock=pygame.time.Clock()

    running=True
    while running:
        now=time.time(); dt=min(now-last,0.05); last=now; t+=dt

        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: running=False
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_ESCAPE: running=False
                if ev.key==pygame.K_1: state='idle'
                if ev.key==pygame.K_2: state='listening'
                if ev.key==pygame.K_3: state='thinking'
                if ev.key==pygame.K_4: state='speaking'
                if ev.key==pygame.K_5: state='standby'
            if ev.type==pygame.VIDEORESIZE:
                W,H=ev.w,ev.h
                proj=perspective(45,W/H,0.1,100)

        cfg=STATES[state]; rm=cfg['rot']

        # Audio
        if state in ('listening','speaking'):
            audio+=(mic.level-audio)*0.15
        else:
            audio*=0.92

        # Pulse
        pulse+=0.022*pdir*dt*60
        if pulse>=1: pdir=-1
        if pulse<=0: pdir=1

        # Rotation
        ry_ang+=0.003*rm*dt*60
        rx_ang+=0.0008*rm*dt*60
        for i in range(4):
            ring_angs[i]+=ring_spds[i]*rm*dt

        # Wave rings
        if state in ('listening','speaking') and audio>0.03:
            wv_spawn+=dt
            interval=max(0.07,0.22-audio*0.15)
            if wv_spawn>=interval:
                wv_spawn=0
                for i,c in enumerate([(0.0,0.90,1.0),(1.0,0.0,0.65),(0.0,0.65,1.0)]):
                    wave_rings.append(WaveRing(1.12+i*0.06,c,0.016+audio*0.022+i*0.004))
        for wr in wave_rings: wr.tick(dt)
        wave_rings=[wr for wr in wave_rings if wr.alive]

        # Waveform
        wv_phase+=0.07
        wv_samp.pop(0)
        if state in ('listening','speaking') and audio>0.01:
            v=(math.sin(wv_phase)*0.55+math.sin(wv_phase*2.7)*0.28)*(0.3+audio*0.7)
        else:
            v=math.sin(wv_phase)*0.022
        wv_samp.append(v)

        sc=1.0+pulse*0.035+audio*0.055
        model=rot_y(ry_ang)@rot_x(rx_ang)@scale_mat(sc)
        mvp=proj@view@model

        # ── Safe uniform setter ───────────────────────────────────────────────
        def su(prog, name, val):
            if name in prog:
                prog[name].value = val

        # ── Render ────────────────────────────────────────────────────────────
        ctx.viewport=(0,0,W,H)
        ctx.clear(0,0,0,1)
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA

        # Background
        su(bg_prog,'time',t)
        su(bg_prog,'audio',audio)
        su(bg_prog,'aspect',W/H)
        bg_vao.render(moderngl.TRIANGLE_STRIP)

        ctx.enable(moderngl.DEPTH_TEST)
        ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE

        # Orb
        # Fix OpenGL column-major memory requirement: extract bytes in Fortran order
        orb_prog['mvp'].write(mvp.tobytes('F'))
        su(orb_prog,'time',t)
        su(orb_prog,'speed',cfg['spd'])
        su(orb_prog,'audio',audio)
        su(orb_prog,'col_inner',cfg['inner'])
        su(orb_prog,'col_outer',cfg['outer'])
        orb_vao.render(moderngl.TRIANGLES)

        # Shell
        shell_prog['mvp'].write(mvp.tobytes('F'))
        su(shell_prog,'time',t)
        shell_vao.render(moderngl.POINTS)

        # Rings
        for i,(rvao,rc) in enumerate(zip(ring_vaos,ring_colors)):
            rm_mat=rot_y(ring_angs[i])@rot_x(rx_ang*0.2)
            rmvp=proj@view@rm_mat
            pt_prog['mvp'].write(rmvp.tobytes('F'))
            su(pt_prog,'pt_size',1.8)
            su(pt_prog,'pt_color',rc)
            rvao.render(moderngl.POINTS)

        ctx.disable(moderngl.DEPTH_TEST)
        ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE

        # Wave rings (Ref 6 — expanding circles in NDC)
        fov_s=1.0/math.tan(math.radians(45)/2)/8.5
        for wr in wave_rings:
            segs=72
            pts=[]
            for k in range(segs+1):
                a=2*math.pi*k/segs
                nx=wr.r*math.cos(a)*fov_s/(W/H)
                ny=wr.r*math.sin(a)*fov_s
                pts+=[nx,ny]
            data=np.array(pts,dtype=np.float32)
            if len(data)*4<=MAX_LINE_VERTS*8:
                line_vbo.write(data.tobytes())
                c=wr.color
                su(line_prog,'line_color',(c[0],c[1],c[2],wr.alpha*0.8))
                line_vao.render(moderngl.LINE_STRIP,vertices=segs+1)

        # Beautiful clean foreground waves matching reference
        n_pts = 200
        for lc, lamp, loff, freq, phase_spd in [
            ((0.0, 1.0, 1.0), 0.08, -0.85, 3.0, 1.5),  # Cyan
            ((0.8, 0.2, 1.0), 0.06, -0.88, 4.0, 2.0),  # Purple
            ((0.2, 0.4, 1.0), 0.04, -0.91, 2.5, 1.0),  # Blue
        ]:
            pts=[]
            for i in range(n_pts):
                nx = (i/(n_pts-1))*2.0 - 1.0
                ny = loff + math.sin(nx * math.pi * freq + t * phase_spd) * lamp * (1.0 - abs(nx)*0.5) # Dampen at edges
                pts+=[nx, ny]
            data=np.array(pts,dtype=np.float32)
            if len(data)*4<=MAX_LINE_VERTS*8:
                line_vbo.write(data.tobytes())
                su(line_prog,'line_color',(*lc, 1.0))
                line_vao.render(moderngl.LINE_STRIP, vertices=n_pts)

        pygame.display.flip()
        clock.tick(60)

    mic.stop()
    pygame.quit()

if __name__=='__main__':
    print("""
  ULTRON AI — ModernGL GUI
  1=IDLE  2=LISTENING  3=THINKING  4=SPEAKING  5=STANDBY  Esc=EXIT
""")
    main()
