import json
w=[x for x in json.load(open('words.json')) if not x[1].startswith('[') and not x[1].endswith(']')]
D="""₹100 का Share… ₹90 पर आ गया।|वापस ₹100 के लिए, 10% _ काफ़ी?|नहीं!|अब देखो।|₹100 _ का सामान,|10% _ सस्ता,|₹90 _|अब ₹90 पर 10% _ बढ़ाओ…|बने सिर्फ़ ₹99!|क्योंकि ₹90 का 10% _|बस ₹9 _|₹100 तक चाहिए ₹10 _|10 ÷ 90…|मतलब 11.1% _ _ _|लोग सोचते हैं,|10% गिरा,|तो 10% चढ़कर बराबर।|गलत!|Upstox की खबर,|Ambuja Cements इस साल|करीब 41% _ गिरा।|वापसी के लिए,|करीब 69% _|चढ़ना पड़ेगा।|याद रखो।|वापसी = गिरावट,|÷ बचा पैसा।|अब दिमाग़ी सवाल।|₹200 _ का Share,|₹150 _ पर आया।|वापस ₹200 _ के लिए|कितना चढ़ना होगा?|A) 25% _|B) 33.3% _|C) 50% _|जवाब Comment में लिखो।|रोज़ की Daily News के लिए,|Follow करो और Story देखो।"""
L=[l.split(' ') for l in D.split('|')]
n=sum(len(l) for l in L);print(n,len(w));assert n==len(w),(n,len(w))
i=0;RAW=[]
for l in L:
    seg=[]
    for d in l:
        if d!='_':seg.append(f"{w[i][0]:.2f},{d}")
        i+=1
    RAW.append(' '.join(seg))
open('raw.txt','w').write('|'.join(RAW))
