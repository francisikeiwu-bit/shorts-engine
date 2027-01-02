src=open("build.py").read(); src=src[:src.index("hp=butter")]; exec(src)
def s2(k,a):
    sr,x=W.read(f"sep/aih/{k}.wav"); x=resample_poly(x.astype(float)/32768,160,147); x=x[int(a*SR):int((a+L)*SR)]; return np.pad(x,((0,int(L*SR)-len(x)),(0,0)))
A=s2("other",t0)+s2("vocals",t0)
def lag(a,b):
    a=np.abs(a.mean(1))[::48]; b=np.abs(b.mean(1))[::48]; a=a-a.mean(); b=b-b.mean(); c=[(a[max(0,l):len(a)+min(0,l)]*b[max(0,-l):len(b)-max(0,l)]).sum() for l in range(-120,121)]; return int(np.argmax(c))-120
print("lag of AI drums vs ours, ms",lag(s2("drums",t0),D))
H=D+Bs+at(ld,rv*.85)+at(A,rv*.7)
W.write("5_aihybrid.wav",SR,(H/np.abs(H).max()*.8).astype("float32"))
