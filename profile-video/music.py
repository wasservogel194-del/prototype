# Upbeat 120 BPM royalty-free track (21 s) synthesized for the reel; cuts land on the beat.
import numpy as np, wave, sys
sr=44100; dur=21.0; beat=0.5
n=int(sr*dur); out=np.zeros(n)
def put(start,sig):
    i0=int(start*sr); i1=min(i0+len(sig),n)
    if i0<n: out[i0:i1]+=sig[:i1-i0]
def tt(l): return np.arange(int(l*sr))/sr
def kick():
    t=tt(0.35); f=50+120*np.exp(-t*35); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*9)*0.9
def clap():
    t=tt(0.25); return np.random.default_rng(1).standard_normal(len(t))*np.exp(-t*22)*0.25
def hat():
    t=tt(0.06); w=np.random.default_rng(2).standard_normal(len(t)); return np.diff(w,prepend=0)*np.exp(-t*80)*0.06
def tone(f,l,a,dec=3,saw=False):
    t=tt(l); w=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,6)) if saw else np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t)
    return w*np.exp(-t*dec)*np.minimum(1,t/0.005)*a
m2f=lambda m:440*2**((m-69)/12)
prog=[(57,[69,72,76]),(53,[65,69,72]),(48,[67,72,76]),(55,[67,71,74])]  # Am F C G
for bar in range(int(dur/2)+1):
    t0=bar*2.0; root,ch=prog[bar%4]
    for b in range(4):
        tb=t0+b*beat
        if 2.5<=tb<19.5:
            put(tb,kick()); put(tb+beat/2,hat())
            if b%2==1: put(tb,clap())
            put(tb+beat/2,tone(m2f(root-12),0.25,0.22,8,True))
            put(tb,tone(m2f(root-12),0.2,0.18,10,True))
        for s in range(2):
            if tb<20: put(tb+s*beat/2,tone(m2f(ch[(b*2+s)%3]),0.4,0.12,6))
# riser into the first drop + final hit
t=tt(2.5); put(0,np.random.default_rng(3).standard_normal(len(t))*(t/2.5)**2*0.12)
put(16.5,tone(m2f(45),3.5,0.5,1.2,True)); put(16.5,kick())
fade=np.minimum(1,np.arange(n)/sr/0.2)*np.minimum(1,(dur-np.arange(n)/sr)/1.2)
out*=fade; out/=np.abs(out).max()*1.1
pcm=(np.stack([out,out],1)*32767).astype(np.int16)
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
