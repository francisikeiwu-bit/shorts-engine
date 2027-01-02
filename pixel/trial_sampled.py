"""Test only: Sugar Plum Fairy (Tchaikovsky, 1892), 8 bars at 128 BPM. argv: out.wav, a|b. b adds sampled celesta, pizzicato, strings under the same console band."""
import sys, subprocess, struct, runpy
import numpy as np
sys.path.insert(0, "/home/user/shorts-engine/pixel")
import synth
from synth import *
MID, WAV = sys.argv[1]+".mid", sys.argv[1]+".sampled.wav"
BAR=4*B; BARS=8; synth.start(BARS*BAR,1892)
src=open("/home/user/shorts-engine/pixel/sound_mixking.py").read()
ns=dict(globals()); exec(src[src.index("# ---- the console ----"):src.index("def drunk")],ns); pulse,tri,chip=ns["pulse"],ns["tri"],ns["chip"]
# one 2/4 bar of the score = one 4/4 bar here; (eighth, note, length)
G,E,F,D,C=67,64,66,63,61
T=[[(2,79,1),(3,76,1),(4,79,2),(6,78,2)],[(0,75,2),(2,76,2),(4,74,1),(5,74,1),(6,74,2)],[(0,73,1),(1,73,1),(2,73,2),(4,72,1),(5,72,1),(6,72,2)],[(0,71,1),(1,76,1),(2,72,1),(3,76,1),(4,71,2)],
   [(2,67,1),(3,64,1),(4,67,2),(6,66,2)],[(0,72,2),(2,71,2),(4,79,1),(5,79,1),(6,79,2)],[(0,78,1),(1,78,1),(2,78,2),(4,76,1),(5,76,1),(6,76,2)],[(0,75,1),(1,78,1),(2,76,1),(3,78,1),(4,75,2)]]
CH=[(40,(52,55,59))]*4+[(46,(52,55,61)),(43,(52,55,59)),(47,(54,57,63)),(47,(51,54,57))]
e=B/2; mid=[]
for b in range(BARS):
    full=b>=4; root,ch=CH[b]; low=root-12 if root>43 else root
    for i in range(16):
        t=b*BAR+i*B/4
        if i%4==0: kick(t,1.0)
        if i%8==4: clap(t,.3),snap(t,.45)
        if i%4==2: hat(t,.17,.09)
        shaker(t,(.08,.05,.13,.06)[i%4])
        if i%8 in(2,6) or i%8==0:
            up=12 if i%8 else 0; round_bass(t,low+up,B*.42,.44),tri(t,low+up,B*.42,.2)
            if up: mid.append((0,t,low+12,.3,70)),mid.append((0,t,low+24,.3,60))
        if i%8 in(3,6): chip(t,[n+12 for n in ch],B*.4,.03,.25,.35*(-1)**(i//8))
        if full: pulse(t,(ch+(ch[0]+12,))[i%4]+24,B*.2,.03,.25,.6*(-1)**i,0,0,9)
    for p,m,d in T[b]:
        t=b*BAR+p*e; L=d*e*.95
        pulse(t,m,L,.17,.5,-.25,.005,0,2.6),pulse(t,m+12,L,.07,.125,.25,0,0,4)
        mid+= [(1,t,m+12,L+.3,112),(1,t,m,L+.3,100),(4,t,m,L,70 if full else 45)]
        if full and m>=72: mid.append((1,t,m+24-12,L,60))
    for n in ch: mid.append((2,b*BAR,n+12,BAR*.98,62 if full else 40))
if sys.argv[2]=="b":
    ev=[]; 
    for c,p in((0,45),(1,8),(2,48),(4,11)): ev.append((0,0,bytes([0xC0|c,p])))
    for c,t,m,d,v in mid: ev+=[(int(t/B*480),1,bytes([0x90|c,m,v])),(int((t+d)/B*480),0,bytes([0x80|c,m,0]))]
    ev.sort(key=lambda x:x[:2]); tr=b"\0\xff\x51\x03"+int(60e6/BPM).to_bytes(3,"big"); last=0
    def vl(n):
        o=[n&127]; n>>=7
        while n: o.insert(0,n&127|128); n>>=7
        return bytes(o)
    for t,_,d in ev: tr+=vl(t-last)+d; last=t
    tr+=b"\0\xff\x2f\0"
    open(MID,"wb").write(b"MThd"+struct.pack(">IHHH",6,0,1,480)+b"MTrk"+struct.pack(">I",len(tr))+tr)
    subprocess.run(["fluidsynth","-ni","-g","0.6","-r","48000","-F",WAV,"/usr/share/sounds/sf2/FluidR3_GM.sf2",MID],check=True,capture_output=True)
    from scipy.io import wavfile
    x=wavfile.read(WAV)[1].astype(float).T/32768
    s=bus["synth"]; print("bus",s.shape,np.sqrt((s**2).mean()),np.sqrt((x**2).mean()))
    n=min(s.shape[-1],x.shape[-1]); g=1.1*np.sqrt((s**2).mean())/np.sqrt((x**2).mean())
    s*=.7
    if s.ndim==2 and s.shape[0]==2: s[:,:n]+=g*x[:,:n]
    else: s[:n]+=g*x[:,:n].T
balance(kick=.8,bass=1.3,synth=1.45,fx=1.0)
master(sys.argv[1],ducking(range(BARS*4),lambda s:.4))
