import json
W=json.load(open('words.json'))['words'];W=[w for w in W if w['type']=='word']
# holds in voice time: thumb .7 at 0, stamp .3 after word63 (गलत!), formula .8 after word103, IQ 3.0 after word133
H=[(0,.7),(W[63]['end']+.01,.3),(W[103]['end']+.01,.8),(W[133]['end']+.01,3.0)]
vt=lambda v:v+sum(d for a,d in H if v>=a-1e-6)
K=[round(vt(w['start']),3) for w in W];E=[round(vt(w['end']),3) for w in W]
D="""Resistance टूटा…|तो खरीद लो?|रुको!|Breakout, कुकर से समझो।|भाप अंदर दबती है…|फिर सीटी बजती है।|यही Breakout है।|एक Share तीन बार,|₹100 पर रुका।|फिर ₹104 _ _ पर बंद हुआ…|Volume दोगुना।|Entry ₹104, _ _|Stop Loss ₹98।|Risk ₹6, _|Target ₹116। _ _|लोग सोचते हैं,|₹100 छुआ,|तो Breakout।|गलत!|Close ऊपर हो…|और Volume ज़्यादा।|31 Dec को Polycab,|खबर पर 7% _ उछला।|फिर भी 52 हफ़्ते के High से,|करीब 28% _ नीचे।|हर उछाल, Breakout नहीं।|याद रखो।|Breakout, मतलब|Close ऊपर, + Volume।|अब दिमाग़ी सवाल।|Resistance ₹200। _|Share ₹203 _ _ पर बंद,|पर Volume आधा।|A) पक्का Breakout।|B) Fake हो सकता है।|C) Support।|जवाब Comment में लिखो।|रोज़ की Daily News के लिए,|Follow करो और Story देखो।"""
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
open('common.py','w').write('CAP='+json.dumps(CAP,ensure_ascii=False)+'\nK='+json.dumps(K)+'\nH='+json.dumps(H)+'\n')
for i in [1,7,9,13,18,22,25,32,39,41,45,48,51,56,63,64,68,71,77,82,87,91,96,98,104,105,108,111,117,120,123,128,130,134,135,141,145]:print(i,W[i]['text'],K[i])
print('end',E[145],H)
