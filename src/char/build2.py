import re,pickle
exec(open('rig.py').read().split("if __name__=='__main__':")[0])
D2=pickle.load(open('ual2.pkl','rb'));rest=D2['rest']
CH={**child,'spine.001':'spine.002','spine.002':'spine.003','spine.003':'neck','neck':'head'}
par2={k:(name(par[idx[k]]) if k!='root' else None) for k in names}
A2={}
for k in names:
    if k=='root':continue
    c=CH.get(k);A2[k]=rotab(H[c]-H[k],rest[c][1]-rest[k][1]) if c and not k.startswith(('spine','neck')) else np.eye(3)
    if k.startswith('hand'):A2[k]=A2['forearm.'+k[-1]]
sc2=.945/rest['hips'][1][1]
def conv(fr):
    n=len(fr);t=np.arange(n)/30.;ch=[];RW2={}
    for k in names:
        if k=='root':RW2[k]=np.repeat(WH[k][None,:3,:3],n,0);continue
        RW2[k]=np.stack([f[k][0]@rest[k][0].T@A2[k]@WH[k][:3,:3] for f in fr])
    for k in names:
        if k=='root':continue
        q=m2q(np.einsum('nji,njk->nik',RW2[par2[k]],RW2[k]))
        for i in range(1,n):
            if q[i]@q[i-1]<0:q[i]*=-1
        ch.append((k,'rotation',t,q))
    d=np.stack([(f['hips'][1]-rest['hips'][1])*sc2+H['hips'] for f in fr]);iv=np.linalg.inv(WH['root']);ch.append(('hips','translation',t,(np.c_[d,np.ones(n)]@iv.T)[:,:3]));return ch
exec(open('fist.py').read());_F=np.zeros((len(P),len(names)))
for _i in range(4):_F[np.arange(len(P)),Jn[:,_i]]+=Wg[:,_i]
P,Nn=curl(P,Nn,_F)
if __name__=='__main__':
    import sys
    want=sys.argv[2].split(',');u1=dict(ual1());o=[]
    for w_ in want:
        if w_ in D2['clips']:o.append((w_,conv(D2['clips'][w_])))
        elif w_ in u1:o.append((w_,u1[w_]))
        else:print('missing',w_)
    build(sys.argv[1],o);import os;print(os.path.getsize(sys.argv[1]),len(o))
