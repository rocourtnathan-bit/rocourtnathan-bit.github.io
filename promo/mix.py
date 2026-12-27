import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
TL=json.load(open('site/timeline.json'));SR=48000;D=float(TL['total']);N=int(SR*D);rng=np.random.default_rng(4)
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

# ---- cues come from the same timeline as the picture
SCN={s['id']:s for s in TL['scenes']}
def q(id,w):
    for c,a,b in SCN[id]['cl']:
        i=c.lower().find(w.lower())
        if i>=0:return SCN[id]['start']+a+(b-a)*i/len(c)
    raise SystemExit('cue '+w)
S0=lambda id:SCN[id]['start'];E0=lambda id:S0(id)+SCN[id]['dur']
bt=lambda t:round(t*2)/2
P=lambda *a,**k:put(fx,*a,**k);M=lambda *a,**k:put(mus,*a,**k)
CH=[(53,56,60,63),(49,56,60,65),(51,56,60,63),(51,55,58,65)];RT=[41,37,44,39];bar=lambda t:int(t//2)%4;kicks=[]
def K(t,g=1):M(kick(),t,.85*g);kicks.append((t,g))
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

def cut(t,p=.95):P(whoosh(.5,400,7000,.85),t-.42,.5);P(boom(.9,44),t,.45,0,.2)
def typ(t0,t1,n):
    for i in range(n):P(click(1500+rng.random()*900,.04),t0+(t1-t0)*i/n+rng.random()*.02,.26,rng.random()*.6-.3)
def hit(t,g=1):P(boom(2,37),t,g,0,.3);P(crash(2.2),t,.5*g,0,.4)
# 1 hello
a=q('hello',"I'm Sam")-.15;b=q('hello','I live');c=q('hello','You talk')
P(tick(80),.05,.4,0,1);P(shatter()[::-1],a+.45-1.6,.5,0,.4);P(clunk(53),a+.4,.7,0,.5)
P(shatter(),b-.15,.55,0,.4);P(whoosh(.7,300,6000,.8),b-.35,.6);P(pinch(),b+.4,.8);hit(b+.45,1);P(tick(84),c,.35,0,.8);P(tick(89),q('hello','and I get'),.35,0,.8)
M(stab((29,41,48),b+.9,260,.8),0,.5,send=.3);groove(bt(b+.45),S0('talk'),1)
# 2 talk: the music really stops on "Pause"
p=q('talk','Pause');k=q('talk','or keep');z=q('talk','I keep up');cut(S0('talk'));typ(S0('talk')+.25,p-.15,16);typ(k,z-.05,16)
groove(S0('talk'),int((p-.05)*8)/8,1);M(stab(CH[0],max(.4,k-p+.2),500,.05),p,.12,send=1);P(tick(72),p,.35,0,1.2);groove(bt(z),E0('talk'),1);P(whoosh(.6,300,6000,.8),z-.45,.5);P(pop(77),z,.5,0,.4)
# 3 quick
a=q('quick','Two');s=q('quick','Scores');cut(S0('quick'))
n=int((s-.42-a+.35)/.1)
for i in range(max(1,n)):P(click(2600,.03),a-.35+i*.1,.28,(-.2,.2)[i%2])
P(tick(89),s-.4,.6,0,.8)
for i,w in enumerate(('Scores','weather','news')):t=q('quick',w)-.08;P(whoosh(.3,600,6000,.8),t-.2,.35,(-.6,0,.6)[i]);P(pop((65,68,72)[i]),t,.6,(-.5,0,.5)[i],.4)
groove(S0('quick'),E0('quick'),1);P(whoosh(.5,500,8000,.8),E0('quick')-.4,.6,.3)
# 4 work
for i,w in enumerate(('Open','click','type,','scroll','search')):t=q('work',w);P(pinch() if i in(0,1,4) else pop(70),t-.03,.9,0,.25);P(tick((65,68,72,75,80)[i]),t,.35,.3,.6)
typ(q('work','type,'),q('work','type,')+.42,9);typ(q('work','search')+.05,q('work','search')+.42,8);P(whoosh(.5,300,2500,.5),q('work','scroll'),.4,.4)
groove(S0('work'),E0('work'),1)
# 5 monitor
P(whoosh(1.1,300,4000,.35),S0('monitor'),.6);groove(S0('monitor'),E0('monitor'),1)
for i in range(4):P(tick((77,80,84,87)[i]),S0('monitor')+.7+i*1.0,.2,.6,.6);P(np.sin(2*np.pi*np.cumsum(420+700*tt(.13)/.13)/SR)*np.exp(-tt(.13)*14)*.4,S0('monitor')+.9+i*1.05,.35,-.6,.2)
P(whoosh(.55,300,9000,.92),E0('monitor')-.5,.7)
# 6 research
a=q('research',"I'll read");b=q('research','spreadsheet');r0=S0('research')
hit(r0,.5);K(r0);K(r0+.5);M(stab([m+12 for m in CH[bar(r0)]],1.6,1500,.02),r0,.45,send=.6)
for i in range(12):t=a-.25+i*(b-a-.75)/12;P(whoosh(.35,700,7000,.7),t-.1,.28,(-.6,.6)[i%2]);P(pop(60+[0,3,5,7,10,12][i%6]+12*(i//6)),t+.12,.3,(-.5,.5)[i%2],.3)
g0=bt(a);t=g0
while t<bt(b)-.01:K(t,.7);M(bass(29,.4),t,.5);M(clap(),t+.25,.25);t+=.5
M(riser(b-a),a,.5);hit(b,1.05);groove(bt(b),E0('research'),2)
for w,m in(('Ratings',72),('costs',75),('sources',79)):
    t=q('research',w)
    for i in range(5):P(tick(m+[0,3,5,7,12][i]),t+i*.06,.32,-.4+i*.2,.6)
# 7 sees
cut(S0('sees'));a=q('sees','screen');b=q('sees','camera');c=q('sees','just ask');P(pop(65),a-.05,.6,-.5,.4);P(whoosh(.4),a-.3,.35,-.5);P(pop(70),b-.05,.6,.5,.4);P(whoosh(.4),b-.3,.35,.5);P(click(3200),b+.12,.6,.5,.4);P(pop(77),c,.55,0,.4)
groove(S0('sees'),E0('sees'),1);P(whoosh(.6,250,9000,.93),E0('sees')-.55,.7)
# 8 organize
for i,w in enumerate(('Reminders','timers','lists','calendar','schoolwork')):
    t=q('organize',w)-.06;P(clunk((53,56,60,63,65)[i]),t-(.12 if i==4 else 0),.25 if i==4 else .6,-.6+i*.3,.35)
    if i==0:P(tick(92),t+.05,.5,-.6,1.2);P(tick(92),t+.2,.35,-.6,1.2)
    if i==1:[P(click(2800,.03),t+.15*j,.3,-.3) for j in range(4)]
    if i==2:[P(tick(80+j*2),t+.2+j*.13,.25) for j in range(4)]
t=q('organize','Handled');hit(t,.8);[P(tick((77,80,84,89,92)[i]),t+i*.05,.35,-.6+i*.3,.8) for i in range(5)]
groove(S0('organize'),E0('organize'),2);P(whoosh(.5,300,8000,.85),E0('organize')-.45,.5)
# 9 brain: breakdown
r0=S0('brain');b=q('brain','And this');e=q('brain','explore');L=SCN['brain']['dur']
for i in range(int(L//2)+1):
    d=min(2.3,L-i*2)
    if d>.4:M(stab([m+(12 if j else 0) for j,m in enumerate(CH[bar(r0+i*2)])],d,900+i*350,.4),r0+i*2,.5,send=.8)
for i in range(int((L-.5)*4)):M(pluck(CH[bar(r0+i*.25)][i%4]+24,.3,2600),r0+i*.25,.17,(-.5,.5)[i%2],1)
for i in range(46):P(tick(80+[0,3,5,8,12][rng.integers(5)]),r0+.1+i*(b-r0)/46,.1+.1*i/46,rng.random()*1.6-.8,1)
P(boom(1.4,40),b,.6,0,.5);[P(pop(68+[0,3,5,7,10,12][i]),b+.4+i*.14,.3,(-.5,.5)[i%2],.6) for i in range(6)]
P(riser(max(1,E0('brain')-e+.35)),e-.35,.6,0,.3)
# 10 markets
r0=S0('markets');hit(r0,.8);a=q('markets','research');p=q('markets','practice');f=q('markets','pretend')
for i in range(40):P(tick(65+[0,3,5,7,10][i%5]+3*(i//5)),r0+.1+i*.045,.13,-.8+i*.04,.4)
P(pop(70),a,.5,.4,.4);[P(tick(80+j*3),a+.15+j*.12,.3,.4,.4) for j in range(3)];P(whoosh(.4),p-.3,.4);P(pop(65),p,.6,-.3,.4)
[P(click(2400,.03),p+i*.05,.25,-.3) for i in range(12)];P(clunk(41),f,1.3,0,.4);P(boom(1.2,40),f,.9,0,.3);groove(r0,E0('markets'),1)
# 11 show3d
r0=S0('show3d');p=q('show3d','pull');cut(r0);P(whoosh(.8,250,4000,.5),r0+.05,.5);P(pop(77),r0+.3,.4,0,.4)
t=r0
while t<bt(p)-.01:K(t,.8);M(bass(29,.4),t,.5);M(hat(.05),t+.25,.4);t+=.5
M(riser(max(.8,p-r0-.2)),r0+.2,.5);P(pinch(),p-.05,.8);hit(p,.45);hit(q('show3d','apart')+.55,.9)
for i in range(8):P(clunk(53+[0,3,7,10,12,15,19,22][i]),p+.05+i*.06,.35,-.7+i*.2,.5)
groove(bt(p),E0('show3d'),2);t=E0('show3d')-.35
for i in range(8):P(click(900+i*160),t-.18+i*.018,.4)
P(clunk(53),t,1,0,.4);P(whoosh(.35,500,7000,.95),t-.33,.5)
# 12 ais
r0=S0('ais');D1=SCN['ais']['dur'];k=(D1-.6)/3.3;P(whoosh(.7,300,5000,.4),r0,.5);[P(pop(m),r0+at*k,.6,pn,.4) for m,at,pn in((68,.75,-.5),(75,1.45,.5),(80,2.15,-.5))];P(tick(84),q('ais','live'),.5,0,.6)
groove(r0,E0('ais'),1);P(whoosh(.4,300,8000,.9),E0('ais')-.38,.55)
# 13 upgrade
r0=S0('upgrade');w=r0+.55;n=q('upgrade','Nothing');ok=q('upgrade','okay')+.05
K(r0);M(stab([m+12 for m in CH[bar(r0)]],2.2,1300,.03),r0,.45,send=.7);M(stab(CH[1],max(1,ok-r0-2),700,.3),r0+2,.45,send=.7);P(pop(65),w-.1,.6,0,.4);P(clunk(48),w,.4,0,.3)
t=bt(n)
while t<ok-.3:M(flt(kick(),180,'low'),t,.6);t+=.5
P(pinch(),ok-.03,1.1,.2,.3);P(boom(1.2,42),ok,.8,0,.3);[P(tick((72,77,80,84)[i]),ok+.05+i*.07,.4,-.3+i*.2,.8) for i in range(4)];M(riser(max(.6,E0('upgrade')-ok)),ok,.55)
# 14 close
r0=S0('close');g=q('close','Get it');a=q('close','Sam')-.1;hit(r0,.9);P(shatter()[::-1],a+.1-1.6,.45,0,.4);P(clunk(53),a+.1,1,0,.5);P(boom(1.8,37),a+.12,.7,0,.3);P(boom(1.8,37),g,.9,0,.4);P(crash(2.6),g,.45,0,.5);P(pinch(),g+1.3,.7,.3,.5);P(tick(89),g+1.35,.45,.2,1);P(tick(84),g+1.35,.35,.2,1)
e=E0('close')-2;groove(r0,e,2);M(stab([m+12 for m in CH[0]]+[41,29],1.95,2600),e,.75,send=1);K(e);P(boom(1.6,40),e,.5,0,.4)
# ---- voice
for i,s in enumerate(TL['scenes']):
    x,sr=sf.read(f'vo/{i:02d}.wav');x=x if x.ndim==1 else x.mean(1);gg=np.gcd(SR,sr);x=resample_poly(x,SR//gg,sr//gg);x=x/np.sqrt(np.mean(x[abs(x)>.02]**2))*.16;j=int((s['start']+s['vo'])*SR);vo[j:j+len(x)]+=x[:N-j]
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
duck=(1-.6*ve)[:,None]
out=(mus*sc[:,None]*.5+kd)*duck+fx*.62*(1-.62*ve)[:,None]+wet*.42*duck+(vo*1.45+vw*.10)[:,None]
out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
out=np.tanh(out/np.abs(out).max()*1.9)*.8
sf.write('mix.wav',out,SR);print('voice/music rms',np.sqrt((vo**2).mean()),np.sqrt((mus**2).mean()),np.sqrt((fx**2).mean()))
for a in range(0,int(D)-3,6):print(a,round(20*np.log10(np.sqrt((out[a*SR:(a+6)*SR]**2).mean())+1e-9),1),end=' | ')
