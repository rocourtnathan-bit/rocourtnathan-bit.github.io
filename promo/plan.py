import json,re,math
from lines import *
C=json.load(open('vo/cl.json'));LEAD=.35;t=0;o=[]
for id,tx,c in zip(ID,L,C):
    cl=re.split(r'(?<=[.,?])\s+',tx);D=math.ceil((LEAD+c['d']+{'hello':.6,'brain':1.2,'show3d':1.6,'research':.9,'close':3.4,'ais':1.7,'upgrade':.8}.get(id,.45))*2)/2
    o.append(dict(id=id,start=t,dur=D,vo=LEAD,text=tx,cl=[[k,round(LEAD+a,3),round(LEAD+b,3)] for k,a,b in zip(cl,c['st'],c['en'])]));t+=D
    print(id,o[-1]['start'],D,[(k[0][:12],k[1]) for k in o[-1]['cl']])
json.dump(dict(total=t,scenes=o),open('site/timeline.json','w'));print('TOTAL',t)
