import time,sys,torch,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from transformers import AutoProcessor,MusicgenMelodyForConditionalGeneration as G
torch.set_num_threads(4)
pr=AutoProcessor.from_pretrained("/tmp/w/mg"); m=G.from_pretrained("/tmp/w/mg",dtype=torch.bfloat16); m.eval(); sr=m.config.audio_encoder.sampling_rate
m.audio_encoder.float()
def rd(f,a,b): x,s=sf.read(f); x=x.mean(1) if x.ndim>1 else x; x=x[int(a*s):int(b*s)]; return resample_poly(x,sr//100,s//100).astype("float32")
for name,f in(("mg_lead","src_lead.wav"),("mg_mix","mix16.wav")):
    t=time.time(); torch.manual_seed(7)
    i=pr(audio=rd(f,0,15),sampling_rate=sr,text=["8-bit chiptune club track, retro video game console, square wave lead melody, triangle bass, 128 bpm"],padding=True,return_tensors="pt")
    i={k:(v.to(torch.bfloat16) if v.is_floating_point() else v) for k,v in i.items()}
    with torch.no_grad(): a=m.generate(**i,do_sample=True,guidance_scale=3,max_new_tokens=750)
    a=a[0].float().numpy().T; sf.write(f"ai/{name}.wav",a,sr); print(name,a.shape,"%.0fs"%(time.time()-t),"rms %.3f"%np.sqrt((a**2).mean()),flush=True)
