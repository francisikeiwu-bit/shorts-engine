import sys,json,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings("ignore")
from basic_pitch.inference import predict
M="/tmp/w/sp/v/lib/python3.13/site-packages/basic_pitch/saved_models/icassp_2022/nmp.onnx"; N=json.load(open("notes.json"))["tune"]; SR=22050
def feat(x):
    c=librosa.feature.chroma_cqt(y=librosa.effects.harmonic(x),sr=SR); o=librosa.onset.onset_strength(y=x,sr=SR); return c/np.linalg.norm(c,axis=0),o-o.mean()
L=lambda f:librosa.load(f,sr=SR,mono=True)[0][:30*SR]
S=L("mix16.wav"); c0,o0=feat(S); n0=N
print("file | tune notes on time (control: tune moved 3 eighths) | harmony | rhythm | tempo")
for f in sys.argv[1:]:
    x=L(f); c,o=feat(x); n=min(c.shape[1],c0.shape[1]); m=min(len(o),len(o0))
    _,_,ev=predict(f,M,minimum_note_length=60)
    hit=lambda off:sum(any(abs(e[0]-(t+off)%30)<.09 and (e[2]-k)%12==0 for e in ev) for t,k,d in N)
    best=max(np.dot(o[l:m],o0[:m-l]) if l>=0 else np.dot(o[:m+l],o0[-l:m]) for l in range(-4,5))
    print(f,hit(0),"/",len(N),"(",hit(3*60/128/2),") | %.2f | %.2f | %.0f"%((c[:,:n]*c0[:,:n]).sum(0).mean(),best/np.linalg.norm(o[:m])/np.linalg.norm(o0[:m]),float(np.atleast_1d(librosa.beat.beat_track(y=x,sr=SR)[0])[0])),"notes",len(ev))
