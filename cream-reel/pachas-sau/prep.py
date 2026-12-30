import json,subprocess,numpy as np
SR=44100;R=1.06
W=json.load(open('wfull.json'))['words'];W=[w for w in W if w['type']=='word']
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
CUT=[(1.70,2.06),(4.66,4.78),(6.41,6.64),(8.80,8.97)]   # silence trimmed (keep .1 each side)
def c(v): # original voice time -> trimmed time
    s=0
    for a,b in CUT:
        if v>=b:s+=b-a
        elif v>a:s+=v-a
    return v-s
keep=[];p=0
for a,b in CUT:keep.append(raw[int(p*SR):int(a*SR)]);p=b
keep.append(raw[int(p*SR):])
y=np.concatenate(keep).astype(np.float32);y.tofile('v_trim.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','v_trim.f32','-af',f'atempo={R}','-f','f32le','v_fast.f32'],check=True)
# holds, in fast-voice time: thumb .7 at 0, stamp .3 after word74, formula .8 after word114, IQ 3.0 after word150
f=lambda v:c(v)/R
H=[(0,.7),(f(W[75]['start']),.3),(f(W[115]['start']),.8),(f(W[151]['start'])-.02,3.0)]
def vt(v):
    x=f(v);return x+sum(d for a,d in H if x>=a-1e-6)
cues={i:round(vt(w['start']),3) for i,w in enumerate(W)}
ends={i:round(vt(w['end']),3) for i,w in enumerate(W)}
json.dump({'cues':cues,'ends':ends,'H':H,'vend':len(np.fromfile('v_fast.f32',np.float32))/SR},open('cues.json','w'))
print('voice fast len',len(np.fromfile('v_fast.f32',np.float32))/SR,'last word end video',ends[163],'H',H)
D="""पैसा 50% _ गिरा…|तो वापस आने के लिए,|कितना चढ़ना पड़ेगा?|50%? _|नहीं!|पूरा 100%! _|अब देखो।|आपने ₹1,000 _ _ लगाए।|50% _ गिरा,|बचे ₹500। _|अब ₹500 _ पर 50% _ बढ़ा…|तो बने सिर्फ़ ₹750! _ _|क्योंकि ₹500 _ को, ₹1,000 बनाना है।|मतलब ₹500 _ और चाहिए।|यानी Double… 100%। _|लोग सोचते हैं,|जितना गिरा, उतना चढ़ा,|तो बराबर।|गलत!|Trendlyne की खबर।|2026 _ _ में,|Inox Wind का Share,|करीब 62% _ गिरा।|वापसी के लिए,|करीब 163% _ _ _|चढ़ना पड़ेगा।|याद रखो।|वापसी = गिरावट,|÷ बचा पैसा।|इसलिए Stop Loss ज़रूरी है।|अब दिमाग़ी सवाल।|₹100 _ का Share,|₹25 _ पर आ गया।|वापस ₹100 के लिए,|कितना चढ़ना होगा?|A) 75% _|B) 150% _ _ _|C) 300% _ _|जवाब Comment में लिखो।|रोज़ की Daily News के लिए,|Follow करो और Story देखो।"""
sp=[(i,w) for i,w in enumerate(W) if not (w['text'].startswith('[') or w['text'].endswith(']'))]
L=[l.split(' ') for l in D.split('|')];n=sum(len(l) for l in L);assert n==len(sp),(n,len(sp))
k=0;CAP=[]
for l in L:
    seg=[]
    for d in l:
        i,w=sp[k];k+=1
        if d!='_':seg.append([cues[i],ends[i],d])
    CAP.append(seg)
for s in CAP:
    for j in range(len(s)-1):s[j][1]=s[j+1][0]
json.dump(CAP,open('cap.json','w'),ensure_ascii=False)
