import json,numpy as np
from basic_pitch.inference import predict
from scipy.io import wavfile as W
M="/tmp/w/sp/v/lib/python3.13/site-packages/basic_pitch/saved_models/icassp_2022/nmp.onnx"
N=json.load(open("notes.json")); g=60/128/4
a=W.read("sep/mix16/other.wav"); v=W.read("sep/mix16/vocals.wav"); f=lambda x:x[1].astype(float)/(32768 if x[1].dtype==np.int16 else 1)
W.write("ov.wav",a[0],((f(a)+f(v))).astype("float32"))
for name in("mix16.wav","ov.wav"):
    _,_,ev=predict(name,M,minimum_note_length=70)
    T=N["tune"]; rec=sum(any(abs(e[0]-t)<.07 and e[2]==m for e in ev) for t,m,d in T)
    print(name,"tune notes",len(T),"present",rec,"| notes written",len(ev))
    # automatic pick: loudest note starting on each eighth, whole-semitone, 60..80
    slot={}
    for s,e,m,amp,_ in ev:
        q=round(s/(2*g))
        if abs(s-q*2*g)<.07 and 59<=m<=80 and amp>slot.get(q,(0,0))[0]: slot[q]=(amp,m)
    tru={round(t/(2*g)):m for t,m,d in T}
    print("  auto line: right",sum(slot.get(q,(0,0))[1]==m for q,m in tru.items()),"of",len(tru),"extra",sum(q not in tru for q in slot))
for name in("sep/mix16/bass.wav","bass_true.wav"):
    _,_,ev=predict(name,M,minimum_note_length=60,onset_threshold=.35)
    for lab,lo,hi in(("plain",0,15),("log",15,30)):
        B_=[b for b in N["bass"] if lo<=b[0]<hi-.01]; print(name,lab,len(B_),"on time & right pitch class",sum(any(abs(e[0]-t)<.07 and (e[2]-m)%12==0 for e in ev) for t,m,d in B_),"within .15s",sum(any(abs(e[0]-t)<.15 and (e[2]-m)%12==0 for e in ev) for t,m,d in B_))
