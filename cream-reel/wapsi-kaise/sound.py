import numpy as np,subprocess
from scipy.signal import butter,sosfilt
SR=44100;T=57.0;N=int(SR*T);rng=np.random.default_rng(3)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
voice=np.zeros(N)
for a,b,o in [(0,25.52,.7),(25.52,36.68,1.1),(36.68,47.76,2.1),(47.76,51.33,5.1)]:
    x=raw[int(a*SR):int(b*SR)].copy();k=int(.008*SR);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k)
    i=int((a+o)*SR);x=x[:N-i];voice[i:i+len(x)]+=x
def tt(d):return np.arange(int(SR*d))/SR
def bp(x,l,h):return sosfilt(butter(2,[l,h],'band',fs=SR,output='sos'),x)
def pop(p=1):t=tt(.12);return np.sin(2*np.pi*(420*p*t+900*p*t*t))*np.exp(-t*38)
def tick(p=1):t=tt(.03);return np.sin(2*np.pi*2100*p*t)*np.exp(-t*190)*.7
def whoosh(d=.55):t=tt(d);n=rng.standard_normal(len(t));return bp(n,500,3500)*np.sin(np.pi*t/d)**2*.9
def thud():t=tt(.45);return np.sin(2*np.pi*(55*t+22*(1-np.exp(-t*30))/3))*np.exp(-t*11)*1.5+bp(rng.standard_normal(len(t)),200,1800)*np.exp(-t*60)
def ding(f=1318):t=tt(1.1);return sum(np.sin(2*np.pi*f*m*t)*a for m,a in[(1,.6),(2.01,.25),(3.02,.1)])*np.exp(-t*4.5)
def scr(d=.45):t=tt(d);return bp(rng.standard_normal(len(t)),1800,6000)*(.5+.5*np.sin(2*np.pi*13*t))*np.sin(np.pi*t/d)*.6
def low():t=tt(.25);return np.sin(2*np.pi*(260*t-280*t*t))*np.exp(-t*12)
fx=np.zeros(N)
def put(x,t,g=1):
    i=int(t*SR);x=x[:max(0,N-i)];fx[i:i+len(x)]+=x*g
def logo(t,g=1):   # fixed channel sound logo: stamp thud + 3 notes
    put(thud(),t,1.1*g)
    for i,f in enumerate([784,988,1318]):put(ding(f)[:int(.7*SR)]*np.linspace(1,0,int(.7*SR)),t+.1+i*.13,.6*g)
logo(0.0);put(whoosh(.6),.7)
put(pop(.8),.95);put(pop(1),1.35);put(thud(),2.4,1.2);put(low(),2.45,1);put(whoosh(.35),3.4,.7);put(pop(1.2),4.6);put(thud(),6.1,1.4)
put(whoosh(.5),6.6,.7);put(pop(.9),6.75);put(pop(1),7.0);put(pop(1.2),7.5)
put(pop(.8),8.75);put(low(),8.9,1)
for i in range(10):put(tick(1.2-.04*i),9.4+i*.06,.8)
put(pop(1.3),11.8)
for i in range(14):put(tick(1+.03*i),12.3+1.0*(i/14)**1.6,.8)
put(scr(.45),13.5,.7);put(low(),13.6,.8)
put(whoosh(.5),14.35,.7);put(pop(1),14.75);put(pop(1.2),16.4);put(pop(1),17.2);put(pop(1.3),18.2);put(whoosh(.4),18.9,.7)
for i in range(14):put(tick(1+.03*i),20.4+1.0*(i/14)**1.8,.8)
put(ding(1318),21.45,.7)
put(whoosh(.5),22.2,.7);put(whoosh(.4),23.35,.7);put(pop(.9),24.1);put(pop(1.1),24.35);put(pop(1.2),24.9)
put(scr(.22),25.5,.9);put(scr(.22),25.68,.9);put(thud(),25.72,1.5)
put(whoosh(.6),26.6,.8);put(thud(),26.7,.9);put(pop(1),27.75);put(scr(2.2),28.0,.35)
for i in range(10):put(tick(1.2-.04*i),29.5+i*.09,.8)
put(low(),30.3,1.1);put(whoosh(.8),31.0,.8)
for i in range(12):put(tick(1+.04*i),32.1+i*.075,.8)
put(ding(1568),33.0,.7)
put(whoosh(.5),33.85,.7);put(pop(1),33.9);put(pop(1.1),34.65);put(whoosh(.4),35.35,.6);put(scr(.35),36.3,.7);put(whoosh(.4),36.95,.6);put(ding(1318),37.6,.8)
put(whoosh(.6),38.8,.8);put(thud(),39.05,1.1);put(whoosh(.3),40.1,.4);put(whoosh(.3),42.1,.4)
for i,t in enumerate([44.42,45.78,47.22]):put(whoosh(.3),t,.4);put(pop(.9+.15*i),t+.3)
for i in range(6):put(tick(1 if i%2 else .8),49.95+i*.5,1)
put(whoosh(.4),52.85,.6);put(pop(1),53.0);put(pop(1.2),54.55);put(tick(.6),55.25,1.4);put(pop(1.4),55.45);put(whoosh(.6),56.35,.8)
# BGM: soft kalimba-like pluck, own chords
bg=np.zeros(N+SR*3);bpm=100;be=60/bpm;ch=[[50,57,62,66,69],[47,54,59,62,66],[43,55,59,62,67],[45,52,57,61,64]]
f=lambda m:440*2**((m-69)/12);n=0
while n*be<T:
    c=ch[(n//4)%4];i0=int(n*be*SR)
    if n%4==0:
        t=tt(4*be);e=np.minimum(1,t/.4)*np.minimum(1,(4*be-t)/.4)
        for m in c[1:4]:bg[i0:i0+len(t)]+=np.sin(2*np.pi*f(m)*t)*e*.07
    if n%2==0:
        t=tt(.8);bg[i0:i0+len(t)]+=np.sin(2*np.pi*f(c[0]-12+12*(c[0]<43))*t)*np.exp(-t*4)*.28
    for h in (0,1):
        t=tt(.6);i=i0+int(h*be/2*SR);m=c[1+(n*2+h)*3%4]+12;bg[i:i+len(t)]+=(np.sin(2*np.pi*f(m)*t)+.3*np.sin(4*np.pi*f(m)*t))*np.exp(-t*7)*.13
    t=tt(.04);i=i0+int(be/2*SR);bg[i:i+len(t)]+=bp(rng.standard_normal(len(t)),6000,12000)*np.exp(-t*90)*.12
    n+=1
bg=bg[:N];bg[:SR//2]*=np.linspace(0,1,SR//2);bg[-SR//2:]*=np.linspace(1,0,SR//2)
env=np.sqrt(np.convolve(voice**2,np.ones(4410)/4410,'same'));duck=1-.55*np.clip(env/.05,0,1)
voice/=np.abs(voice).max()/.85
mix=voice+fx*.24*(.65+.35*duck)+bg*.16*duck*2
np.clip(mix/max(1,np.abs(mix).max()),-1,1).astype(np.float32).tofile('mix.f32')
