import sys,time,json,torch,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from diffusers import AceStepPipeline
torch.set_num_threads(4)
def rd(f):
    x,sr=sf.read(f,dtype="float32"); x=resample_poly(x,160,147).astype("float32") if sr==44100 else x; return torch.from_numpy(np.ascontiguousarray(x.T))
dt=torch.bfloat16
p=AceStepPipeline.from_pretrained("/tmp/w/acem",torch_dtype=dt); p.vae.to(torch.float32); p.set_progress_bar_config(disable=True)
_d=p.vae.decode; p.vae.decode=lambda z,*a,**k:_d(z.float(),*a,**k)
_r=p.prepare_reference_audio_latents
src=rd("mix16.wav")[:,:30*48000]; ref=rd("L_2_rebuilt.wav")
P="8-bit chiptune club track, retro video game console, square wave lead melody, triangle wave bass, arpeggios, noise drums, upbeat, instrumental"
for name,st,r,sf_,dur,bpm,seed in json.loads(sys.argv[1]):
    t=time.time(); src=rd(sf_)[:,:int(dur*48000)]
    a=p(prompt=P,lyrics="[Instrumental]",audio_duration=float(dur),task_type="cover",src_audio=src,reference_audio=ref if r else None,audio_cover_strength=st,bpm=bpm,keyscale="E minor",timesignature="4",generator=torch.Generator().manual_seed(seed)).audios
    a=a[0].float().numpy().T; sf.write(f"ai/{name}.wav",a,48000); print(name,a.shape,"%.0fs"%(time.time()-t),"rms %.3f peak %.2f nan %s"%(np.sqrt((a**2).mean()),abs(a).max(),np.isnan(a).any()),flush=True)
