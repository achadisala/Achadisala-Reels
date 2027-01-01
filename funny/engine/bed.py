import numpy as np, wave, sys
# usage: bed.py out.wav <total secs> <cut1> <cut2> [hook end, extra camera cuts...]
OUT=sys.argv[1]; TOT=float(sys.argv[2]); C1=float(sys.argv[3]); C2=float(sys.argv[4])
EX=[float(x) for x in sys.argv[5:]]
SR=44100; N=int(TOT*SR)
out=np.zeros(N)
def note(f,st,dur,amp,dec=8):
    i=int(st*SR); n=min(int(dur*SR),N-i)
    if n<=0: return
    tt=np.arange(n)/SR
    w=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt)+0.1*np.sin(2*np.pi*4*f*tt))*np.exp(-dec*tt)
    out[i:i+n]+=amp*w
beat=60/144
mel=[523,659,784,659,587,698,880,698]; bass=[131,131,175,196]
k=0; x=0.0
while x<TOT:
    note(mel[k%8],x,0.4,0.10,10)
    if k%2==0: note(bass[(k//4)%4],x,0.5,0.16,5)
    k+=1; x+=beat/2
i=int(C1*0.72*SR); n=int(0.5*SR); tt=np.arange(n)/SR
f=300+200*np.sin(2*np.pi*12*tt)*np.exp(-4*tt); ph=2*np.pi*np.cumsum(f)/SR
out[i:i+n]+=0.25*np.sin(ph)*np.exp(-5*tt)
rng=np.random.default_rng(0)
for c in (C1-0.12,C2-0.12):
    i=int(c*SR); n=int(0.35*SR); env=np.sin(np.linspace(0,np.pi,n))
    nz=np.convolve(rng.normal(0,1,n),np.ones(8)/8,'same'); out[i:i+n]+=0.22*nz*env
for f0,a in ((1568,0.18),(2093,0.12)): note(f0,C2+0.2,1.2,a,3)
# opening hit on frame 0 (boom + cartoon 'boing') and a short pop on every camera cut, so the ear is caught before the thumb moves
if EX:
    n=int(0.5*SR); tt=np.arange(n)/SR
    out[:n]+=0.55*np.sin(2*np.pi*(55*tt+6*(1-np.exp(-18*tt))))*np.exp(-9*tt)+0.25*np.sin(2*np.pi*np.cumsum(420+260*np.sin(2*np.pi*14*tt)*np.exp(-5*tt))/SR)*np.exp(-6*tt)
    for c in [0.3,0.6]+EX:
        i=int(c*SR); n=min(int(0.09*SR),N-i); tt=np.arange(n)/SR; out[i:i+n]+=0.3*np.sin(2*np.pi*(500+4500*tt)*tt)*np.exp(-30*tt)
m=int(0.4*SR); out[-m:]*=np.linspace(1,0,m)
d=(np.clip(out,-1,1)*32767).astype(np.int16); st=np.repeat(d[:,None],2,1)
w=wave.open(OUT,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
