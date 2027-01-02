import numpy as np, json
from scipy.io import wavfile as W
rd=lambda f:(lambda s,x:x.astype(float)/(32768 if x.dtype==np.int16 else 1))(*W.read(f))
T={k:rd(f"{k}_true.wav") for k in("drums","bass","other","vocals","mix")}
S={k:rd(f"sep/mix16/{k}.wav") for k in("drums","bass","other","vocals")}
n=min(len(T["mix"]),*(len(v) for v in S.values())); h=int(8*4*60/128*44100)
db=lambda a:10*np.log10(a)
for k in S:
    for lab,a,b in(("bars1-8",0,h),("9-16 log",h,2*h)):
        t,s=T[k][a:b],S[k][a:b]
        # how much of each true part ended up in this stem (least squares)
        A=np.stack([T[j][a:b].mean(1) for j in("drums","bass","other","vocals")],1); c=np.linalg.lstsq(A,s.mean(1),rcond=None)[0]
        print(k,lab,"SDR %.1f dB"%db((t**2).sum()/((t-s)**2).sum()),"share of true d/b/o/v:",np.round(c,2))
