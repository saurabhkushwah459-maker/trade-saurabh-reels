import numpy as np,soundfile as sf,json
from kokoro_onnx import Kokoro
from segs import S
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin')
SR=24000;out=[];t=0.85;tl=[]
out.append(np.zeros(int(t*SR)))
for sp,ds,gap in S:
    a,sr=k.create(sp,voice='hm_omega',speed=1.16,lang='hi')
    # trim silence
    m=np.where(np.abs(a)>0.01)[0];a=a[max(0,m[0]-240):m[-1]+480]
    d=len(a)/SR;tl.append([t,t+d,ds]);out.append(a)
    g=(.2 if ds[-1] in '।?!' else .08)+gap;out.append(np.zeros(int(g*SR)));t+=d+g
sf.write('voice.wav',np.concatenate(out),SR);json.dump(tl,open('tl.json','w'),ensure_ascii=False)
print('end',round(t,2))
for x in tl:print(round(x[0],2),round(x[1],2),x[2])
