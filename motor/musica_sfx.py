import numpy as np, wave, sys
SR=44100
def save(name,x):
    x=np.clip(x,-1,1); x=(x*32767*0.9).astype(np.int16)
    if x.ndim==1: x=np.stack([x,x],1)
    w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
def env(n,a=.005,r=.3):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/r)
def pluck(f,dur,r=.35):
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t)
    return s*env(n,.003,r)
D=sys.argv[1]; L=float(sys.argv[2])
# music: 104 bpm, C G Am F
bpm=104; beat=60/bpm; n=int(L*SR); mus=np.zeros(n)
notes={'C':[261.6,329.6,392.0],'G':[196.0,246.9,293.7],'Am':[220.0,261.6,329.6],'F':[174.6,220.0,261.6]}
bass={'C':130.8,'G':98.0,'Am':110.0,'F':87.3}
prog=['C','G','Am','F']; mel=[392,440,523.3,440,392,329.6,392,440, 329.6,293.7,261.6,293.7,329.6,392,329.6,293.7]
b=0;t=0.0;rng=np.random.default_rng(1)
while t<L:
    ch=prog[(b//4)%4]; i=int(t*SR)
    def add(sig,at):
        if at>=n: return
        e=min(n,at+len(sig)); mus[at:e]+=sig[:e-at]
    if b%4==0: add(.35*pluck(bass[ch],beat*4,.8),i)
    for k,f in enumerate(notes[ch]): add(.12*pluck(f,beat,.25),i+int(k*0.02*SR))
    add(.09*pluck(mel[b%16]*1,beat*.5,.18),i+int(beat*.5*SR))
    # shaker
    nz=rng.standard_normal(int(.05*SR))*env(int(.05*SR),.001,.015)*.06
    add(nz,i); add(nz,i+int(beat*.5*SR))
    b+=1;t+=beat
fade=np.ones(n); fl=int(1.5*SR); fade[-fl:]=np.linspace(1,0,fl)
save(D+'/music.wav',mus*fade*.8)
# sfx
def sweep(f0,f1,dur,r):
    m=int(dur*SR); t=np.arange(m)/SR; f=np.linspace(f0,f1,m); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(m,.002,r)
save(D+'/pop.wav',sweep(900,300,.15,.05))
nz=rng.standard_normal(int(.5*SR)); k=np.hanning(len(nz)); 
from numpy.fft import rfft,irfft
spec=rfft(nz); fr=np.fft.rfftfreq(len(nz),1/SR); spec*=np.exp(-((fr-1200)/900)**2)
save(D+'/whoosh.wav',irfft(spec)*k*6)
ding=pluck(1318.5,1.2,.5)+.5*pluck(1975.5,1.2,.4)
save(D+'/ding.wav',ding*.6)
save(D+'/bubble.wav',np.concatenate([sweep(400,1200,.08,.04) for _ in range(3)])*.8)
buzz=np.sign(np.sin(2*np.pi*220*np.arange(int(1.2*SR))/SR))*.15*np.minimum(1,np.linspace(0,8,int(1.2*SR)))*np.linspace(1,0,int(1.2*SR))
save(D+'/buzz.wav',buzz)
save(D+'/boing.wav',sweep(200,600,.3,.15)*.8)
# pito de árbitro (fútbol)
_t=np.arange(int(.7*SR))/SR
pito=np.sin(2*np.pi*2900*_t+3*np.sin(2*np.pi*32*_t))*(.6+.4*np.sign(np.sin(2*np.pi*16*_t)))*np.minimum(_t/.01,1)*np.minimum((.7-_t)/.05,1)*.5
save(D+'/pito.wav',pito)
