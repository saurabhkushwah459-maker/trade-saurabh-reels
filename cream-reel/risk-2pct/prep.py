import json
W=json.load(open('words.json'))['words'];W=[w for w in W if w['type']=='word']
# holds in voice time: thumb .7 at 0, stamp .3 after word80 (गलत!), formula .8 after word111, IQ 3.0 after word136
H=[(0,.7),(W[80]['end']+.01,.3),(W[111]['end']+.01,.8),(W[136]['end']+.01,3.0)]
vt=lambda v:v+sum(d for a,d in H if v>=a-1e-6)
K=[round(vt(w['start']),3) for w in W];E=[round(vt(w['end']),3) for w in W]
D="""एक Trade में|कितना Risk लोगे?|पूरा पैसा? रुको!|Cricket सोचो।|Batsman एक Ball पर|Wicket नहीं फेंकता।|सिंपल है। 2% _ Rule।|₹10,000 _ हैं…|तो एक Trade में Loss,|ज़्यादा से ज़्यादा ₹200। _|अब देखो।|₹100 का Share,|Stop ₹95।|एक Share पर ₹5 का Risk।|तो 40 Share।|Stop लगा,|तो Loss सिर्फ़ ₹200। _|5 Trade गलत?|फिर भी ₹9,000 _ बचे।|गलतफ़हमी…|₹200 _ का ही Share खरीदो?|गलत!|₹200 _ आपका Loss है।|30 Dec की खबर।|Patanjali Foods का Share,|एक दिन में 23% _ गिरा।|याद रखो।|Share =|₹200 _ ÷|(खरीद − Stop)|अब दिमाग़ी सवाल।|₹20,000 _ 2% _ Rule।|एक Trade में|ज़्यादा से ज़्यादा Loss?|A) ₹200 _|B) ₹400 _|C) ₹2,000 _|जवाब Comment में लिखो।|रोज़ की Daily News के लिए,|Follow करो और Story देखो।"""
sp=[i for i,w in enumerate(W) if not w['text'].startswith('[')]
L=[l.split(' ') for l in D.split('|')];n=sum(len(l) for l in L);assert n==len(sp),(n,len(sp))
k=0;CAP=[]
for l in L:
    seg=[]
    for d in l:
        i=sp[k];k+=1
        if d!='_':seg.append([K[i],E[i],d])
    CAP.append(seg)
for s in CAP:
    for j in range(len(s)-1):s[j][1]=s[j+1][0]
OS=round(K[141],3);ZS=round(E[152]+.25,3);TE=round(ZS+.7,3)
open('common.py','w').write('CAP='+json.dumps(CAP,ensure_ascii=False)+'\nK='+json.dumps(K)+'\nE='+json.dumps(E)+'\nH='+json.dumps(H)+f'\nOS={OS}\nZS={ZS}\nTE={TE}\n')
print('OS',OS,'ZS',ZS,'TE',TE,H)
