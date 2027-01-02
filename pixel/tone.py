"""How the sound changes from scene to scene: python pixel/tone.py file.(wav|mp4) 0,6,8.5,...
The numbers are the bars where scenes start. off-pitch: how far notes sit from true pitch (cents; about 25 means the pitch is all over the place). torn: 0 is a pure tone, 1 is noise."""
import sys,numpy as np
from scipy.signal import stft
import joins
x=joins.load(sys.argv[1]); SR=24000; BAR=4*joins.B; C=joins.CARD
cuts=[float(v) for v in sys.argv[2].split(',')]
f,t,Z=stft(x,SR,nperseg=6000,noverlap=4800); A=abs(Z); ok=(f>250)&(f<2500)
for a,b in zip(cuts,cuts[1:]):
    m=(t>=C+a*BAR)&(t<C+b*BAR); S=A[ok][:,m]; F=f[ok]
    dv=[];w=[]
    for c in S.T:
        pk=np.where((c[1:-1]>c[:-2])&(c[1:-1]>c[2:])&(c[1:-1]>c.max()*.15))[0]+1
        for p in pk:
            al,be,ga=np.log(c[p-1]+1e-9),np.log(c[p]+1e-9),np.log(c[p+1]+1e-9); d=.5*(al-ga)/(al-2*be+ga)
            q=12*np.log2((F[p]+d*(F[1]-F[0]))/440); dv.append(abs(q-round(q))*100); w.append(c[p])
    fl=np.exp(np.log(S+1e-7).mean(0))/(S.mean(0)+1e-9)
    s=x[int((C+a*BAR)*SR):int((C+b*BAR)*SR)]
    print(f"{a:5}-{b:<5} level {20*np.log10(s.std()):6.1f}  off-pitch {np.average(dv,weights=w):4.1f}c  torn {np.median(fl):.2f}")
