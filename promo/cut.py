# exact cuts of Grady's take: line spans + the pause at every clause break; long pauses capped
import soundfile as sf,numpy as np,json,difflib,re,sherpa_onnx as s
from scipy.signal import resample_poly
from lines import *
LN=[(.45,6.09,[(.71,.79),(2.0,.76),(3.71,.58),(4.88,.45)]),(7.29,12.32,[(7.88,.28),(8.73,.77),(9.97,.42),(10.95,.82)]),(13.35,18.46,[(13.99,.82),(15.68,.75),(16.97,.3),(17.6,.38)]),(19.34,24.07,[(20.38,.59),(21.37,.2),(21.85,.46),(22.63,.18),(23.38,.18)]),(24.89,27.82,[(26.1,.36)]),(28.56,37.01,[(29.71,.71),(32.23,.49),(34.06,.56),(35.21,.34),(36.11,.29)]),(37.93,41.61,[(38.9,.46),(40.36,.36)]),(42.31,47.92,[(43.0,.37),(43.93,.37),(44.86,.29),(45.64,.39),(46.77,.65)]),(48.83,55.84,[(50.65,.92),(53.18,.99),(54.73,.4)]),(57.05,61.98,[(58.07,.36),(59.67,.3)]),(62.88,65.52,[(63.98,.51)]),(66.55,68.94,[]),(70.02,75.61,[(71.22,.56),(72.35,.89)]),(76.75,80.08,[(77.11,.67),(78.57,.83)])]
CAP={'hello':.45,'close':.5,'talk':.45}
a,sr=sf.read('grady.wav');a=a.mean(1);rec=s.OfflineRecognizer.from_whisper('asr/base.en-encoder.int8.onnx','asr/base.en-decoder.int8.onnx','asr/base.en-tokens.txt',num_threads=4)
nm=lambda t:re.sub(r'[^a-z ]','',t.lower().replace('okay','ok').replace('a i','ai').replace('2 or 3','two or three')).split()
out=[]
for i,(id,(x,y,G)) in enumerate(zip(ID,LN)):
    n=len(re.split(r'(?<=[.,?])\s+',L[i]));assert n==len(G)+1,(id,n,len(G))
    cp=CAP.get(id,.32);P=[];st=[0.];en=[];pos=x-.03;T=.0
    for g,d in G:
        k=min(d,cp);mid=k/2;z=a[int(pos*sr):int((g+mid)*sr)].copy();f=int(.02*sr);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);P.append(z);T+=len(z)/sr;en.append(T-mid);st.append(T+k-mid);pos=g+d-(k-mid)
    z=a[int(pos*sr):int((y+.1)*sr)].copy();f=int(.02*sr);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);P.append(z);T+=len(z)/sr;en.append(T-.1);st[0]=.03
    v=np.concatenate(P);sf.write(f'vo/{i:02d}.wav',v,sr);out.append(dict(st=st,en=en,d=T))
    t=rec.create_stream();t.accept_waveform(16000,resample_poly(np.pad(v,6000),2,3).astype('float32'));rec.decode_stream(t);h=t.result.text.strip();print(f'{i:02d} {T:5.2f}s {difflib.SequenceMatcher(None,nm(L[i]),nm(h)).ratio():.2f} {h}')
json.dump(out,open('vo/cl.json','w'))
