# Synthesizes a calm, royalty-free background track (45 s) for the promo.
import numpy as np, wave, sys
sr=44100; dur=45.0; bpm=96; beat=60/bpm
t=np.arange(int(sr*dur))/sr
out=np.zeros((len(t),2))
def note(f): return 440*2**((f-69)/12)
def add(start,length,freq,amp,kind,pan=0.5):
    i0=int(start*sr); n=int(length*sr); i1=min(i0+n,len(t))
    if i0>=len(t): return
    tt=np.arange(i1-i0)/sr
    if kind=='pad':
        w=sum(np.sin(2*np.pi*freq*d*tt)/(k+1) for k,d in enumerate([1,1.003,0.997,2.001]))
        env=np.minimum(1,tt/1.2)*np.minimum(1,(length-tt)/1.2)
    elif kind=='pluck':
        w=np.sin(2*np.pi*freq*tt)+0.3*np.sin(4*np.pi*freq*tt)+0.1*np.sin(6*np.pi*freq*tt)
        env=np.exp(-tt*4)*np.minimum(1,tt/0.005)
    elif kind=='kick':
        f=60+80*np.exp(-tt*30); w=np.sin(2*np.pi*np.cumsum(f)/sr); env=np.exp(-tt*8)
    elif kind=='hat':
        w=np.random.default_rng(i0).standard_normal(len(tt)); w=np.diff(w,prepend=0); env=np.exp(-tt*60)
    s=w*env*amp
    out[i0:i1,0]+=s*(1-pan)*2*0.5+ s*0.5*(pan<=0.5)
    out[i0:i1,1]+=s*pan*2*0.5 + s*0.5*(pan>0.5)
# Am - F - C - G (2 bars each = 8 beats)
prog=[[57,60,64],[53,57,60],[48,55,60,64],[55,59,62]]
bar=beat*4; chord_len=bar*2
k=0; tm=0.0
while tm<dur:
    ch=prog[k%4]
    for n in ch: add(tm,chord_len+0.8,note(n),0.05,'pad',0.5)
    add(tm,chord_len,note(ch[0]-12),0.07,'pad',0.5)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]
    for i in range(16):
        if tm>3.5: add(tm+i*beat/2,0.6,note(arp[i%4]),0.08,'pluck',0.3+0.4*(i%2))
    for b in range(8):
        if 6<tm+b*beat<42.5:
            add(tm+b*beat,0.4,0,0.35 if b%2==0 else 0.2,'kick')
            add(tm+b*beat+beat/2,0.05,0,0.03,'hat',0.6)
    tm+=chord_len; k+=1
fade=np.minimum(1,t/2.0)*np.minimum(1,(dur-t)/3.0)
out*=fade[:,None]
out/=np.max(np.abs(out))*1.12
pcm=(out*32767).astype(np.int16)
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
