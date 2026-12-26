import numpy as np,subprocess
from scipy.signal import butter,sosfilt
SR=44100;T=54.9;N=int(SR*T);rng=np.random.default_rng(3)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
voice=np.zeros(N)
for a,b,o in [(0,27.9,.7),(27.9,36.41,1.2),(36.41,45.205,2.7),(45.205,48.85,5.2)]:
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
logo(0.0);put(whoosh(.6),.7);put(pop(.9),2.0);put(scr(.4),2.4);put(thud(),3.1);put(pop(1.3),4.3)
put(whoosh(.4),5.0,.6);put(pop(.8),5.9);put(pop(1),6.9)
for i in range(3):put(pop(1+.15*i),7.6+i*.3,.6);put(tick(.7+.1*i),11.1+i*.25)
put(pop(.85),9.75);put(scr(),11.8);put(ding(1046),12.6,.7);put(scr(),15.1);put(ding(1174),15.98,.7)
for i in range(6):put(pop(1+.09*i),16.6+i*.16,.5)
put(whoosh(.4),18.3,.6)
for i in range(14):put(tick(1+.02*i),19.2+1.4*(i/14)**1.7,.7)
for i,t in enumerate([19.0,20.0,22.2]):put(pop(.8+.2*i),t,.7)
for i in range(4):put(ding(1760+90*i)[:int(.25*SR)],21.3+i*.14,.4)
for i in range(8):put(tick(1.2),23.4+i*.12,.6)
put(low(),25.9);put(low(),28.05,1.2);put(low(),28.2,1.2);put(thud(),28.55,1.5)
put(whoosh(.5),29.3);put(scr(.5),31.4);put(ding(1318),31.9,.6)
put(pop(.9),34.65);put(pop(1.1),35.0);put(pop(1.3),36.0);put(ding(1568),36.4,.9)
put(thud(),39.7,1.1);put(pop(1),42.15)
for i,t in enumerate([43.25,44.3,45.45]):put(whoosh(.3),t,.4);put(pop(.9+.15*i),t+.3)
for i in range(6):put(tick(1 if i%2 else .8),47.4+i*.5,1)
put(whoosh(.4),50.3,.6);put(pop(1),50.5);put(pop(1.2),52.1);put(tick(.6),52.9,1.4);put(pop(1.4),53.0)
put(whoosh(.6),54.1,.8)
# BGM: soft kalimba-like pluck, own chords
bg=np.zeros(N+SR*3);bpm=94;be=60/bpm;ch=[[48,55,60,64,67],[45,52,57,60,64],[41,53,57,60,65],[43,50,55,59,62]]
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
