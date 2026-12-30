import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt
J=json.load(open('k.json'));K=J['K'];T=J['TEND'];H=json.load(open('cues.json'))['H']
SR=44100;N=int(SR*T);rng=np.random.default_rng(3)
v=np.fromfile('v_fast.f32',np.float32).astype(np.float64)
voice=np.zeros(N);off=0;cuts=[a for a,d in H]+[1e9]
for j,(a,d) in enumerate(H):
    off+=d;s,e=a,cuts[j+1];x=v[int(s*SR):int(min(e,len(v)/SR)*SR)].copy();k=int(.008*SR)
    if len(x)<2*k:continue
    x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);i=int((s+off)*SR);x=x[:max(0,N-i)];voice[i:i+len(x)]+=x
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
put(pop(.8),K[1]);put(thud(),K[2],1.2);put(low(),K[2]+.05,1);put(whoosh(.35),K[6],.7);put(pop(1.1),K[10]);put(pop(.9),K[13])
put(scr(.22),K[16],.9);put(scr(.22),K[16]+.18,.9);put(thud(),K[18],1.4)
put(whoosh(.5),K[21]-.1,.7);put(pop(.9),K[21])
for i in range(12):put(tick(1+.03*i),K[23]+i*.09,.8)
put(pop(.8),K[28]);put(low(),K[30],1)
for i in range(8):put(tick(1.2-.04*i),K[30]+i*.1,.8)
put(pop(1.3),K[38])
for i in range(10):put(tick(1+.03*i),K[40]+i*.1,.8)
put(scr(.4),K[46],.7);put(pop(1.2),K[46]+.25)
put(whoosh(.5),K[48]-.1,.7);put(pop(1),K[49]+.3);put(pop(1.2),K[52]+.1);put(whoosh(.4),K[56],.7);put(thud(),K[61]+.3,.9)
for i in range(10):put(tick(1+.04*i),K[62]+i*.08,.8)
put(ding(1318),K[62]+.85,.7)
put(whoosh(.5),K[68],.7);put(pop(1),K[70]);put(whoosh(.4),K[71]-.1,.7);put(pop(1.2),K[73])
put(scr(.22),K[74],.9);put(scr(.22),K[74]+.18,.9);put(thud(),K[74]+.27,1.5)
put(whoosh(.6),K[76]-.04,.8);put(thud(),K[76],.9);put(pop(1),K[83]);put(scr(1.4),K[86],.35)
for i in range(10):put(tick(1.2-.04*i),K[88]+i*.09,.8)
put(whoosh(.8),K[91],.8)
for i in range(10):put(tick(1+.04*i),K[96]+i*.09,.8)
put(ding(1568),K[96]+.95,.7)
put(whoosh(.5),K[102]-.06,.7);put(pop(1),K[104]);put(whoosh(.4),K[106]-.15,.6);put(scr(.35),K[107],.7);put(whoosh(.4),K[108],.6);put(pop(1.3),K[111]);put(ding(1318),K[113],.8)
put(whoosh(.6),K[116]-.1,.8);put(thud(),K[117],1.1);put(whoosh(.3),K[119],.4);put(whoosh(.3),K[128],.4)
for i,t in enumerate([K[135],K[138],K[143]]):put(whoosh(.3),t-.1,.4);put(pop(.9+.15*i),t+.2)
QE=K[150]+.45
for i in range(6):put(tick(1 if i%2 else .8),QE+i*.5,1)
put(whoosh(.4),K[153]-.1,.6);put(pop(1),K[153]);put(pop(1.2),K[159]);put(tick(.6),K[159]+.7,1.4);put(pop(1.4),K[161]);put(whoosh(.6),T-.85,.8)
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
