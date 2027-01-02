"""Three console treatments of the test song (bars 9-16, the log drum half). Notes: read by software, then corrected (70 of 80 tune notes were right)."""
import sys,json,re
import numpy as np
sys.path.insert(0,"/home/user/shorts-engine/pixel"); import synth; from synth import *
from scipy.io import wavfile as W; from scipy.signal import resample_poly,butter,sosfilt
BAR=4*B; L=8*BAR; t0=8*BAR
src=open("/home/user/shorts-engine/pixel/sound_mixking.py").read(); ns=dict(globals()); exec(src[src.index("# ---- the console ----"):src.index("def drunk")],ns); pulse,tri,chip=ns["pulse"],ns["tri"],ns["chip"]
N=json.load(open("notes.json")); tune=[(t-t0,m,d) for t,m,d in N["tune"] if t>=t0-.01]; low=[(t-t0,m,d) for t,m,d in N["bass"] if t>=t0-.01]
CH=[(52,55,59)]*4+[(52,55,61),(52,55,59),(54,57,63),(51,54,57)]
def stem(k):
    sr,x=W.read(f"sep/mix16/{k}.wav" if k!="mix" else "mix_true.wav"); x=x.astype(float)/(32768 if x.dtype==np.int16 else 1)
    x=resample_poly(x,160,147); return x[int(t0*SR):int((t0+L)*SR)]
def render(f):
    synth.start(L+1,3)
    for k in bus: bus[k]*=0
    f(); return sum(np.asarray(bus[k]) for k in bus)[:int(L*SR)]
def lead():
    for t,m,d in tune:
        u=12 if m<72 else 0
        pulse(t,m+u,d*.95,.2,.5,-.2,.006,.4,2.2); pulse(t,m+u+.08,d*.95,.13,.25,.25,.006,.4,2.2); pulse(t+B*.75,m+u,d*.7,.035,.125,.5,0,0,5)
def chords():
    for b in range(8):
        for q in(.5,1.5,2.5,3.5): chip(b*BAR+q*B,[n+12 for n in CH[b]],B*.7,.07,.25,.3*(-1)**int(q))
def arps():
    for b in range(8):
        for i in range(16): pulse(b*BAR+i*B/4,(CH[b]+(CH[b][0]+12,))[i%4]+24,B*.2,.035,.125,.6*(-1)**i,0,0,9)
def bass8():
    for t,m,d in low: tri(t,m+(12 if m<36 else 0),d*.9,.5)
def drums8():
    r=np.random.default_rng(2)
    def noise(t,d,g,hold):
        n=int(d*SR); x=np.repeat(r.choice([-1.,1.],n//hold+1),hold)[:n]; e=np.ceil(np.exp(-np.arange(n)/SR/d*4)*15)/15; put("kick",t,fade(x*e,.001,.005),g)
    for i in range(8*16):
        t=i*B/4
        if i%4==0:
            n=int(.16*SR); k=np.arange(n)/SR; p=np.cumsum(45+170*np.exp(-k*32))/SR; put("kick",t,fade(np.round(np.abs(p%1-.5)*4*7.5-7.5)/7.5*np.ceil(np.exp(-k*14)*15)/15,.001,.01),.9)
        if i%8==4: noise(t,.14,.2,9)
        if i%4==2: noise(t,.06,.1,2)
        elif i%2: noise(t,.03,.04,2)
def crush(x,bits=5,hold=6): y=np.repeat(x[::hold],hold,0)[:len(x)]; q=2**(bits-1); p=np.abs(x).max(); return np.round(y/p*q)/q*p
rms=lambda x:np.sqrt((x**2).mean()); lufs=lambda x:x
orig=stem("mix"); D,Bs,O=stem("drums"),stem("bass"),stem("other")+stem("vocals")
ld,ch,ar=render(lead),render(chords),render(arps); ba,dr=render(bass8),render(drums8)
at=lambda x,r:x*(r/rms(x)); rv=rms(stem("other"))
V={"1_source":orig,
 "2_rebuilt":at(dr,rms(D)*.9)+at(ba,rms(Bs)*.9)+at(ld,rv*.95)+at(ch,rv*.45)+at(ar,rv*.2),
 "3_replace":D+Bs+at(ld,rv*.95)+at(ch,rv*.45),
 "4_hybrid":D*.9+at(dr,rms(D)*.3)+Bs+at(ld,rv*.95)+at(ch,rv*.35)+at(ar,rv*.2)+.32*crush(O)}
hp=butter(2,30,"high",fs=SR,output="sos")
def chroma(x):
    from scipy.signal import stft
    f,_,Z=stft(x.mean(1),SR,nperseg=8192,noverlap=4096); A=np.abs(Z); ok=(f>180)&(f<2200); pc=np.round(12*np.log2(f[ok]/440)).astype(int)%12; C=np.stack([A[ok][pc==k].sum(0) for k in range(12)]); return C/np.linalg.norm(C,axis=0)
def env(x):
    n=480; e=np.sqrt((x.mean(1)[:len(x)//n*n].reshape(-1,n)**2).mean(1)); o=np.maximum(0,np.diff(np.log(e+1e-3))); return o-o.mean()
c0,e0=chroma(orig),env(orig)
for k,x in V.items():
    c,e=chroma(x),env(x); print(k,"harmony match %.2f rhythm match %.2f"%((c*c0).sum(0).mean(),(e*e0).sum()/np.linalg.norm(e)/np.linalg.norm(e0)))
    x=sosfilt(hp,x,axis=0); f=int(.01*SR); x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]; W.write(k+".wav",SR,(x/np.abs(x).max()*.8).astype("float32"))
s=lambda *a:sum((q**2).sum() for q in a)
print("share of energy from the original recording: replace %.0f%% hybrid %.0f%%"%(100*s(D+Bs)/s(D+Bs,at(ld,rv*.95)+at(ch,rv*.45)),100*s(D*.9+Bs+.32*crush(O))/s(D*.9+Bs+.32*crush(O),at(dr,rms(D)*.3)+at(ld,rv*.95)+at(ch,rv*.35)+at(ar,rv*.2))))
O0,V0=[ (lambda x:x)(0)]*2
