# Generates every sound in assets/sfx and assets/music from scratch (royalty-free).
# Run from the project root:  python3 scripts/gen_audio.py   (needs numpy + scipy)
import numpy as np, wave
from scipy import signal
SR=44100
rng=np.random.default_rng(11)
T=lambda d: np.arange(int(SR*d))/SR
def bp(x,lo,hi,o=2): return signal.sosfilt(signal.butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def lp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,'lowpass',fs=SR,output='sos'),x)
def hp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,'highpass',fs=SR,output='sos'),x)
def verb(x,decay=0.35,mix=0.25):
    n=int(SR*decay*3); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(SR*decay)); ir=lp(ir,5000)
    w=signal.fftconvolve(x,ir); w/=(np.abs(w).max()+1e-9)
    out=np.zeros(len(w)); out[:len(x)]=x*(1-mix); out+=w*mix*np.abs(x).max(); return out
def save(name,x,peak=0.8):
    x=x/(np.abs(x).max()+1e-9)*peak
    if x.ndim==1: x=np.stack([x,x],1)
    with wave.open(f'assets/{name}.wav','w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())

def pencil(d):
    t=T(d); n=bp(rng.standard_normal(len(t)),1800,7000)
    ph=np.cumsum(5.5*(1+0.4*lp(rng.standard_normal(len(t)),4)*30))/SR
    strokes=np.abs(np.sin(np.pi*ph))**0.6
    grain=0.7+0.3*lp(np.abs(rng.standard_normal(len(t))),60)*4
    return n*strokes*grain*np.minimum(1,t/0.02)*np.minimum(1,(d-t)/0.06)
save('sfx/scribble',pencil(1.0),0.5); save('sfx/scribble-short',pencil(0.6),0.5)
t=T(0.18); f=520*np.exp(-t*9)+260
save('sfx/pop',verb(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*28)*np.minimum(1,t/0.004),0.08,0.15),0.7)
t=T(0.08); x=np.sin(2*np.pi*1500*t)*np.exp(-t*90)+0.6*np.sin(2*np.pi*3100*t)*np.exp(-t*140)+0.3*bp(rng.standard_normal(len(t)),2000,6000)*np.exp(-t*200)
save('sfx/tick',verb(x,0.05,0.12),0.6)
t=T(0.09); save('sfx/key',bp(rng.standard_normal(len(t)),900,5000)*np.exp(-t*110)+0.5*np.sin(2*np.pi*220*t)*np.exp(-t*60),0.6)
t=T(1.6); x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*dk) for f,a,dk in [(880,1,3),(1767,.5,4.5),(2637,.3,6),(3555,.18,8),(5274,.08,11)])
save('sfx/ding',verb(x*np.minimum(1,t/0.003),0.5,0.3),0.7)
def mar(f,d=0.9):
    t=T(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*18))*np.exp(-t*6)*np.minimum(1,t/0.003)
x=np.zeros(int(SR*1.4))
for k,(f,g) in enumerate([(659.25,1),(987.77,1),(1318.5,.9)]):
    m=mar(f)*g; o=int(SR*.13*k); x[o:o+len(m)]+=m[:len(x)-o]
save('sfx/success',verb(x,0.45,0.3),0.7)
d=0.7; t=T(d); n=rng.standard_normal(len(t)+4096); out=np.zeros(len(t)); B=1024
for i in range(0,len(t)-B,B//2):
    fc=300+3200*np.sin(np.pi*(i/len(t)))**2
    out[i:i+B]+=bp(n[i:i+2*B],fc*0.6,fc*1.6)[B:2*B]*np.hanning(B)
save('sfx/whoosh',out*np.sin(np.pi*t/d)**1.5,0.6)
d=0.35; t=T(d); save('sfx/page',bp(rng.standard_normal(len(t)),1200,9000)*(np.exp(-((t-0.08)/0.05)**2)+0.6*np.exp(-((t-0.22)/0.04)**2)),0.5)

# lo-fi bed: 80 BPM, 16 bars = 48 s, seamless loop
bpm=80; beat=60/bpm; bar=4*beat; bars=16; L=int(SR*bar*bars); mix=np.zeros((L,2))
mid=lambda m: 440*2**((m-69)/12)
def ep(f,d,vel=1):
    t=T(d); mod=np.sin(2*np.pi*f*t)*1.6*np.exp(-t*3.5)
    x=np.sin(2*np.pi*f*t+mod)*np.exp(-t*1.6)+0.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*5)
    return x*np.minimum(1,t/0.01)*np.minimum(1,(d-t)/0.15)*vel
def add(x,at,pan=0.0,g=1.0):
    i=int(SR*at)%L; n=min(len(x),L-i); l=g*np.cos((pan+1)*np.pi/4); r=g*np.sin((pan+1)*np.pi/4)
    mix[i:i+n,0]+=x[:n]*l; mix[i:i+n,1]+=x[:n]*r
    if n<len(x): mix[:len(x)-n,0]+=x[n:]*l; mix[:len(x)-n,1]+=x[n:]*r
chords=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]; bass=[41,40,38,36]
for b in range(bars):
    ch=chords[b%4]; t0=b*bar
    for j,m in enumerate(ch): add(ep(mid(m),bar*0.98,0.5),t0+j*0.018+rng.uniform(0,.01),pan=(j-1.5)*0.25,g=0.22)
    if b%2==1: add(ep(mid(ch[-1]+12),beat*1.5,0.35),t0+2.5*beat,pan=0.3,g=0.14)
    for at,dur in [(0,1.6),(2.5,1.2)]:
        t=T(beat*dur); f=mid(bass[b%4])
        add((np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*1.2)*np.minimum(1,t/0.01)*np.minimum(1,(beat*dur-t)/0.05),t0+at*beat,g=0.30)
    for k in [0,2.5]:
        t=T(0.25); add(np.sin(2*np.pi*np.cumsum(45+70*np.exp(-t*30))/SR)*np.exp(-t*14),t0+k*beat,g=0.38)
    for k in [1,3]:
        t=T(0.16); add(bp(rng.standard_normal(len(t)),700,3500)*np.exp(-t*26)+0.3*np.sin(2*np.pi*190*t)*np.exp(-t*30),t0+k*beat+0.012,pan=0.1,g=0.13)
    for k in np.arange(0,4,0.5):
        off=(k*2)%2==1; t=T(0.05); add(hp(rng.standard_normal(len(t)),7000)*np.exp(-t*90),t0+k*beat+(0.035 if off else 0),pan=-0.3,g=0.05*(0.6 if off else 1))
for c in range(2): mix[:,c]=lp(mix[:,c],3800,3)
hiss=bp(rng.standard_normal(L),500,6000)*0.006
cr=np.zeros(L); pos=rng.integers(0,L,int(bars*bar*6)); cr[pos]=rng.uniform(-1,1,len(pos)); cr=bp(cr,1500,8000)*0.25
mix[:,0]+=hiss+cr; mix[:,1]+=np.roll(hiss,777)+np.roll(cr,333)
save('music/lofi-bed',np.tanh(mix*1.4),0.7)  # then: ffmpeg -i assets/music/lofi-bed.wav -b:a 160k assets/music/lofi-bed.mp3
