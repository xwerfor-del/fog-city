import json,struct,numpy as np
j=json.load(open('ual1/AnimationLibrary_Godot_Standard.gltf'));N=j['nodes']
def M(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    m=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);s=n.get('scale',[1,1,1])
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    m[:3,:3]=R*s;m[:3,3]=n.get('translation',[0,0,0]);return m
par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
W={}
def w(i):
    if i not in W: W[i]=(w(par[i]) if i in par else np.eye(4))@M(N[i])
    return W[i]
for i,n in enumerate(N):
    if 'f_' in n['name'] or 'thumb' in n['name']: continue
    print(i,n['name'],par.get(i),np.round(w(i)[:3,3],3),'mesh' if 'mesh' in n else '', n.get('scale'))
a=[a for a in j['animations'] if a['name']=='Walk_Loop'][0]
print({(N[c['target']['node']]['name'],c['target']['path']) for c in a['channels'] if c['target']['path']!='rotation'})
