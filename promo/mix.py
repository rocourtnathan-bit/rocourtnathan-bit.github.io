import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;D=48.0;N=int(SR*D);rng=np.random.default_rng(4)
mus=np.zeros((N,2));fx=np.zeros((N,2));vo=np.zeros(N);rev=np.zeros((N,2))
tt=lambda d:np.arange(int(SR*d))/SR
def flt(x,f,kind,o=2):return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
def put(bus,x,t,g=1,pan=0,send=0):
    i=int(t*SR);
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    bus[i:i+n]+=x[:n]*g
    if send:rev[i:i+n]+=x[:n]*g*send
hz=lambda m:440*2**((m-69)/12)
noise=lambda d:rng.standard_normal(int(SR*d))
def saw(f,d,det=(0,)):
    t=tt(d);o=0
    for k in det:
        p=(t*f*2**(k/1200)+rng.random())%1;o=o+2*p-1
    return o/len(det)**.6
fade=lambda x,a=.004,r=.02:x*np.minimum(1,np.arange(len(x))/(a*SR))*np.minimum(1,np.arange(len(x))[::-1]/(r*SR))
# instruments
def kick(p=1):t=tt(.42);return np.sin(2*np.pi*(46*t+ (150/28)*(1-np.exp(-28*t))))*np.exp(-t*8)*p+flt(noise(.42),3000,'high')*np.exp(-t*300)*.25
def clap():
    t=tt(.28);n=flt(noise(.28),[900,5200],'band');e=sum(np.where(t>=o,np.exp(-(t-o)*(22 if o>.02 else 160)),0) for o in(0,.011,.023));return n*e*.55
def hat(o=.04):t=tt(o*4);return flt(noise(o*4),8000,'high')*np.exp(-t/o*1.6)*.35
def bass(m,d):
    t=tt(d);x=saw(hz(m),d,(-6,6))*.5+np.sin(2*np.pi*hz(m-12)*t)*.8;return fade(flt(x,520,'low')*np.exp(-t*2.2),.004,.03)
def pluck(m,d=.35,b=3200):t=tt(d);x=saw(hz(m),d,(-9,0,8));return fade(flt(x,b,'low')*np.exp(-t*11),.002,.03)*.5
def stab(ms,d,cut=2600,a=.01):
    L=sum(saw(hz(m),d,(-14,-5,3,12)) for m in ms);Rr=sum(saw(hz(m),d,(-11,-3,6,15)) for m in ms);x=np.stack([L,Rr],1)/len(ms);x=flt(x,cut,'low');e=np.minimum(1,tt(d)/a)*np.minimum(1,(d-tt(d))/.12);return x*e[:,None]
def boom(d=1.6,f=38):t=tt(d);return np.sin(2*np.pi*(f*t+(90/9)*(1-np.exp(-9*t))))*np.exp(-t*2.6)+flt(noise(d),700,'low')*np.exp(-t*7)*.9
def crash(d=2):t=tt(d);return flt(noise(d),3500,'high')*np.exp(-t*2.6)*.35
def whoosh(d,lo=300,hi=5000,peak=.6):
    t=tt(d);n=noise(d);o=np.zeros_like(n);B=24;e=np.where(t<peak*d,(t/(peak*d))**2.2,((d-t)/(d-peak*d))**1.6)
    # crossfaded band-pass bank = sweeping filter
    for i in range(B):
        f=lo*(hi/lo)**(i/(B-1));c=i/(B-1);w=np.exp(-((np.minimum(t/(peak*d),1)-c)*7)**2);o+=flt(n,[f*.8,min(f*1.3,21000)],'band')*w
    return o*e*1.5
def riser(d):t=tt(d);x=whoosh(d,300,9000,.98)*.8;return x+np.sin(2*np.pi*np.cumsum(180*2**(t/d*2.2))/SR)*(t/d)**3*.16
def click(f=2200,d=.05):t=tt(d);return np.sin(2*np.pi*f*t*(1-t*3))*np.exp(-t*110)*.6+flt(noise(d),2500,'high')*np.exp(-t*350)*.5
def pinch():a=click(1500,.06);b=click(2600,.06);o=np.zeros(int(.1*SR));o[:len(a)]+=a*.7;o[int(.035*SR):int(.035*SR)+len(b)]+=b;return o
def tick(m):t=tt(.25);f=hz(m);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*22)*.4
def clunk(m):
    t=tt(.35);return np.sin(2*np.pi*hz(m)*t)*np.exp(-t*17)*.5+np.sin(2*np.pi*75*t*(1-t*.6))*np.exp(-t*15)*1.0+flt(noise(.35),[1500,7000],'band')*np.exp(-t*70)*.9+np.sin(2*np.pi*3120*t)*np.exp(-t*50)*.12
def shatter():
    o=np.zeros(int(1.6*SR))
    for _ in range(85):
        s=min(rng.exponential(.18),1.2);d=.05+rng.random()*.18;t=tt(d);f=2200+rng.random()*6500;g=np.sin(2*np.pi*f*t)*np.exp(-t*(20+rng.random()*30))*np.exp(-s*2.2);i=int(s*SR);o[i:i+len(g)]+=g*.22
    t=tt(1.6);return o+flt(noise(1.6),2500,'high')*np.exp(-t*14)*.55
def pop(m=72):t=tt(.16);return np.sin(2*np.pi*(hz(m)*t+ 18*(1-np.exp(-40*t))/6))*np.exp(-t*26)*.7
# ---- SFX synced to picture
P=lambda *a,**k:put(fx,*a,**k)
P(tick(80),.3,.5,.3,1);P(whoosh(.8,200,1500),.35,.12,.3,.5)
for i,m in enumerate((53,56,60)):P(clunk(m+12),2.52+i*.25,.55,(-.5,0,.5)[i],.5)
P(pinch(),3.74,.8,0,.3);P(riser(1.35),2.63,.55,0,.3)
P(boom(),4,1.0,0,.3);P(shatter(),4,.75,0,.5);P(crash(),4,.5,0,.4)
P(pinch(),5.88,.8);P(whoosh(.5,300,4000,.85),5.5,.4);P(boom(1.2,42),6,.8,0,.3);P(whoosh(.8,6000,500,.12),6,.7,0,.4)
for i,m in enumerate((72,75,77,79,82,84)):P(tick(m),6.45+i*.15,.45,(-.6,-.2,.1,-.3,.4,.6)[i],.6)
P(pop(74),8.38,.6,.4,.4);P(whoosh(.5),7.95,.3);P(pop(79),9.72,.6,.4,.4);P(whoosh(.45),9.35,.3)
P(pinch(),10.88,.8);P(whoosh(.5,500,6000,.95),10.97,.6);P(clunk(60),11.45,1,0,.5);P(whoosh(.6,300,6000,.6),11.62,.7,-.3,.3)
for i in range(8):P(tick(65+[0,3,7,10,12,15,19,22][i]),12.15+i*.07,.45,-.7+i*.2,.6)
P(whoosh(.35,500,7000,.95),13.62,.5)
for i in range(8):P(click(900+i*160),13.80+i*.018,.4)
P(clunk(53),13.95,1,0,.4)
P(whoosh(.3,1500,7000,.4),14.7,.55,-.3,.2);P(boom(.9,45),15,.6,0,.3);P(whoosh(.9,250,2500,.5),14.75,.35,.5)
P(whoosh(.5),15.7,.4);P(pinch(),16.72,1,.1,.3);P(pop(68),16.78,.4)
def drone():
    d=6.0;t=tt(d);b=16;T=b+t
    # pitch follows how hard it is being pushed around
    v=np.interp(T,[16,16.8,17.05,17.25,17.5,17.75,18.05,18.4,18.7,18.95,19.4,19.75,20.4,21.35,22],[0,.1,1,.2,1,.2,.4,0,.8,0,1,0,.1,.5,1.6])
    ph=2*np.pi*np.cumsum(118*(1+.22*v))/SR;x=sum(np.sin(ph*k*q)/k for k in(1,2,3,4,6) for q in(1,1.013));x=flt(x,1800,'low')+flt(noise(d),[800,3000],'band')*.12
    g=np.interp(T,[16,16.4,21.2,21.85,22],[0,.5,.7,1.6,0]);return x*g*.07
P(drone(),16,1,0,.15)
P(whoosh(.5),17.0,.3,-.5);P(whoosh(.55),17.35,.3,.5);P(pop(63),18.05,.5);P(whoosh(.6),18.45,.35,-.4);P(whoosh(.75),19.05,.4,.4)
P(whoosh(.5,200,2000),19.9,.3,-.6)
t=tt(1);P(np.sin(2*np.pi*np.cumsum(220*2**(t*1.4))/SR)*np.sin(np.pi*t)**1*.18,20.4,1,0,.5);P(whoosh(.75,250,9000,.93),21.3,.9,0,.3);P(boom(1,40),22,.6,0,.2)
for i in range(5):
    P(whoosh(.45,400,5000,.95),22.58+i,.5,(-.5,-.4,.3,-.5,.4)[i]);P(clunk((53,56,60,63,65)[i]),23+i,1.15,0,.4);P(tick((77,80,84,87,89)[i]),23.02+i,.4,.2,.8)
P(whoosh(.62,900,5000,.9),27.33,.45,.5);P(clunk(48),27.93,.6)
P(boom(2.2,36),28,1.1,0,.4);P(crash(2.5),28,.55,0,.4)
t=tt(2);P(flt(noise(2),[250,1500],'band')*np.minimum(1,t/.8)*np.minimum(1,(2-t)/.3)*.12+np.sin(2*np.pi*np.cumsum(60+110*np.minimum(1,t/.9))/SR)*np.minimum(1,t)*np.minimum(1,(2-t)/.3)*.08,28,1)
for i in range(1,8):P(whoosh(.36,600,7000,.45),30+i*.5-.16,.6,(-.4 if i%2 else .4),.2);P(pop(65+[0,3,5,7,10,12,15][i-1]),30+i*.5,.35,0,.4)
P(whoosh(.9,6000,300,.15),34,.7,0,.4);P(boom(1,42),34,.5)
for i in range(15):P(tick(65+[0,3,5,7,10][i%5]+12*(i//5)),34.5+i*.125,.32,-.7+(i%5)*.35,.6)
P(whoosh(.6,400,6000,.9),36.45,.5)
P(pop(65),37.08,.6,0,.7);P(whoosh(.7,300,2500,.4),37.05,.25,0,.4)
for i in range(16):P(tick(84+[0,3,7,10,12][rng.integers(5)]),39+i*.15+rng.random()*.06,.09,rng.random()*1.6-.8,1.2)
P(whoosh(.9,8000,500,.7)[::-1],41.4,.4);P(shatter()[::-1],42.5-1.6,.55,0,.4)
P(boom(2.4,36),42.5,1.0,0,.4);P(crash(2.6),42.5,.45,0,.5);P(pop(77),44.92,.6,0,.5);P(pinch(),45.9,1,.1,.4);P(tick(89),46,.5,0,1);P(tick(84),46.0,.4,0,1)
# ---- MUSIC 120bpm, Fm Db Ab Eb
CH=[(53,56,60,63),(49,56,60,65),(51,56,60,63),(51,55,58,65)];RT=[41,37,44,39]
bar=lambda t:int(t//2)%4
M=lambda *a,**k:put(mus,*a,**k)
kicks=[]
def K(t,g=1):M(kick(),t,.85*g);kicks.append((t,g))
# intro
x=stab((29,41,48),4.2,260,1.5);M(x,0,.5,send=.3)
for t in(1,1.0+.22,2,2.22,3,3.22):M(flt(kick(),180,'low'),t,.5 if t%1==0 else .3)
def groove(a,b,lv,skip=()):
    t=a
    while t<b-1e-6:
        c=CH[bar(t)];r=RT[bar(t)];s=round((t-a)/.125);q=(s%16)
        if t not in skip:
            if s%4==0:K(t)
            if s%8==4 and lv>0:M(clap(),t,.6,0,.25)
            if s%4==2:M(hat(.07),t,.55,.2)
            elif s%2==1 and lv>0:M(hat(.025),t,.32,-.25)
            if q in(2,3,6,10,11,14):M(bass(r-(12 if r>43 else 0),.24),t,.55)
            if lv>0 and q in(0,3,6,8,11,14):M(pluck(c[[0,2,3,1,2,3][(0,3,6,8,11,14).index(q)]]+12),t,.42,(-.4,.4)[s%2],.5)
            if lv>1:
                if q in(0,6,12):M(stab([m+12 for m in c]+[c[0]],.42 if q<12 else .3,3800),t,.62,send=.35)
                M(pluck(c[s%4]+24,.2,5000),t,.17,(-.7,.7)[s%2],.7)
        t=round(t+.125,3)
groove(4,11.5,1)
M(stab([m+12 for m in CH[0]],1.6,1800),4,.55,send=.5);M(stab([m+12 for m in CH[1]],1.6,2200),6,.55,send=.5)
for b in(8,10):M(stab(CH[bar(b)],2,900,.3),b,.4,send=.3)
groove(12,13.5,1)
# hands: sparse, then in
K(14);M(clap(),14.5,.4,0,.6);K(15);M(stab((41,53,60),1.0,700),14,.5,send=.4);M(stab([m+12 for m in CH[3]],.9,2400),15,.55,send=.6)
groove(16,21.5,1)
for b in(16,18,20):M(stab(CH[bar(b)],2,800,.4),b,.38,send=.3)
# build
for i in range(12):K(22+i*.5,.85)
for i in range(6):M(bass(29,.9),22+i,.5)
for i in range(3):M(stab([m for m in CH[(11+i)%4]],2,500+i*650,.2),22+i*2,.5,send=.4)
for i in range(48):M(hat(.02),22+i*.125,.15+.25*i/48,(-.3,.3)[i%2])
t=26.0
while t<27.0:M(clap(),t,.35);t+=.25
while t<27.75:M(clap(),t,.4);t+=.125
M(riser(2.6),25.25,.5)
# drop
groove(28,36.5,2)
M(whoosh(.5,400,8000,.95),36.5,.3)
# break
for i,b in enumerate((37,39,41)):M(stab([m+(12 if j else 0) for j,m in enumerate(CH[(0,1,2)[i]])],2.2 if i<2 else 1.3,1000,.5),b,.42,send=.8)
for i in range(18):M(pluck(CH[(0,1,2)[min(2,i//8)]][i%4]+24,.3,2600),37+i*.25,.17,(-.5,.5)[i%2],1)
M(riser(1.4),41.1,.35)
# outro
M(stab([m+12 for m in CH[0]]+[41],3.4,3600),42.5,.7,send=.7)
t=42.5
for i in range(7):
    K(42.5+i*.5,.8)
    if i%2:M(clap(),42.5+i*.5,.5,0,.3)
    M(hat(.06),42.75+i*.5,.4,.2)
for i in range(28):
    c=CH[0] if i<16 else CH[1];M(pluck(c[(0,2,3,1)[i%4]]+12,.3),42.5+i*.125,.24,(-.4,.4)[i%2],.6)
M(stab([m+12 for m in CH[0]]+[41,29],1.9,2600),46,.7,send=1);K(46);P(boom(1.6,40),46,.5,0,.4)
# ---- voice
for n,t in dict(a=1.15,b=4.35,c=7.95,d=14.15,e1=16.12,e2=17.98,e3=20.0,f=22.2,g=30.12,h=37.2,i=43.3).items():
    x,sr=sf.read(f'vo/{n}.wav');x=resample_poly(x,2,1);x=x/np.sqrt(np.mean(x[abs(x)>.02]**2))*.16;i=int(t*SR);vo[i:i+len(x)]+=x
    print(n,t,round(t+len(x)/SR,2))
vo=flt(vo,85,'high');vo=vo+flt(vo,[2500,6000],'band')*.25;vo=np.tanh(vo*2.2)/2.0
w=SR//60;e=np.sqrt((vo[:N//w*w].reshape(-1,w)**2).mean(1));e=np.convolve(e,np.ones(5)/5,'same');json.dump([round(float(min(1,v/.2)),3) for v in e],open('site/env.json','w'))
# sidechains
sc=np.ones(N)
for t,g in kicks:
    i=int(t*SR);d=tt(.3);k=1-.55*g*np.exp(-d*13)
    sc[i:i+len(k)]=np.minimum(sc[i:i+len(k)],k[:max(0,N-i)])
ve=np.repeat(e,w);ve=np.pad(ve,(0,N-len(ve)));ve=np.convolve(np.clip(ve/.05,0,1),np.ones(SR//5)/(SR//5),'same')
kd=np.zeros((N,2))
for t,g in kicks:put(kd,kick(),t,.4*g)
ir=rng.standard_normal((int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/SR*3.6)[:,None];ir=flt(flt(ir,250,'high'),6500,'low');ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(rev[:,c],ir[:,c])[:N] for c in(0,1)],1)
vw=fftconvolve(vo,ir[:,0]*.5)[:N]
duck=(1-.52*ve)[:,None]
out=(mus*sc[:,None]*.5+kd)*duck+fx*.62*(1-.3*ve)[:,None]+wet*.42*duck+(vo*1.45+vw*.10)[:,None]
out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
out=np.tanh(out/np.abs(out).max()*1.9)*.92
sf.write('mix.wav',out,SR);print('voice/music rms',np.sqrt((vo**2).mean()),np.sqrt((mus**2).mean()),np.sqrt((fx**2).mean()))
for a in range(0,48,4):print(a,round(20*np.log10(np.sqrt((out[a*SR:(a+4)*SR]**2).mean())+1e-9),1),end=' | ')
