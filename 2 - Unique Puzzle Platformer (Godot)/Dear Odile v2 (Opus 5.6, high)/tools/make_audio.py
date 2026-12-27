# python tools/make_audio.py outdir  - everything synthesised here, nothing sampled
import numpy as np, sys, os, subprocess, wave
from concurrent.futures import ProcessPoolExecutor
SR=44100; OUT=sys.argv[1] if len(sys.argv)>1 else "assets/audio"
def env(n,a,d): 
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def lp(x,fc):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(2,min(fc,SR*.45),fs=SR,output='sos'),x)
def bp(x,a,b):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(2,[a,b],btype='band',fs=SR,output='sos'),x)
def wav(name,x):
    x=np.asarray(x); 
    if x.ndim==1: x=np.stack([x,x],1)
    p=os.path.join(OUT,name+".wav"); w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes()); w.close(); return p
rng=np.random.default_rng(3)
def noise(d): return rng.standard_normal(int(SR*d))
def sine(f,d): 
    n=int(SR*d); f=np.broadcast_to(f,(n,)) if np.ndim(f)==0 else f
    return np.sin(2*np.pi*np.cumsum(f)/SR)
def felt(f,d,v=1.0):
    n=int(SR*d); t=np.arange(n)/SR; x=np.zeros(n)
    for k in range(1,9):
        ff=f*k*np.sqrt(1+.0004*k*k)
        if ff>9000: break
        x+=np.sin(2*np.pi*ff*t+k)*np.exp(-t*(0.9+k*.75)*(f/220)**.35)*(1/k**1.75)*np.exp(-k*(1.1-v)*.6)
    x+=lp(rng.standard_normal(n),900)*np.exp(-t*60)*.10
    return x*np.minimum(1,t/.006)*v*.5
def pluck(f,d,v=1.0):
    n=int(SR*d); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*14)+.2*np.sin(2*np.pi*f*6.2*t)*np.exp(-t*30))*np.exp(-t*4.5)*np.minimum(1,t/.002)*v*.45
def bow(f,d,v=1.0):
    n=int(SR*d); t=np.arange(n)/SR; vib=1+.004*np.sin(2*np.pi*4.7*t)*np.minimum(1,t)
    ph=2*np.pi*np.cumsum(f*vib)/SR; x=sum(np.sin(k*ph)/k**1.6 for k in range(1,8))
    e=np.minimum(1,t/(d*.35))*np.minimum(1,(d-t)/(d*.35)); return lp(x*e,1600)*v*.22
def sfx():
    s={}
    s["jump"]=bp(noise(.16),700,3800)*env(int(SR*.16),.004,.035)*.5+sine(np.linspace(300,620,int(SR*.16)),.16)*env(int(SR*.16),.004,.05)*.22
    s["land"]=lp(noise(.2),500)*env(int(SR*.2),.002,.04)*1.6+bp(noise(.2),1500,5000)*env(int(SR*.2),.001,.018)*.25
    s["step"]=bp(noise(.07),900,4200)*env(int(SR*.07),.002,.014)*.35
    d=.42;n=int(SR*d); s["keep"]=(bp(noise(d),2200,7500)*np.abs(np.sin(np.linspace(0,26,n)))*env(n,.01,.13)*.55+pluck(523.25,d)*.55+pluck(783.99,d)*.35)
    d=.3;n=int(SR*d); s["grab"]=pluck(392,d)*.5+bp(noise(d),1800,6000)*env(n,.005,.05)*.35
    d=.35;n=int(SR*d); s["letgo"]=pluck(659.25,d)*.55+pluck(987.77,d)*.4+bp(noise(d),900,4000)*env(n,.01,.08)*.35
    d=.6;n=int(SR*d); s["ride"]=bp(noise(2.0),1500,5200)*.22*(.7+.3*np.sin(2*np.pi*11*np.arange(SR*2)/SR))
    d=.5;n=int(SR*d); s["die"]=bp(noise(d),500,6000)*(np.abs(np.sin(np.linspace(0,9*np.pi,n)**1.0))**.5)*env(n,.005,.16)*.7+sine(np.linspace(240,90,n),d)*env(n,.004,.12)*.4
    d=.4;n=int(SR*d); s["drop"]=sine(np.linspace(500,1250,n)**1.0,d)*env(n,.003,.07)*.45+pluck(1046.5,d)*.3
    d=.5;n=int(SR*d); s["spring"]=sine(180+420*np.linspace(0,1,n)+60*np.sin(np.linspace(0,70,n)),d)*env(n,.004,.14)*.45
    d=1.6; s["checkpoint"]=np.zeros(int(SR*d))
    for i,f in enumerate((392,493.88,587.33,783.99)):
        x=felt(f,1.2,.9); k=int(SR*.085*i); s["checkpoint"][k:k+len(x)]+=x*.6
    d=2.0; s["word"]=np.zeros(int(SR*d))
    for i,f in enumerate((659.25,880,1108.7,1318.5)):
        x=pluck(f,1.3,.9); k=int(SR*.07*i); s["word"][k:k+len(x)]+=x*.5
    d=.5;n=int(SR*d); s["crack"]=bp(noise(d),1200,6000)*(rng.random(n)>.985).astype(float).cumsum()%2*0+bp(noise(d)*(rng.random(n)>.99),700,5000)*env(n,.002,.2)*3
    d=.6;n=int(SR*d); s["crumble"]=bp(noise(d)*(rng.random(n)>.8),500,4500)*env(n,.01,.18)*1.1
    d=1.3;n=int(SR*d); s["crumple"]=bp(noise(d)*(rng.random(n)>.9),700,7000)*(np.abs(np.sin(np.linspace(0,14,n))))*env(n,.05,.5)*2.0
    s["ui"]=pluck(587.33,.2)*.4
    d=.09;n=int(SR*d); s["type"]=bp(noise(d),1500,7000)*env(n,.001,.012)*.5
    for k,x in s.items(): wav(k,np.asarray(x)*.8)
NOTE={n:i for i,n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def hz(s):
    p,o=(s[:-1],int(s[-1])); return 440*2**((NOTE[p]+12*(o+1)-69)/12)
SCALE=lambda root,mode:[root+x for x in mode]
MAJ=[0,2,4,5,7,9,11]; DOR=[0,2,3,5,7,9,10]; MIN=[0,2,3,5,7,8,10]; LYD=[0,2,4,6,7,9,11]; MIX=[0,2,4,5,7,9,10]
def m2f(m): return 440*2**((m-69)/12)
def rev(x,mix=.3,dec=2.2):
    from scipy.signal import fftconvolve
    r=np.random.default_rng(9); n=int(SR*dec); t=np.arange(n)/SR; out=[]
    for c in range(2):
        ir=lp(r.standard_normal(n),3800)*np.exp(-t*4.2/dec*1.4); ir[:int(.012*SR)]*=.2; ir/=np.sqrt((ir**2).sum())
        out.append(fftconvolve(x[:,c],ir))
    w=np.stack(out,1); L=len(x); y=x*(1-mix*.4); y=y.copy(); y+=w[:L]*mix; y[:n-1]+=w[L:L+n-1]*mix   # wrap tail: seamless loop
    return y
def track(name,seed,root,mode,bpm,prog,bars,feel,lead,bass=True,strings=.6,perc=0,beats=4,gain=.8):
    r=np.random.default_rng(seed); spb=60/bpm; bar=beats*spb; N=int(SR*bar*bars); X=np.zeros((N,2))
    def put(x,t,pan=0.0):
        i=int(t*SR)%N; idx=(i+np.arange(len(x)))%N
        np.add.at(X,(idx,0),x*(1-max(0,pan))); np.add.at(X,(idx,1),x*(1+min(0,pan)))
    deg=lambda d: root+12*(d//7)+mode[d%7]
    motif=[int(x) for x in r.choice([0,1,2,4,5,7],5)]; mr=sorted(r.choice(np.arange(0,beats*2),5,replace=False))
    for b in range(bars):
        c=prog[b%len(prog)]; T=b*bar; sec=(b//len(prog))%4
        ch=[c,c+2,c+4,c+6]
        if feel=="arp":
            pat=[0,2,4,7,4,2,9,4] if sec%2==0 else [0,4,7,9,7,4,2,4]
            for k in range(beats*2):
                if r.random()<.9: put(felt(m2f(deg(c+pat[k%8])),2.2,.55+.25*(k%4==0)),T+k*spb/2+r.normal(0,.004),-.3+.08*k)
        elif feel=="waltz":
            put(felt(m2f(deg(c)-12),2.5,.8),T,-.2)
            for k in range(1,beats): 
                for q in(2,4): put(felt(m2f(deg(c+q)),1.6,.45),T+k*spb+r.normal(0,.005),.2)
        elif feel=="pulse":
            for k in range(beats*4):
                if k%4!=3 or r.random()<.5: put(pluck(m2f(deg(c+[0,4,2,7][k%4])),.7,.32+.2*(k%8==0)),T+k*spb/4,.35*np.sin(k*1.3))
        elif feel=="slow":
            for q,d in enumerate(ch): put(felt(m2f(deg(d)),4.5,.6-.05*q),T+q*.045,-.2+.13*q)
        if bass: put(bow(m2f(deg(c)-24),bar*1.1,1.4),T); put(felt(m2f(deg(c)-24),3,.7),T)
        if strings and sec>0:
            for q in(0,2,4): put(bow(m2f(deg(c+q)),bar*1.35,strings),T-.1,[-.6,.1,.6][q//2])
        if lead and sec!=0:
            for j,(mm,q) in enumerate(zip(motif,mr)):
                if r.random()<.82:
                    d=ch[0]+mm+(7 if sec!=2 else 7); f=m2f(deg(d)); x=(felt(f,2.4,.95) if lead=="felt" else pluck(f,1.8,.8) if lead=="pluck" else bow(f,spb*1.6,1.5)); put(x,T+q*spb/2+r.normal(0,.006),.25)
        if perc:
            for k in range(beats*2):
                a=perc*(1 if k%4==2 else .4)*(.7+.6*r.random()); n=int(SR*.08); put(bp(r.standard_normal(n),2500,8000)*env(n,.001,.015)*a*.35,T+k*spb/2,.4)
                if k%4==0: n=int(SR*.25); put(np.sin(2*np.pi*np.cumsum(np.linspace(95,48,n))/SR)*env(n,.002,.07)*perc*.8,T+k*spb/2)
    X=rev(X,.42); X/=np.abs(X).max(); X=np.tanh(X*1.25)*gain*.62
    p=wav(name,X); subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p,"-c:a","libvorbis","-q:a","5",p[:-4]+".ogg"],check=True); os.remove(p); return name
T=[("m0",11,62,MAJ,72,[0,4,5,3],16,"slow","felt",True,.4,0,3,.7),
 ("m1",21,62,LYD,96,[0,4,1,5,3,4,0,1],32,"arp","felt",True,.5,.35,4),
 ("m2",32,65,MIX,132,[0,3,6,3,0,4,3,6],48,"waltz","pluck",True,.5,.45,3),
 ("m3",43,57,DOR,112,[0,3,0,6,2,3,4,0],32,"pulse","pluck",True,.55,.7,4),
 ("m4",54,54,MIN,104,[0,5,2,6,0,5,3,4],32,"pulse","bow",True,.7,.8,4),
 ("m5",65,57,MIN,126,[0,5,3,4,0,2,5,6],40,"arp","bow",True,.95,1.0,4),
 ("m6",76,62,MAJ,66,[0,4,5,3,0,2,3,4],24,"slow","felt",True,.8,0,4,.75)]
def go(a): return track(*a)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True); sfx()
    # wind / rain beds
    n=SR*8; t=np.arange(n)/SR
    w=lp(rng.standard_normal(n+SR),500)[SR:]*(.6+.4*np.sin(2*np.pi*t/8)); w2=lp(rng.standard_normal(n+SR),6000)[SR:]*.25
    for nm,x in(("wind",w*.9),("rain",w2+w*.4)):
        k=SR; x=x.copy(); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); x=x[:-k]; p=wav(nm,x*.6); subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p,"-c:a","libvorbis","-q:a","4",p[:-4]+".ogg"],check=True); os.remove(p)
    with ProcessPoolExecutor(7) as ex: print(list(ex.map(go,T)))
