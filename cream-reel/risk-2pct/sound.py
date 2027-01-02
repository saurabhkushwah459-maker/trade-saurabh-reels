import numpy as np,subprocess
from scipy.signal import butter,sosfilt
SR=44100;from common import TE as T;N=int(SR*T);rng=np.random.default_rng(3)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
from common import H,K,E
voice=np.zeros(N);pos=0;src=0
for a,d in H:
    i=int(a*SR);seg=raw[src:i];voice[pos:pos+len(seg)]=seg;pos+=len(seg)+int(d*SR);src=i
seg=raw[src:][:N-pos];voice[pos:pos+len(seg)]=seg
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
from common import OS,ZS
logo(0.0);put(whoosh(.6),.7)
put(whoosh(.5),K[1],.7);put(whoosh(.5),K[4],.7);put(pop(1.1),K[7]);put(scr(.22),K[10],.9);put(scr(.22),K[10]+.18,.9);put(thud(),K[10],1.5)
put(whoosh(.6),K[11]-.05,.8);put(whoosh(.45),K[15],.5);put(thud(),K[18],.9);put(pop(1.3),K[18]);put(ding(1568),K[19]+.1,.8)
put(whoosh(.6),K[21]-.05,.8);put(pop(1.1),K[27])
for i in range(12):put(tick(1+.02*i),K[28]+i*.1,.5)
put(low(),K[34],.8);put(pop(1.2),K[34]+.15);put(pop(1.2),K[38])
put(whoosh(.6),K[40]-.05,.8);put(whoosh(.35),K[43],.5);put(whoosh(.35),K[46]+.1,.5);put(pop(1.2),K[51]+.3);put(pop(1.3),K[55])
for i in range(6):put(tick(1+.05*i),K[55]+i*.1,.7)
put(low(),K[57],.8);put(pop(1.1),K[59]);put(pop(1.2),K[60]+.1)
put(whoosh(.6),K[64]-.05,.8)
for i in range(5):put(pop(1+.08*i),K[64]+.1+i*.16,.8)
for i in range(10):put(tick(1-.03*i),K[68]+i*.1,.8)
put(thud(),K[71]+.05,1.1);put(ding(1568),K[71]+.15,.8)
put(whoosh(.6),K[72]-.05,.8);put(pop(1),K[74]-.1);put(scr(.22),K[80],.9);put(scr(.22),K[80]+.18,.9);put(thud(),K[80],1.5);put(whoosh(.4),K[81],.6);put(whoosh(.4),K[83],.6);put(scr(.4),K[84]+.1,.5)
put(whoosh(.6),K[86]-.05,.8);put(thud(),K[86]+.05,.9);put(pop(1.1),K[91]);put(pop(1),K[94])
for i in range(9):put(tick(1-.03*i),K[98]+i*.1,.8)
put(low(),K[98]+.1,.8);put(pop(1.2),K[100]+.25)
put(whoosh(.6),K[101]-.05,.8);put(pop(1),K[102]+.3);put(whoosh(.5),K[104],.7);put(pop(1.2),K[106]);put(pop(1.3),K[108]);put(pop(1.4),K[109]);put(ding(1568),K[111]+.4,.9)
put(whoosh(.6),K[112]-.05,.8);put(thud(),K[113],1.1)
for i in (128,131,134):put(whoosh(.45),K[i],.6)
for i in range(6):put(tick(1 if i%2 else .8),E[136]+.05+i*.5,1)
put(whoosh(.4),OS,.6);put(pop(1),OS+.1);put(pop(1.2),K[148]);put(tick(.6),K[148]+.55,1.4);put(pop(1.4),K[151]);put(whoosh(.6),ZS,.8)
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
