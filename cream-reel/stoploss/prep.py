import json
W=json.load(open('words.json'))['words'];W=[w for w in W if w['type']=='word']
# holds in voice time: thumb .7 at 0, stamp .3 after word68 (गलत!), formula .8 after word99, IQ 3.0 after word134
H=[(0,.7),(W[68]['end']+.01,.3),(W[99]['end']+.01,.8),(W[134]['end']+.01,3.0)]
vt=lambda v:v+sum(d for a,d in H if v>=a-1e-6)
K=[round(vt(w['start']),3) for w in W];E=[round(vt(w['end']),3) for w in W]
D="""Share खरीदा…|और वो गिरने लगा।|अब क्या करोगे?|सिंपल है। Stop Loss।|गाड़ी का ब्रेक सोचो।|ब्रेक रुकने के लिए नहीं…|आपको बचाने के लिए है।|अब देखो।|₹100 _ के 20 Share।|Stop Loss ₹95 पर।|गिरा, तो Loss सिर्फ़ ₹100। _|बिना Stop Loss?|Share ₹58 पर आया…|तो Loss ₹840। _ _|सबसे बड़ी गलतफ़हमी…|रुक जाओ, वापस आएगा।|गलत!|कई बार नहीं आता।|24 Dec की खबर।|आजतक के मुताबिक,|3 Share सिर्फ़ 3 दिन में,|42% _ गिरे।|याद रखो।|Loss =|(खरीद − Stop)|× Share|अब दिमाग़ी सवाल।|₹200 _ पर 10 Share लिए।|Stop Loss ₹190। _ _|Stop लगा, तो Loss कितना?|A) ₹10 _|B) ₹100 _|C) ₹190 _ _ _|जवाब Comment में लिखो।|रोज़ की Daily News के लिए,|Follow करो और Story देखो।"""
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
open('common.py','w').write('CAP='+json.dumps(CAP,ensure_ascii=False)+'\nK='+json.dumps(K)+'\nE='+json.dumps(E)+'\nH='+json.dumps(H)+'\n')
for i in [1,3,7,13,16,20,25,31,33,38,42,48,52,57,60,64,68,69,73,81,87,90,93,95,98,99,100,104,110,115,120,123,126,131,134,135,142,144,146]:print(i,W[i]['text'],K[i])
print('end',E[146],H)
