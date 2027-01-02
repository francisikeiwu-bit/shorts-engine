# Trial scripts for the hybrid test (2 Jan 2027). Run order: src, npm demucs, score, tr, build. Paths point at /tmp/w.
"""Test song, ours: an ordinary-sounding club mix of a free tune, every part kept apart so a separator can be scored. Bars 1-8 plain synth bass, 9-16 log drum."""
import sys,re,struct,subprocess,json
import numpy as np
sys.path.insert(0,"/home/user/shorts-engine/pixel"); import synth; from synth import *; import floor
from scipy.io import wavfile as W
BAR=4*B; BARS=16; L=BARS*BAR+1.5
T=eval(re.search(r"^T=(\[.*?\]\])\nCH",open("/tmp/w/sp/clip.py").read(),re.S|re.M).group(1))*2
CH=([(40,(52,55,59))]*4+[(46,(52,55,61)),(43,(52,55,59)),(47,(54,57,63)),(47,(51,54,57))])*2
def vl(n):
    o=[n&127]; n>>=7
    while n: o.insert(0,n&127|128); n>>=7
    return bytes(o)
def midi(name,prog,notes,ch=0):
    ev=[(0,0,bytes([0xC0|ch,prog]))]
    for t,m,d,v in notes: ev+=[(int(t/B*480),1,bytes([0x90|ch,m,v])),(int((t+d)/B*480),0,bytes([0x80|ch,m,0]))]
    ev.sort(key=lambda x:x[:2]); tr=b"\0\xff\x51\x03"+int(60e6/BPM).to_bytes(3,"big"); last=0
    for t,_,d in ev: tr+=vl(t-last)+d; last=t
    tr+=b"\0\xff\x2f\0"; open(name+".mid","wb").write(b"MThd"+struct.pack(">IHHH",6,0,1,480)+b"MTrk"+struct.pack(">I",len(tr))+tr)
    subprocess.run(["fluidsynth","-ni","-g","0.7","-r","48000","-F",name+".wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",name+".mid"],check=True,capture_output=True)
    x=W.read(name+".wav")[1].astype(float)/32768; y=np.zeros((int(L*SR),2)); n=min(len(x),len(y)); y[:n]=x[:n]; return y
tune=[(b*BAR+p*B/2,m,d*B/2) for b,r in enumerate(T) for p,m,d in r]
def bus_only(name,f):
    synth.start(L,7)
    for k in bus: bus[k]*=0
    f(); x=sum(np.asarray(bus[k]) for k in bus); y=np.zeros((int(L*SR),2)); n=min(len(x),len(y)); y[:n]=x[:n]; return y
# lead: a sung line (formant voice) with a soft choir double and room
def sing():
    for t,m,d in tune: vox(t,m-(12 if m>74 else 0),d*.95+.03,.3,"a","o",0,.6)
lead=bus_only("lead",sing)+.55*midi("lead",53,[(t,m-(12 if m>74 else 0),d*.95,100) for t,m,d in tune])
from scipy.signal import fftconvolve
r=np.random.default_rng(1); ir=r.standard_normal((int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/SR*6)[:,None]; ir/=np.sqrt((ir**2).sum(0))
lead+=.22*np.stack([fftconvolve(lead[:,c],ir[:,c])[:len(lead)] for c in(0,1)],1)
bassn=[]
def low():
    for b in range(BARS):
        rt=CH[b][0]; rt=rt-12 if rt>43 else rt
        for p,u,n in((0,0,1.5),(3,12,1),(6,0,2),(10,12,1),(12,0,2),(14,7,2)):
            t=b*BAR+p*B/4; bassn.append((t,rt+u,n*B/4))
            (round_bass(t,rt+u,n*B/4*.9,.5) if b<8 else floor.log(t,rt+u,n*B/4,.5,0 if p%4 else -3 if p==12 else 0))
bass=bus_only("bass",low)
def dr():
    for i in range(BARS*16):
        t=i*B/4
        if i%4==0: kick(t,1)
        if i%8==4: clap(t,.35),snare(t,.25)
        if i%4==2: hat(t,.2,.09)
        shaker(t,(.1,.06,.15,.07)[i%4])
drums=bus_only("drums",dr)
k=[(b*BAR+q*B,m+12,B*.9,70) for b in range(BARS) for q in(.5,1.5,2.5,3.5) for m in CH[b][1]]; s=[(b*BAR,m+12,BAR*.98,60) for b in range(BARS) for m in CH[b][1]]
other=midi("keys",4,k)+.6*midi("str",48,s,1)
rms=lambda x:np.sqrt((x**2).mean())
P={"drums":drums*.13/rms(drums),"bass":bass*.1/rms(bass),"other":other*.06/rms(other),"vocals":lead*.095/rms(lead)}
mix=sum(P.values()); g=.9/np.abs(mix).max()
for n,x in {**P,"mix":mix}.items(): W.write(n+"_true.wav",44100,__import__("scipy.signal",fromlist=["x"]).resample_poly(x*g,147,160).astype("float32"))
json.dump(dict(tune=[(t,m-(12 if m>74 else 0),d) for t,m,d in tune],bass=bassn),open("notes.json","w")); print("peak gain",g)
