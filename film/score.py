# soundtrack made from scratch: clock, soft plucks, pads and small object sounds, placed on the film's beats
import numpy as np,json,wave,sys
def fftconvolve(a,b):
    n=1<<int(np.ceil(np.log2(len(a)+len(b))));return np.fft.irfft(np.fft.rfft(a,n)*np.fft.rfft(b,n),n)[:len(a)+len(b)-1]
SR=48000;D=31;N=int((D+3)*SR);ev={e['name']:e['t'] for e in json.load(open('events.json'))};rg=np.random.default_rng(4)
dry=np.zeros((N,2));wet=np.zeros((N,2))
def filt(x,lo=None,hi=None):
    n=len(x)*2;f=np.fft.rfftfreq(n,1/SR);g=np.ones(len(f))
    if lo:g*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**4)
    if hi:g*=1/np.sqrt(1+(f/hi)**4)
    return np.fft.irfft(np.fft.rfft(x,n)*g,n)[:len(x)]
def put(x,t,db,pan=0,send=.25):
    i=int(max(t,0)*SR);x=x[:N-i]*10**(db/20);l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);y=np.stack([x*l,x*r],1)*1.3;dry[i:i+len(x)]+=y;wet[i:i+len(x)]+=y*send
tt=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.1):t=tt(d);f=hz(m);return(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*22)+.18*np.sin(2*np.pi*2*f*t)*np.exp(-t*7))*np.exp(-t*4.2)*np.minimum(t/.003,1)
def pad(ms,d,a=1,r=1.2):
    t=tt(d);x=sum(np.sin(2*np.pi*hz(m)*(1+c)*t+rg.random()*6)*(.6 if k%2 else 1)for k,m in enumerate(ms)for c in(-.0016,.0011))+.25*sum(np.sin(2*np.pi*hz(m+12)*t)for m in ms);return x/len(ms)/2*np.minimum(t/a,1)*np.clip((d-t)/r,0,1)
def whoosh(d,lo,hi,k=2):
    t=tt(d);x=rg.standard_normal(len(t));u=t/d;e=np.sin(np.pi*u**.8)**k;a=filt(x,lo,hi*.45);b=filt(x,lo*2,hi);return(a*(1-e)+b*e)*e*.5
def thud(f=70,d=.5):t=tt(d);return np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t*30))*1.2))*np.exp(-t*11)+filt(rg.standard_normal(len(t)),200,1800)*np.exp(-t*60)*.4
def click(lo=1800,hi=8000,k=260):t=tt(.06);return filt(rg.standard_normal(len(t)),lo,hi)*np.exp(-t*k)
def tick(f=2100):t=tt(.06);return np.sin(2*np.pi*f*t)*np.exp(-t*120)*.7+click()*.5
def ting(f,d=.7):t=tt(d);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q)for a,r,q in((1,1,8),(.6,2.76,12),(.35,5.4,20)))
def paper(d):t=tt(d);x=filt(rg.standard_normal(len(t)),1600,9000);m=np.interp(t,np.arange(0,d+.02,.018),rg.random(len(np.arange(0,d+.02,.018)))**2);return x*m*np.sin(np.pi*t/d)**.5
# music. Am colour in the dark, C in the light, 104 bpm
B=60/104
put(pad([33,45,52],7.2,1.5,1.2),0,-15,0,.4);put(pad([57,60,64],6.6,2.5,1),.4,-25,0,.6)
ch=[[48,55,60,64,67],[45,52,57,60,64],[41,53,57,60,65],[43,50,55,59,62]]
t0=ev['spin']+.45;bar=0;t=t0
while t<ev['dark']-.2:
    c=ch[bar%4];L=min(4*B,ev['dark']+.3-t);put(pad([c[0]+12]+c[2:],L+.9,.25,.8),t,-20,0,.45);put(pad([c[0]],L+.3,.05,.4),t,-17,0,.05)
    for i,(n,g)in enumerate(zip([2,4,3,4,2,3,4,3],[0,-5,-3,-6,-1,-5,-3,-6])):
        q=t+i*B/2
        if q<ev['dark']-.1:put(pluck(c[n]+12),q,-15+g,.35*(-1)**i,.4)
    if bar>0:
        for i in range(4):
            if t+i*B<ev['dark']-.1:put(thud(52,.3),t+i*B,-17,0,.02);put(click(5000,14000,120),t+(i+.5)*B,-32,.2,.1)
    t+=4*B;bar+=1
put(pad([45,52,57,64],4.2,.8,2),ev['dark'],-17,0,.5);put(pad([48,55,60,64,67,72],5.4,.05,3),ev['end']-.55,-14,0,.6)
for i,n in enumerate([60,64,67,72,79]):put(pluck(n+12,1.8),ev['end']-.55+i*.07,-15,(i-2)*.2,.6)
put(thud(44,1.2),ev['end']-.55,-9,0,.2)
# clock and scan
for i in range(12):
    q=.3+i*.5
    if q<ev['spin']-.1:put(tick(2300 if i%2 else 1750),q,-19+i*.35,-.15 if i%2 else .15,.35)
put(whoosh(3,150,1500),.2,-23);put(whoosh(1.4,250,3500),ev['lift']-.1,-19)
t=tt(.75);put(np.sin(2*np.pi*(700*t+500*t*t))*np.sin(np.pi*t/.75)*.4,4.15,-27,0,.4)
for q in(ev['lock'],ev['lock']+.09):put(tick(3000),q,-17,0,.3)
put(thud(50,.8),ev['red'],-11,0,.2)
for i in range(18):put(click(3000,9000),ev['red']+.05+i*.045,-31,.4,.1)
put(whoosh(1.1,200,5000),ev['spin']-.15,-13,0,.3);put(thud(60),ev['spin']+.8,-15)
for i in range(16):put(tick(1500+i*50),ev['count']+(i/16)**1.7*1.05,-30,0,.2)
for i in range(4):put(pluck(84+[0,3,7,10][i],.3),7.7+i*.09,-23,(i-1.5)*.3,.3)
put(click(400,3000,90),ev['press'],-11);put(thud(110,.2),ev['press'],-17)
put(whoosh(1.3,300,6000),ev['burst']-.1,-15,0,.3)
for i in range(24):put(click(1500,6500,130),ev['burst']+.45+i*.024,-27,(i%8-3.5)/5,.2)
for i in range(10):put(pluck(72+[0,2,4,7,9,12,14,16,19,21][i],.5),ev['sell']+.3+i*.16,-19,.2+i*.05,.3)
put(whoosh(1.1,250,3500),ev['regroup'],-20,-.3);put(thud(75),ev['drop']-.02,-15)
for i in range(14):put(click(700,4200,70)+0,ev['drop']+.55+i*.07,-19,-.1+.2*(i%2),.1)
for i in range(6):put(ting(1900+i*70,.25),ev['drop']+1.25+i*.09,-28,.25,.15);put(thud(130,.15),ev['drop']+1.25+i*.09,-23)
for q in(0,.27):put(thud(95,.25),ev['close']+q,-14);put(paper(.2),ev['close']-.12+q,-25)
put(paper(.5),ev['close']+.38,-19,0,.1);put(paper(1),ev['paper']-.2,-20,.4,.2)
put(thud(85,.35),ev['slap'],-10);put(click(600,5000,60),ev['slap'],-15)
put(whoosh(1.7,120,1500),ev['go']-.1,-17,.1);put(thud(48,.6),ev['portal']+.05,-13,.4,.3)
for i in range(11):put(ting(2300+rg.random()*900),ev['coins']+.85+i*.085,-22,.3-i*.07,.35)
put(ting(1568,1.6),ev['coins']+1.05,-20,0,.5);put(ting(2093,1.6),ev['coins']+1.15,-21,0,.5)
put(whoosh(1.2,300,4000),ev['roll'],-17,.3)
for i in range(5):put(click(800,4000,90)+0,ev['fill']+.12+i*.125,-20,0,.15);put(ting(1200+i*90,.2),ev['fill']+.12+i*.125,-30)
put(thud(70),ev['fill']-.08,-13);put(whoosh(.9,250,3500),ev['phone']-.05,-17)
for i in range(9):put(click(900,5200,80),ev['flip']+.32+i*.075,-15,(i-4)*.08,.15);put(thud(150,.12),ev['flip']+.32+i*.075,-22)
put(whoosh(1.5,100,3500),ev['dark']-.25,-13,0,.4)
for i in range(46):put(click(1500,7000,170),ev['draw']-.05+.75*.6+i*.018,-28,rg.random()*1.4-.7,.3)
# room
n=int(2.2*SR);ir=np.stack([filt(rg.standard_normal(n)*np.exp(-np.arange(n)/SR*3.1),180,6500)for _ in range(2)],1);ir/=np.sqrt((ir**2).sum(0));rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N]for c in range(2)],1)
x=(dry+rv*.75)[:int(D*SR)];f=int(1.1*SR);x[-f:]*=np.linspace(1,0,f)[:,None]**1.5
x=np.tanh(x/np.percentile(np.abs(x),99.9)*.8);x/=np.abs(x).max()/.84
sil=x.copy();n=len(x);vo=np.zeros(n);talk=np.zeros(n)
for i,l in enumerate(json.load(open('vo/lines.json'))):
    f=wave.open(f'vo/{i}.wav');v=np.frombuffer(f.readframes(f.getnframes()),np.int16)/32768;v=filt(v,75);v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.14;v=np.tanh(v*1.15)/1.15
    a=int(l['t']*SR);b=min(n,a+len(v));vo[a:b]+=v[:b-a];talk[max(0,a-int(.12*SR)):min(n,b+int(.12*SR))]=1
k=int(.22*SR);sm=np.convolve(np.pad(talk,k,'edge'),np.hanning(k)/np.hanning(k).sum(),'same')[k:-k]
# the bed steps back under the voice, most in the range where words live
mid=np.stack([filt(filt(x[:,c],350),None,4200)for c in(0,1)],1);bed=(x-mid*.45*sm[:,None])*(.56*(1-.62*sm))[:,None]
room=fftconvolve(vo,ir[:,0])[:n]*.035;x=bed+(vo+room)[:,None]
on=talk>0;print('voice over music %.1f dB'%(20*np.log10(vo[on].std()/bed[on].std())))
x=np.tanh(x*1.55)/1.1;x*=.84/np.abs(x).max()
w=wave.open('sound.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());print('sound',x.shape,20*np.log10(np.sqrt((x**2).mean())))
