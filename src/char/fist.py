# curl the fingers of the bind mesh into fists: bends everything past the knuckles around the knuckle line
def curl(P,Nn,Wg_full):
    P=P.copy();Nn=Nn.copy()
    for k in'LR':
        s=1 if k=='L' else -1;w=Wg_full[:,bi['hand.'+k]];m=w>.55;h=H['hand.'+k];Q=P[m]-h;d=np.array([s*.09,-.135,.045]);d/=np.linalg.norm(d)
        u=Q@d;L=np.percentile(u,99);far=Q[u>.45*L];c=far.mean(0);U,S_,Vt=np.linalg.svd(far-c);ax=[v-(v@d)*d for v in Vt];ax=[v/np.linalg.norm(v) for v in ax if np.linalg.norm(v)>.3];wd=np.array([np.ptp(far@v) for v in ax]);n=ax[int(np.argmin(wd))];
        if n[0]*s>0:n=-n   # palm looks toward the body
        a=np.cross(n,d);print(k,'len',round(L,3),'thick',wd.min().round(3),'wide',wd.max().round(3),'palm',n.round(2))
        k0=.50*L;R=.021;x=Q@d;y=Q@n;z=Q@a;y0=np.median(y[(x>k0)]);y=y-y0;t=np.clip((x-k0)/R/1.0,0,None);tm=np.radians(215);th=np.minimum(t,tm);ex=(t-th)*R;cx=k0+(R-y)*np.sin(th)*1.0;cy=R-(R-y)*np.cos(th);cx+=ex*np.cos(th);cy+=ex*np.sin(th);b=x>k0
        th=np.where(b,th,0);X=np.where(b,cx,x);Y_=np.where(b,cy,y)+y0;P[m]=h+np.outer(X,d)+np.outer(Y_,n)+np.outer(z,a)
        q=Nn[m];nx,ny,nz=q@d,q@n,q@a;Nn[m]=np.outer(nx*np.cos(th)-ny*np.sin(th),d)+np.outer(nx*np.sin(th)+ny*np.cos(th),n)+np.outer(nz,a)
    return P,Nn
