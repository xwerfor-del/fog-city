import json,struct,numpy as np,scipy.sparse as sp,io,sys
exec(open('toobj.py').read().split("print('box'")[0]); G=acc(A['TANGENT']).astype(float)
T3=rot(G[:,:3]);src=j;SB=B
exec(open('info.py').read().split('for i,n in enumerate(N):')[0]); UN=N; U_=j; UB=open('ual1/AnimationLibrary_Godot_Standard.bin','rb').read()
N=rot(acc.__globals__ and (lambda: None) and P*0) if False else None
# hero arrays
j=src;B=SB;Nn=rot(acc(A['NORMAL']).astype(float));P=rot(acc(A['POSITION']).astype(float));P[:,1]-=P[:,1].min();P*=1.9;UV=acc(A['TEXCOORD_0']).astype(np.float32);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
j=U_;N=UN
name=lambda i:UN[i]['name'].replace('DEF-','')
H={'root':(0,0,0),'hips':(0,.945,-.035),'spine.001':(0,1.08,-.03),'spine.002':(0,1.21,-.02),'spine.003':(0,1.35,-.02),'neck':(0,1.565,-.035),'head':(0,1.645,-.02)}
for s,k in((1,'L'),(-1,'R')):
    for n,(x,y,z) in {'shoulder':(.03,1.5,.0),'upper_arm':(.2,1.455,-.05),'forearm':(.385,1.25,-.035),'hand':(.53,1.065,.05),'thigh':(.1,.955,-.02),'shin':(.142,.52,-.035),'foot':(.165,.105,-.045),'toe':(.182,.025,.085)}.items(): H[f'{n}.{k}']=(s*x,y,z)
H={k:np.array(v,float) for k,v in H.items()}
ids=[i for i,n in enumerate(UN) if n['name'].startswith('DEF-') or n['name']=='root'];ids=[i for i in ids if name(i) in H];idx={name(i):i for i in ids}
RW={k:w(i) for k,i in idx.items()}
def rotab(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
child={}
for k in 'LR':
    s=1 if k=='L' else -1
    child.update({f'shoulder.{k}':f'upper_arm.{k}',f'upper_arm.{k}':f'forearm.{k}',f'forearm.{k}':f'hand.{k}',f'thigh.{k}':f'shin.{k}',f'shin.{k}':f'foot.{k}',f'foot.{k}':f'toe.{k}'})
WH={}
for k in H:
    R=RW[k][:3,:3].copy();R/=np.linalg.norm(R,axis=0)
    if k in child: D=rotab(RW[child[k]][:3,3]-RW[k][:3,3],H[child[k]]-H[k]);R=D@R
    elif k.startswith('hand'): s=1 if k[-1]=='L' else -1;R=rotab(np.array([s,0,0.]),np.array([s*.09,-.135,.045]))@R
    elif k.startswith('toe'): R=rotab(np.array([0,0,1.]),H[k]-H['foot.'+k[-1]]*[1,0,1]-[0,H[k][1],0])@R
    m=np.eye(4);m[:3,:3]=R;m[:3,3]=H[k];WH[k]=m
names=list(H);bi={k:i for i,k in enumerate(names)}
# weights on welded mesh
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.ravel();n=len(u);F=inv[I]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def seg(a,b):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((u-a)@d)/(d@d),0,1);return np.linalg.norm(u-(a+t[:,None]*d),axis=1),t
Wt=np.zeros((n,len(names)));x,y,z=u.T
# torso column blend by height
stops=[('hips',.98),('spine.001',1.13),('spine.002',1.27),('spine.003',1.42)]
def column():
    W_=np.zeros_like(Wt);r=np.ones(n)
    for (a,ya),(b,yb) in zip(stops,stops[1:]):
        t=ss(ya,yb,y);m=(y>=ya)&(y<yb);W_[m,bi[a]]=1-t[m];W_[m,bi[b]]=t[m]
    W_[y<stops[0][1],bi['hips']]=1;W_[y>=stops[-1][1],bi['spine.003']]=1;return W_
Wt=column()
nk=ss(1.55,1.61,y)*(np.hypot(x,z+.02)<.13+.0*x);hd=ss(1.60,1.66,y);hd=np.where(y>1.66,1,hd);nk=np.where(y>1.66,1,nk)
Wt*=(1-nk)[:,None];Wt[:,bi['neck']]+=nk*(1-hd);Wt[:,bi['head']]+=nk*hd
for s,k in((1,'L'),(-1,'R')):
    a,e,h=H['upper_arm.'+k],H['forearm.'+k],H['hand.'+k];tip=h+(h-e)*.7
    da,ta=seg(a,e);de,_=seg(e,h);dh,_=seg(h,tip);d=np.minimum(np.minimum(da,de),dh)
    ax=e-a;along=((u-a)@ax)/np.linalg.norm(ax)
    # arm region: beyond the armpit plane
    plane=(s*x-.175)*.86+(1.455-y)*.0
    arm=ss(-.01,.09,(s*x-.19)+.35*(np.clip(1.5-y,0,1)*0))*np.where(s*x>.285,1,ss(.17,.12,d))
    arm=np.where((s*x>.26)&(y<.95+.0)&(d>.12),0,arm)
    f1=np.linalg.norm(ax);t2=ss(f1-.055,f1+.055,along)
    ax2=h-e;al2=((u-e)@ax2)/np.linalg.norm(ax2);f2=np.linalg.norm(ax2);t3=ss(f2-.03,f2+.02,al2)
    Wt*=(1-arm)[:,None]
    Wt[:,bi['upper_arm.'+k]]+=arm*(1-t2);Wt[:,bi['forearm.'+k]]+=arm*t2*(1-t3);Wt[:,bi['hand.'+k]]+=arm*t2*t3
    # clavicle share
    c=ss(.05,.17,s*x)*ss(1.36,1.48,y)*(y<1.62)*.6*Wt[:,bi['spine.003']];Wt[:,bi['spine.003']]-=c;Wt[:,bi['shoulder.'+k]]+=c
low=(y<1.02)&(abs(x)<.32)&~((abs(x)>.265)&(y>.8))
hand=sum(Wt[:,bi[q+'.'+k]] for q in('hand','forearm','upper_arm') for k in'LR')>.3
low&=~hand
for s,k in((1,'L'),(-1,'R')):
    side=ss(-.045,.045,s*x);th=ss(1.0,.74,y)*side
    kn,an=H['shin.'+k],H['foot.'+k];t=np.clip((y-an[1])/(kn[1]-an[1]),0,1.3);cx=an[0]+(kn[0]-an[0])*t;cz=an[2]+(kn[2]-an[2])*t;r=np.hypot(x-cx,z-cz)
    coat=(y>.485)&(r>.093);sh=np.where(coat,0,ss(.585,.455,y));ft=ss(.15,.085,y);toe=ss(.06,.115,z)*(y<.12)
    if k=='L': Z=np.zeros_like(Wt)
    Z[:,bi['thigh.'+k]]=th*(1-sh);Z[:,bi['shin.'+k]]=th*sh*(1-ft);Z[:,bi['foot.'+k]]=th*sh*ft*(1-toe);Z[:,bi['toe.'+k]]=th*sh*ft*toe
hp=1-Z.sum(1);base=column()
Z+=base*hp[:,None];Wt[low]=Z[low]
# smooth
E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);L=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();L=((L+L.T)>0).astype(float);D=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))
lock=(y>1.68)|(y<.45)
for _ in range(6):
    N2=.5*Wt+.5*(D@(L@Wt));Wt=np.where(lock[:,None],Wt,N2)
Wt/=Wt.sum(1,keepdims=True);O=np.argsort(-Wt,1)[:,:4];V4=np.take_along_axis(Wt,O,1);V4/=V4.sum(1,keepdims=True)
Jn=O[inv].astype(np.uint8);Wg=V4[inv].astype(np.float32);Wg/=Wg.sum(1,keepdims=True)
# ---- write glb
class W_:
    def __init__(s): s.b=bytearray();s.v=[];s.a=[]
    def raw(s,d,target=None):
        while len(s.b)%4:s.b.append(0)
        v={'buffer':0,'byteOffset':len(s.b),'byteLength':len(d)}
        if target:v['target']=target
        s.b+=d;s.v.append(v);return len(s.v)-1
    def acc(s,x,ty,ct,target=None,mm=False):
        a={'bufferView':s.raw(x.tobytes(),target),'componentType':ct,'count':len(x),'type':ty}
        if mm:a['min']=np.atleast_1d(x.min(0)).tolist();a['max']=np.atleast_1d(x.max(0)).tolist()
        s.a.append(a);return len(s.a)-1
def m2q(R):
    from scipy.spatial.transform import Rotation as Q;return Q.from_matrix(R).as_quat()
def uacc(i):
    a=U_['accessors'][i];v=U_['bufferViews'][a['bufferView']];c=C[a['type']];return np.frombuffer(UB,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],c)
def build(out,clips):
    g=W_();f4=lambda x:x.astype(np.float32)
    at={'POSITION':g.acc(f4(P),'VEC3',5126,34962,True),'NORMAL':g.acc(f4(Nn),'VEC3',5126,34962),'TANGENT':g.acc(f4(np.c_[T3,G[:,3]]),'VEC4',5126,34962),'TEXCOORD_0':g.acc(f4(UV),'VEC2',5126,34962),'JOINTS_0':g.acc(Jn,'VEC4',5121,34962),'WEIGHTS_0':g.acc(f4(Wg),'VEC4',5126,34962)}
    ix=g.acc(I.ravel().astype(np.uint16),'SCALAR',5123,34963)
    ibm=np.stack([np.linalg.inv(WH[k]).T for k in names]).reshape(-1,16);ib=g.acc(f4(ibm),'MAT4',5126)
    nodes=[];pn={k:(name(par[idx[k]]) if k!='root' else None) for k in names};LT={}
    for k in names:
        l=WH[k] if not pn[k] else np.linalg.inv(WH[pn[k]])@WH[k];LT[k]=l
        nodes.append({'name':k.replace('.','_'),'translation':l[:3,3].tolist(),'rotation':m2q(l[:3,:3]).tolist()})
    for k in names:
        c=[bi[q] for q in names if pn[q]==k]
        if c:nodes[bi[k]]['children']=c
    nodes+= [{'name':'Hero','mesh':0,'skin':0},{'name':'HeroRig','children':[0,len(nodes)]}]
    ims=[]
    for im in src['images']:
        v=src['bufferViews'][im['bufferView']];d=SB[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if len(d)>1e6:
            from PIL import Image;o=io.BytesIO();Image.open(io.BytesIO(d)).convert('RGB').resize((1024,1024),1).save(o,'JPEG',quality=88);d=o.getvalue()
        ims.append({'bufferView':g.raw(d),'mimeType':'image/jpeg'})
    rs=.955/.932;an=[]
    for nm,ch in clips:
        sm=[];cs=[];tc={}
        for k,pa,t,val in ch:
            if t.tobytes() not in tc: tc[t.tobytes()]=g.acc(f4(t),'SCALAR',5126,None,True)
            sm.append({'input':tc[t.tobytes()],'output':g.acc(f4(val),'VEC4' if pa=='rotation' else 'VEC3',5126),'interpolation':'LINEAR'});cs.append({'sampler':len(sm)-1,'target':{'node':bi[k],'path':pa}})
        an.append({'name':nm,'samplers':sm,'channels':cs})
    q={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[len(nodes)-1]}],'nodes':nodes,'meshes':[{'primitives':[{'attributes':at,'indices':ix,'material':0}]}],'skins':[{'inverseBindMatrices':ib,'joints':list(range(len(names))),'skeleton':0}],'materials':[dict(src['materials'][0],name='hero',doubleSided=True)],'textures':[{'source':t['source']} for t in src['textures']],'images':ims,'animations':an,'accessors':g.a,'bufferViews':g.v,'buffers':[{'byteLength':len(g.b)}]}
    if not an:q.pop('animations')
    s=json.dumps(q,separators=(',',':')).encode();s+=b' '*(-len(s)%4);b_=bytes(g.b)+b'\0'*(-len(g.b)%4)
    open(out,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(s)+len(b_),len(s),0x4E4F534A)+s+struct.pack('<II',len(b_),0x4E4942)+b_)
rs=.955/.932
hl=np.linalg.inv(WH['root'])@np.r_[H['hips'],1];uh=(np.linalg.inv(RW['root'])@RW['hips'])[:3,3]
def ual1():
    out=[]
    for a in U_['animations']:
        ch=[]
        for c in a['channels']:
            k=name(c['target']['node']);pa=c['target']['path']
            if k not in bi or pa=='scale' or(pa=='translation' and k!='hips' and k!='root'):continue
            s=a['samplers'][c['sampler']];t=uacc(s['input'])[:,0];v=uacc(s['output'])
            if s.get('interpolation')=='CUBICSPLINE':v=v[1::3]
            if k=='hips' and pa=='translation':v=(v-uh)*rs+hl[:3]
            ch.append((k,pa,t,v))
        out.append((a['name'],ch))
    return out
if __name__=='__main__':
    c=ual1();build('hero_rigged.glb',c);import os;print(os.path.getsize('hero_rigged.glb'),len(c),'root rot',np.round(RW['root'],2).tolist(), 'hips local',uh,hl)
