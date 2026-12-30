# The big city around the old core. x right, z south, y up. Writes site/c<k>.bin sectors and site/city.json (collision, props, lamps, probes, map)
import numpy as np,random,math,json,gzip,pickle
R=random.Random(11);G=4.8;F=3.6
SEC=125.;sect={};COL=[];LG=[];INST=[];SG=json.load(open('signs.json'));RECT=[]   # RECT: building footprints for light occlusion x0,x1,z0,z1,h
def addv(m,p,n,uv,i,a=None):
    p=np.asarray(p,float);c=p.mean(0);k=(int((c[0]+250)//SEC),int((c[2]+240)//(515/4)));k=(min(max(k[0],0),3),min(max(k[1],0),3));g=sect.setdefault(k,{}).setdefault(m,dict(p=[],n=[],uv=[],i=[],a=[],c=0))
    g['p'].append(p);g['n'].append(np.asarray(n,float));g['uv'].append(np.asarray(uv,float));g['i'].append(np.asarray(i)+g['c']);g['a'].append(np.full(len(p),.5) if a is None else np.broadcast_to(a,len(p)).astype(float));g['c']+=len(p)
def grid(m,O,U,Vv,w,h,sx,sy,uvo=(0,0),uvs=1.,a=None,uvf=None):
    """subdivided quad, normal = U x V"""
    O,U,Vv=[np.array(q,float) for q in(O,U,Vv)];nx=max(1,round(w/sx));ny=max(1,round(h/sy));u,v=np.meshgrid(np.linspace(0,w,nx+1),np.linspace(0,h,ny+1));u=u.ravel();v=v.ravel();P=O+U*u[:,None]+Vv*v[:,None];I=[]
    for j in range(ny):
        for i in range(nx):q=j*(nx+1)+i;I+=[q,q+1,q+nx+2,q,q+nx+2,q+nx+1]
    uv=uvf(u,v) if uvf else np.c_[(u+uvo[0])/uvs,(v+uvo[1])/uvs];addv(m,P,np.repeat(np.cross(U,Vv)[None],len(P),0),uv,I,a)
def box(m,c,s,uvs=3.,sub=3.,faces='xyzXYZ',a=None):
    c=np.array(c,float);s=np.array(s,float);E=np.eye(3)
    for ax,(u,v) in((0,(2,1)),(1,(0,2)),(2,(0,1))):
        for sg in(1,-1):
            if ('XYZ' if sg>0 else 'xyz')[ax] not in faces:continue
            U=E[u].copy();W=E[v].copy()
            if np.dot(np.cross(U,W),E[ax])*sg<0:U=-U
            O=c+E[ax]*sg*s[ax]/2-U*s[u]/2-W*s[v]/2;grid(m,O,U,W,s[u],s[v],sub,sub,(abs(c[0]*1.3+c[2]*.7),c[1]),uvs,a)
def beam(m,a,b,w,h=None):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;h=h or w;u=np.cross(d,[0,1,0] if abs(d[1])<.95 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(u,d)
    for n,t,wn,wt in((u,v,w,h),(-u,-v,w,h),(v,-u,h,w),(-v,u,h,w)):
        O=a+n*wn/2-t*wt/2
        # normal = U x V must equal n
        grid(m,O if np.cross(t,d)@n>0 else O+t*wt,t if np.cross(t,d)@n>0 else -t,d,wt,L,9,4)
def cyl(m,x,z,y0,y1,r0,r1,seg=14,sy=4.,uvs=2.4,cap=False):
    n=max(1,round((y1-y0)/sy));P=[];N=[];T=[];I=[]
    for j in range(n+1):
        t=j/n;r=r0+(r1-r0)*t;y=y0+(y1-y0)*t
        for i in range(seg+1):a=2*math.pi*i/seg;P.append((x+r*math.cos(a),y,z+r*math.sin(a)));N.append((math.cos(a),0,math.sin(a)));T.append((a*r0/uvs,y/uvs))
    for j in range(n):
        for i in range(seg):q=j*(seg+1)+i;I+=[q,q+seg+1,q+seg+2,q,q+seg+2,q+1]
    addv(m,P,N,T,I)
    if cap:
        P=[(x,y1,z)]+[(x+r1*math.cos(2*math.pi*i/seg),y1,z+r1*math.sin(2*math.pi*i/seg)) for i in range(seg+1)];addv(m,P,[(0,1,0)]*len(P),[(p[0]/uvs,p[2]/uvs) for p in P],[q for i in range(1,seg+1) for q in(0,i+1,i)])
def prop(k,x,z,rot=0,y=0,s=1.,col=None):INST.append([k,x,y,z,rot,s,col])
def lampAt(x,z,P=420,c=(1,.62,.30),y=0,post=True):
    if post:prop('lampost',x,z,0,y);COL.append([x-.14,x+.14,-z-.14,-z+.14,3.6+y,y-.5])
    LG.append(dict(p=[x,y+3.76,z],c=list(c),P=P,t='S'))
def glow(x,y,z,c,P):LG.append(dict(p=[x,y,z],c=list(c),P=P,t='n'))
Y=np.array([0,1.,0])
def sign(n,o,X,N,w,h,z=.12,mode=0,ph=0,both=False,back=True):
    x,y,W,H=SG[n];e=2;X,N,o=[np.array(q,float) for q in(X,N,o)];uv=np.array([[(x+e)/2048,1-(y+H-e)/2048],[(x+W-e)/2048,1-(y+H-e)/2048],[(x+W-e)/2048,1-(y+e)/2048],[(x+e)/2048,1-(y+e)/2048]])
    for k in((1,-1) if both else(1,)):
        c=o+N*(z if k>0 else -z);q=np.array([c-X*k*w/2-Y*h/2,c+X*k*w/2-Y*h/2,c+X*k*w/2+Y*h/2,c-X*k*w/2+Y*h/2]);addv('neon',q,np.repeat((N*k)[None],4,0),uv,[0,1,2,0,2,3],mode+ph*.99)
    if back:box('metal_v',o,np.abs(X)*(w+.12)+np.abs(N)*(z*2-.03)+Y*(h+.12),1.,9)
NCOL=dict(hotel=(1,.2,.25),echo=(1,.25,.3),gin=(.35,1,.6),sight=(.3,.85,1),shadow=(.6,.35,1),mirror=(1,.25,.65),bar=(1,.35,.8),thread=(1,.65,.3),harbour=(1,.62,.28))
# ---------------------------------------------------------------- facades
BAY=dict(factory=4.);AW=['#7a1518','#1d4a35','#27324f','#7a5a1c']
def facade(st,A,X,N,L,fl,shops=True,tint=.5,b0=None,back=False,det=1.):
    """wall from A going along X for L metres, facing N"""
    A,X,N=[np.array(q,float) for q in(A,X,N)];bw=BAY.get(st,3.);nb=max(1,round(L/bw));w=L/nb;per=int(12/bw);b0=R.randrange(per) if b0 is None else b0;H=G+F*(fl-1)
    if st=='shops' and shops and nb>=2 and b0 in(1,):b0=0
    if st in('deco',) :b0=b0//2*2
    m='f_'+st;U=lambda u:(b0+u/w)/per
    # the ground row: courts and backs get the upper storey instead of shop fronts
    g0=(0,G/12) if not back or st in('slum','warehouse','factory','tenement') else ((G+.0)/12,(G+F)/12)
    grid(m,A,X,Y,L,G,w,2.4,uvf=lambda u,v:np.c_[U(u),g0[0]+v/G*(g0[1]-g0[0])],a=tint)
    for f in range(1,fl):
        r=(f+1)%2;v0=(G+F*r)/12;grid(m,A+Y*(G+F*(f-1)),X,Y,L,F,w,3.6,uvf=lambda u,v:np.c_[U(u),v0+v/12],a=tint)
    C=A+X*L/2;ax=np.abs(X);an=np.abs(N)
    tr=dict(tenement='stone_v',shops='stone_v',stucco='c_stucco',office='stone_v',deco='stone_v',factory='brickB_v',warehouse='brickB_v',slum='brickB_v')[st]
    if not back:
        box(tr,C+Y*(H+.12)+N*.16,ax*(L+.1)+an*.52+Y*.26,3,6);box(tr,C+Y*(H-.16)+N*.09,ax*L+an*.34+Y*.2,3,6)
        if st in('stucco','office','deco'):
            for i in range(int(L/.75)):box(tr,A+X*(.37+i*.75)+Y*(H-.10)+N*.27,ax*.22+an*.26+Y*.24,3,9,'xyzXZ' if 0 else 'xyzXYZ')
        box(tr,C+Y*(H+.7),ax*L+an*.32+Y*.95,3,6)
        if st=='deco':
            for i in range(nb+1):box(tr,A+X*min(max(i*w,.2),L-.2)+Y*(H+1.0)+N*.12,ax*.42+an*.36+Y*(2.2 if i%2 else 1.4),3,9)
    phi=math.atan2(N[0],N[2])
    if not back:
        for i in range(nb):
            q=A+X*(i+.5)*w;b=(b0+i)%per
            if st=='shops':
                if b in(0,) and i+1<nb and R.random()<.6:c=A+X*(i+1)*w;prop('awning',c[0]+N[0]*.2,c[2]+N[2]*.2,phi,0,1.9 if 0 else 1.55,R.choice(AW))
                elif b==2 and R.random()<.5:prop('awning',q[0]+N[0]*.2,q[2]+N[2]*.2,phi,0,.95,R.choice(AW))
            if st in('stucco','deco') and i%2==1 and R.random()<.8:prop('balcony',q[0],q[2],phi,G+(.35 if st=='stucco' else .7),1.)
            if st=='stucco' and R.random()<.2 and fl>3:prop('balcony',q[0],q[2],phi,G+F+.7,.85)
    elif st in('tenement','slum','warehouse') and L>8 and R.random()<.6*det:
        q=A+X*L*.5
        for f in range(1,min(fl,5)):prop('stair',q[0],q[2],phi,G+F*(f-1)+.3)
    return H
def building(st,x0,x1,z0,z1,fl,faces,tint=None):
    """faces: dict side->'front'|'back'|'party'|None, sides N S W E"""
    tint=R.random() if tint is None else tint;H=G+F*(fl-1);S=dict(N=((x1,0,z0),(-1,0,0),(0,0,-1),x1-x0),S=((x0,0,z1),(1,0,0),(0,0,1),x1-x0),W=((x0,0,z0),(0,0,1),(-1,0,0),z1-z0),E=((x1,0,z1),(0,0,-1),(1,0,0),z1-z0))
    for s,k in faces.items():
        A,X,N,L=S[s]
        if L<.5 or not k:continue
        if k=='party':grid('brickB_v',np.array(A)+Y*max(0,H-11),X,Y,L,min(H,11)+.9,6,6,(abs(A[0]+A[2]),0),1.8,.5)
        elif k=='blind':grid('brickB_v',A,X,Y,L,H+.6,4,4,(abs(A[0]+A[2]),0),1.8,.5)
        else:facade(st,A,X,N,L,fl,True,tint,back=k=='back')
    top=H+.02;w,d=x1-x0,z1-z0
    if st in('tenement','slum','stucco','shops','warehouse') and R.random()<.8:
        al=w>=d;h=min(w,d)*.30;ov=.0
        if al:
            zm=(z0+z1)/2;sl=math.hypot(d/2,h);grid('roof_v',(x0,top+.5,z1),(1,0,0),(0,h/sl,-d/2/sl),w,sl,5,4,(0,0),2.4);grid('roof_v',(x1,top+.5,z0),(-1,0,0),(0,h/sl,d/2/sl),w,sl,5,4,(0,0),2.4)
            for x,n in((x0,-1),(x1,1)):P=[(x,top+.5,z0),(x,top+.5,z1),(x,top+.5+h,zm)];addv('brickB_v',P,[(n,0,0)]*3,[(0,0),(d/1.8,0),(d/3.6,h/1.8)],[0,1,2] if n<0 else [0,2,1])
        else:
            xm=(x0+x1)/2;sl=math.hypot(w/2,h);grid('roof_v',(x0,top+.5,z0),(0,0,1),(w/2/sl,h/sl,0),d,sl,5,4,(0,0),2.4);grid('roof_v',(x1,top+.5,z1),(0,0,-1),(-w/2/sl,h/sl,0),d,sl,5,4,(0,0),2.4)
            for z,n in((z0,-1),(z1,1)):P=[(x0,top+.5,z),(x1,top+.5,z),(xm,top+.5+h,z)];addv('brickB_v',P,[(0,0,n)]*3,[(0,0),(w/1.8,0),(w/3.6,h/1.8)],[0,1,2] if n>0 else [0,2,1])
        for q in((x0+.9,1),(x1-.9,1)) if al else ((z0+.9,0),(z1-.9,0)):
            if R.random()<.75:prop('stack',q[0] if q[1] else (x0+x1)/2,(z0+z1)/2 if q[1] else q[0],math.pi/2 if q[1] else 0,top+h-.9,1.05)
    else:
        grid('roof_v',(x0,top+.1,z1),(1,0,0),(0,0,-1),w,d,6,6,(0,0),2.4)
        if R.random()<.6:prop('stack',x0+w*R.uniform(.25,.75),z0+d*R.uniform(.3,.7),R.choice((0,math.pi/2)),top)
        if w>8 and d>8 and R.random()<.4:box('brickB_v',(x0+w*.6,top+1.3,z0+d*.45),(3,2.6,3),1.8,4)
    RECT.append((x0,x1,z0,z1,H));COL.append([x0,x1,-z1,-z0,99])
def lots(L,lo=11,hi=20):
    n=max(1,round(L/R.uniform(lo,hi)));w=[R.uniform(.8,1.25) for _ in range(n)];s=sum(w);o=[0]
    for q in w:o.append(o[-1]+q/s*L)
    return o
DIST=dict(slum=(['slum','slum','tenement','warehouse'],(3,5)),tenement=(['tenement','tenement','shops','slum'],(4,6)),shops=(['shops','shops','deco','office','tenement'],(4,6)),office=(['office','office','deco','shops'],(5,8)),deco=(['deco','deco','office'],(5,8)),stucco=(['stucco','stucco','stucco','office'],(4,5)),factory=(['factory','factory','warehouse'],(3,4)),warehouse=(['warehouse','warehouse','factory'],(4,5)))
GAPS=[];COURT=[]
def block(x0,x1,z0,z1,dist,gaps='NSWE',D=11.):
    """perimeter buildings round a court, reached by covered or open passages"""
    st,fr=DIST[dist];W,H=x1-x0,z1-z0;P=3.4;cx=(x0+x1)/2+R.uniform(-5,5);cz=(z0+z1)/2+R.uniform(-3,3);thin=H<2*D+6 or W<2*D+6;pick=lambda:(R.choice(st),R.randint(*fr))
    nb='N' in gaps;sb='S' in gaps
    if thin:
        q=lots(W)
        for a,b in zip(q,q[1:]):s,f=pick();building(s,x0+a,x0+b,z0,z1,f,dict(N='front',S='front',W='front' if a==0 else 'party',E='front' if b==q[-1] else 'party'))
        return
    for side in'NS':
        za,zb=(z0,z0+D) if side=='N' else (z1-D,z1);seg=[(x0,cx-P/2),(cx+P/2,x1)] if side in gaps else [(x0,x1)]
        for sa,sb_ in seg:
            q=lots(sb_-sa)
            for a,b in zip(q,q[1:]):
                a+=sa;b+=sa;s,f=pick();fc={side:'front',('S' if side=='N' else 'N'):'back'}
                fc['W']='front' if a==x0 else ('blind' if abs(a-cx-P/2)<.01 else 'party');fc['E']='front' if abs(b-x1)<.01 else('blind' if abs(b-cx+P/2)<.01 else 'party');building(s,a,b,za,zb,f,fc)
        if side in gaps:COURT.append(('pass',cx-P/2,cx+P/2,za,zb))
    for side in'WE':
        xa,xb=(x0,x0+D) if side=='W' else (x1-D,x1);seg=[(z0+D,cz-P/2),(cz+P/2,z1-D)] if side in gaps else [(z0+D,z1-D)]
        for sa,sb_ in seg:
            if sb_-sa<3:continue
            q=lots(sb_-sa)
            for a,b in zip(q,q[1:]):a+=sa;b+=sa;s,f=pick();building(s,xa,xb,a,b,f,{side:'front',('E' if side=='W' else 'W'):'back','N':'blind' if abs(a-cz-P/2)<.01 else 'party','S':'blind' if abs(b-cz+P/2)<.01 else 'party'})
        if side in gaps:COURT.append(('pass',xa,xb,cz-P/2,cz+P/2))
    c=(x0+D,x1-D,z0+D,z1-D);COURT.append(('court',*c));court(*c,dist,cx,cz)
def court(x0,x1,z0,z1,dist,cx,cz):
    w,d=x1-x0,z1-z0;lampAt(cx+2.4,cz+2.2,250,(1,.55,.24));free=lambda x,z:abs(x-cx)>2.6 and abs(z-cz)>2.3
    for _ in range(int(w*d/45)):
        for t in range(8):
            x,z=R.uniform(x0+.8,x1-.8),R.uniform(z0+.8,z1-.8)
            if free(x,z):break
        else:continue
        k=R.random()
        if k<.4:
            s=R.uniform(.8,1.7);h=s*R.uniform(.7,1);box('wood_v',(x,h/2,z),(s,h,s),1.1,3,'xzXYZ');COL.append([x-s/2,x+s/2,-z-s/2,-z+s/2,h])
            if R.random()<.4:box('wood_v',(x+.1,h+s*.3,z-.1),(s*.6,s*.6,s*.6),1.1,3,'xzXYZ')
        elif k<.6:cyl('metal_v',x,z,0,.95,.3,.3,12,2,2,True);COL.append([x-.3,x+.3,-z-.3,-z+.3,.95])
        elif k<.75 and dist in('slum','tenement','shops'):prop('cart',x,z,R.uniform(0,6));COL.append([x-.8,x+.8,-z-.6,-z+.6,1.1])
    if dist in('slum','tenement'):
        for i in range(3):prop('laundry',R.uniform(x0+4,x1-4),R.uniform(z0+3,z1-3),R.choice((0,math.pi/2,.4)),R.uniform(3.4,7.5),R.uniform(1,1.5))
    if w>18 and d>14 and dist not in('stucco',):  # a shed cuts the court into corners to hide in
        x=x0+w*(.24 if cx>(x0+x1)/2 else .76);z=z0+d*(.24 if cz>(z0+z1)/2 else .76)
        if free(x-3,z-2.4) and free(x+3,z+2.4) and free(x-3,z+2.4) and free(x+3,z-2.4):
            box('brickB_v',(x,1.6,z),(5.4,3.2,4.2),1.8,2,'xzXZ');box('roof_v',(x,3.3,z),(5.9,.2,4.7),2.4,3);COL.append([x-2.7,x+2.7,-z-2.1,-z+2.1,3.3]);RECT.append((x-2.7,x+2.7,z-2.1,z+2.1,3.2))
    if dist=='stucco':
        for _ in range(3):
            x,z=R.uniform(x0+2,x1-2),R.uniform(z0+2,z1-2)
            if free(x,z):prop(R.choice(('tree1','tree2')),x,z,R.uniform(0,6),0,R.uniform(.8,1.1));COL.append([x-.2,x+.2,-z-.2,-z+.2,4])
# ---------------------------------------------------------------- plan
XS=[(-240,-190),(-178,-124),(-112,-62),(-50,-6),(6,50),(62,112),(124,178),(190,240)]
ROW=dict(N3=(-230,-184),N2=(-172,-124),N1=(-112,-64),M1=(-52,-2),M2=(10,60),S1=(134,152),S2=(164,208),S3=(220,264))
PLAN=dict(N3=['slum','slum','tenement','tenement','shops','office','stucco','stucco'],N2=['slum','slum','tenement','shops','deco','office','CEM','stucco'],N1=['slum','tenement','tenement','shops','shops','office','stucco','stucco'],
 M1=['factory','factory','tenement',0,0,'office','stucco','PARK'],M2=['GAS','warehouse','shops',0,0,'shops','office','deco'],S1=['warehouse','warehouse','warehouse',0,0,'shops','shops','office'],S2=['factory','warehouse','slum','shops','deco','TOWER','shops','warehouse'],S3=['slum','tenement','tenement','tenement','shops','office','tenement','warehouse'])
def fences(x0,x1,z0,z1,gate):
    for (ax,ay),(bx_,by) in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))):
        L=math.hypot(bx_-ax,by-ay);n=round(L/3);d=((bx_-ax)/L,(by-ay)/L)
        for i in range(n):
            if gate and n//2-1<=i<=n//2:continue
            x,z=ax+d[0]*(i+.5)*L/n,ay+d[1]*(i+.5)*L/n;prop('fence',x,z,-math.atan2(d[1],d[0]),.35,L/n/3)
        g=(n//2-1)*L/n;e=(n//2+1)*L/n
        for a,b in((0,g),(e,L)):
            xa,za,xb,zb=ax+d[0]*a,ay+d[1]*a,ax+d[0]*b,ay+d[1]*b;xx=sorted((xa,xb));zz=sorted((za,zb));box('stone_v',((xa+xb)/2,.2,(za+zb)/2),(abs(xb-xa)+.4,.4,abs(zb-za)+.4),3,4);COL.append([xx[0]-.18,xx[1]+.18,-zz[1]-.18,-zz[0]+.18,1.9])
def cemetery(x0,x1,z0,z1):
    fences(x0+.4,x1-.4,z0+.4,z1-.4,True);cx,cz=(x0+x1)/2,(z0+z1)/2;COURT.append(('grass',x0,x1,z0,z1))
    # church
    ax,az=x0+17,cz-6;w,d,h=11,24,9.;box('stone_v',(ax,h/2,az),(w,h,d),3.2,2.4,'xzXZ');sl=math.hypot(w/2,7);grid('roof_v',(ax-w/2-.3,h,az-d/2),(0,0,1),(w/2/sl,7/sl,0),d,sl,4,3,(0,0),2.4);grid('roof_v',(ax+w/2+.3,h,az+d/2),(0,0,-1),(-w/2/sl,7/sl,0),d,sl,4,3,(0,0),2.4)
    for z,n in((az-d/2,-1),(az+d/2,1)):P=[(ax-w/2,h,z),(ax+w/2,h,z),(ax,h+7,z)];addv('stone_v',P,[(0,0,n)]*3,[(0,0),(w/3,0),(w/6,2)],[0,1,2] if n>0 else [0,2,1])
    for i in range(5):
        for s in(-1,1):box('stone_v',(ax+s*(w/2+.45),3.4,az-d/2+2.4+i*4.8),(.9,6.8,.8),3,3)
    for i in range(4):
        for s in(-1,1):
            z=az-d/2+4.8+i*4.8;box('stone_v',(ax+s*(w/2+.03),4.6,z),(.12,4.4,1.7),3,4);P=[(ax+s*(w/2+.12),y,z+q) for y,q in((2.7,-.6),(2.7,.6),(5.6,.6),(6.6,0),(5.6,-.6))];addv('c_stain',P,[(s,0,0)]*5,[(p[2],p[1]) for p in P],[0,1,2,0,2,3,0,3,4] if s<0 else [0,2,1,0,3,2,0,4,3]);glow(ax+s*(w/2+1.6),4.5,z,(1,.45,.18) if i%2 else (.35,.45,1),26)
    tx,tz=ax,az+d/2+3.4;box('stone_v',(tx,11,tz),(7,22,7),3.2,2.6,'xzXYZ')
    for sx in(-1,1):
        for sz in(-1,1):box('stone_v',(tx+sx*3.4,11.6,tz+sz*3.4),(1.1,23.2,1.1),3,4);P=[(tx+sx*3.4+a*.6,23.2,tz+sz*3.4+b*.6) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(tx+sx*3.4,26,tz+sz*3.4)];addv('stone_v',P,[(0,.4,-.9),(.9,.4,0),(0,.4,.9),(-.9,.4,0),(0,1,0)],[(0,0)]*5,[0,4,1,1,4,2,2,4,3,3,4,0])
    cyl('roof_v',tx,tz,22,42,3.9,.05,8,4,2.4);[box('glass_dark',(tx+a*3.52,17,tz+b*3.52),(1.3+.0 if b else .06,4.4,.06 if b else 1.3),1) for a,b in((1,0),(-1,0),(0,1),(0,-1))];box('wood_v',(tx,1.7,tz+3.53),(2.2,3.4,.12),1.4);box('stone_v',(tx,3.6,tz+3.6),(3,.4,.3),3);glow(tx,3.2,tz+5.2,(1,.6,.3),70)
    for q in((ax-w/2-.5,ax+w/2+.5,az-d/2,az+d/2),(tx-4,tx+4,tz-4,tz+4)):RECT.append((*q,12));COL.append([q[0],q[1],-q[3],-q[2],99])
    for i in range(9):
        for j in range(8):
            x=x0+28+i*2.75+R.uniform(-.3,.3);z=z0+4+j*5.4+R.uniform(-.4,.4)
            if abs(z-cz)<2.2 or abs(x-cx)<1.2 or R.random()<.18 or x>x1-3:continue
            k=R.choices((0,1,2,3),(5,3,2,.7))[0];prop(f'grave{k}',x,z,R.uniform(-.12,.12),-.05,R.uniform(.9,1.2));h=.6 if k==2 else .3;COL.append([x-.42,x+.42,-z-(1 if k==2 else .15),-z+(1 if k==2 else .15),1.1 if k!=3 else 2.4])
    for i in range(12):
        x,z=R.uniform(x0+3,x1-3),R.uniform(z0+3,z1-3)
        if abs(x-ax)<9 and abs(z-az-2)<20 or abs(z-cz)<3 or abs(x-cx)<3:continue
        prop(R.choice(('tree1','tree2')),x,z,R.uniform(0,6),0,R.uniform(.9,1.45));COL.append([x-.22,x+.22,-z-.22,-z+.22,4])
    lampAt(cx+2,cz+2.4,200,(.55,.75,1));lampAt(x1-9,cz-2.4,150,(.55,.75,1))
def park(x0,x1,z0,z1):
    fences(x0+.4,x1-.4,z0+.4,z1-.4,True);cx,cz=(x0+x1)/2,(z0+z1)/2;COURT.append(('grass',x0,x1,z0,z1))
    for r,y0,y1 in((4.2,0,.5),(3.7,.5,.62),(.7,.5,1.9),(1.7,1.9,2.05),(.4,2.05,3.1)):cyl('stone_v',cx,cz,y0,y1,r,r*.96,24,2,3,True)
    prop('grave3',cx,cz,0,2.9,.8);COL.append([cx-3.6,cx+3.6,-cz-3.6,-cz+3.6,1.2]);COL.append([cx-4.2,cx+4.2,-cz-2,-cz+2,1.2]);COL.append([cx-2,cx+2,-cz-4.2,-cz+4.2,1.2])
    for i in range(22):
        x,z=R.uniform(x0+3,x1-3),R.uniform(z0+3,z1-3)
        if math.hypot(x-cx,z-cz)<8 or abs(z-cz)<3 or abs(x-cx)<3:continue
        prop(R.choice(('tree1','tree2')),x,z,R.uniform(0,6),0,R.uniform(1,1.6));COL.append([x-.24,x+.24,-z-.24,-z+.24,4])
    for a in range(4):q=a*math.pi/2+.78;prop('bench',cx+7*math.sin(q),cz+7*math.cos(q),q+math.pi);lampAt(cx+8.4*math.sin(q+.3),cz+8.4*math.cos(q+.3),260)
def gasworks(x0,x1,z0,z1):
    COURT.append(('court',x0,x1,z0,z1));block_=0
    building('factory',x0,x0+24,z0,z0+13,3,dict(N='front',S='front',W='front',E='front'));building('factory',x1-13,x1,z0,z1-16,4,dict(N='front',S='front',W='front',E='front'))
    for cx,cz,r,h in((x0+13,z1-15,9.5,15),):
        cyl('c_iron',cx,cz,0,h*.62,r,r,40,2.5,3,True);n=14
        for i in range(n):
            a=2*math.pi*i/n;x,z=cx+(r+1)*math.cos(a),cz+(r+1)*math.sin(a);beam('metal_v',(x,0,z),(x,h,z),.34);b=2*math.pi*(i+1)/n;q=(cx+(r+1)*math.cos(b),cz+(r+1)*math.sin(b))
            for y in(5,10,h):beam('metal_v',(x,y,z),(q[0],y,q[1]),.2)
            beam('metal_v',(x,5,z),(q[0],10,q[1]),.07);beam('metal_v',(q[0],5,q[1]),(x,10,z),.07)
        COL.append([cx-r*.75,cx+r*.75,-cz-r*.75,-cz+r*.75,99]);COL.append([cx-r-1,cx+r+1,-cz-r*.4,-cz+r*.4,99]);COL.append([cx-r*.4,cx+r*.4,-cz-r-1,-cz+r+1,99]);RECT.append((cx-r*.7,cx+r*.7,cz-r*.7,cz+r*.7,9))
    chimney(x0+29,z0+18,40);chimney(x1-19,z1-7,34);lampAt((x0+x1)/2,z0+21,330);lampAt(x1-20,z1-15,300);lampAt(x0+27,z1-4,300)
    for i in range(16):
        x,z=R.uniform(x0+25,x1-15),R.uniform(z0+22,z1-3);s=R.uniform(1,2.2);box('wood_v',(x,s*.4,z),(s,s*.8,s),1.1,3,'xzXYZ');COL.append([x-s/2,x+s/2,-z-s/2,-z+s/2,s*.8])
SMOKE=[]
def chimney(x,z,h):cyl('brickB_v',x,z,0,3,1.9,1.9,16,2,1.8);cyl('brickB_v',x,z,3,h,1.55,.95,16,4,1.8);cyl('stone_v',x,z,h,h+.8,1.15,1.15,16,2,3,True);COL.append([x-1.7,x+1.7,-z-1.7,-z+1.7,99]);SMOKE.append([x,h+1,z])
def tower(x0,x1,z0,z1):
    cx,cz=(x0+x1)/2,(z0+z1)/2;COURT.append(('plaza',x0,x1,z0,z1));cz-=6
    f=dict(N='front',S='front',W='front',E='front')
    for w,y,fl in((21,0,3),(15,12,7),(10.5,33.6,6),(6,51.6,3)):
        H=G+F*(fl-1)
        for (ox,oz),X,N in(((w/2,-w/2),(-1,0,0),(0,0,-1)),((-w/2,w/2),(1,0,0),(0,0,1)),((-w/2,-w/2),(0,0,1),(-1,0,0)),((w/2,w/2),(0,0,-1),(1,0,0))):facade('deco' if y else 'office',(cx+ox,y,cz+oz),X,N,w,fl,tint=.35,b0=0,back=bool(y))
        for sx in(-1,1):
            for sz in(-1,1):box('stone_v',(cx+sx*w/2,y+H/2+1,cz+sz*w/2),(1.5,H+3,1.5),3,4)
        box('stone_v',(cx,y+H+.3,cz),(w+1,.6,w+1),3,5);box('roof_v',(cx,y+H+.65,cz),(w-.5,.1,w-.5),2.4,5)
        for N,X in(((0,0,1),(1,0,0)),((0,0,-1),(-1,0,0)),((1,0,0),(0,0,-1)),((-1,0,0),(0,0,1))):
            if y:o=np.array([cx,y+H*.55,cz])+np.array(N)*(w/2);sign('mirror',o+np.array(N)*.2+np.array(X)*(w/2-1.0),X,N,1.6,9 if w>8 else 6,.10,0)
    cyl('metal_v',cx,cz,64,82,.9,.05,8,4);glow(cx,63,cz,(1,.3,.6),400);[glow(cx+a*13,9,cz+b*13,(1,.45,.5) if a else (1,.7,.35),110) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
    sign('eclipse',(cx,8.6,cz+10.5),(1,0,0),(0,0,1),6.4,5.4,.35,1,.2);RECT.append((cx-10.5,cx+10.5,cz-10.5,cz+10.5,30));COL.append([cx-11.2,cx+11.2,-cz-11.2,-cz+11.2,99])
    # the open ring in front of it
    rz=z1-8.5;box('stone_v',(cx,.3,rz),(13,.6,11),3,2);box('wood_v',(cx,.62,rz),(12,.06,10),2,2);COL.append([cx-6.5,cx+6.5,-rz-5.5,-rz+5.5,.62])
    for sx in(-1,1):
        for sz in(-1,1):lampAt(cx+sx*7.4,rz+sz*6.4,360,(1,.72,.45))
    for x in(x0+4,x1-4):
        for z in(z0+4,cz,z1-4):lampAt(x,z,300)
for rn,(z0,z1) in ROW.items():
    for (x0,x1),d in zip(XS,PLAN[rn]):
        if not d:continue
        if d=='CEM':cemetery(x0,x1,z0,z1)
        elif d=='PARK':park(x0,x1,z0,z1)
        elif d=='GAS':gasworks(x0,x1,z0,z1)
        elif d=='TOWER':tower(x0,x1,z0,z1)
        else:
            block(x0,x1,z0,z1,d)
            if d=='factory':chimney(x0+17,z0+17,R.uniform(30,42))
# behind the old square and alley
f4=lambda **k:k
for a,b,fc,D_ in((-52,46,'W',-50),(-52,46,'E',35)):
    q=lots(b-a)
    for u,v in zip(q,q[1:]):s,fl=R.choice(('shops','office','deco','tenement')),R.randint(5,7);x0,x1=(-50,-35) if fc=='W' else(35,50);building(s,x0,x1,a+u,a+v,fl,{fc:'front','N':'front' if u==0 else 'party','S':'party'})
for x0,x1,fc in((-50,-42,'W'),(42,50,'E')):building('office',x0,x1,46,60,6,{fc:'front','S':'front','N':'party',('E' if fc=='W' else 'W'):'party'})
for x0,x1 in((-35,-3.4),(.6,35)):
    q=lots(x1-x0)
    for u,v in zip(q,q[1:]):building(R.choice(('shops','tenement','shops')),x0+u,x0+v,-52,-42.6 if abs(x0+u)>17 or 1 else -43,R.randint(4,6),{'N':'front','E':'party','W':'party'})
# south of the clock tower yard
q=lots(84)
for u,v in zip(q,q[1:]):building(R.choice(('shops','deco','office')),-42+u,-42+v,145,152,5,{'S':'front','E':'party','W':'party'})
for x0,x1,s in((-50,-42,'warehouse'),(42,50,'shops')):building(s,x0,x1,134,152,5,{'N':'front','S':'front','W':'front' if x0<0 else 'party','E':'front' if x0>0 else 'party'})
# the rim that closes the map
def rim(a,b,z,fc):
    q=lots(b-a,14,24)
    for u,v in zip(q,q[1:]):building(R.choice(('tenement','factory','office','warehouse')),a+u,a+v,*( (z-8,z) if fc=='S' else (z,z+8)),R.randint(4,7),{fc:'front','E':'party','W':'party'})
def rimv(a,b,x,fc):
    q=lots(b-a,14,24)
    for u,v in zip(q,q[1:]):building(R.choice(('tenement','factory','office','warehouse')),*((x-8,x) if fc=='E' else (x,x+8)),a+u,a+v,R.randint(4,7),{fc:'front','N':'party','S':'party'})
for lo,hi in((-64,-52),(-124,-112),(-184,-172),(-2,10),(60,75),(110,134),(152,164),(208,220)):rimv(lo-2,hi+2,-240,'E');rimv(lo-2,hi+2,240,'W')
for lo,hi in((-190,-178),(-124,-112),(-62,-50),(-6,6),(50,62),(112,124),(178,190)):rim(lo-2,hi+2,-230,'S');rim(lo-2,hi+2,264,'N')
for x in(-240,240):s=1 if x>0 else -1;COL.append([min(x,x+s*8),max(x,x+s*8),-270,240,99])
COL.append([-250,250,230,240,99]);COL.append([-250,250,-275,-264,99])
# ---------------------------------------------------------------- streets
FL=[]
def ground(m,x0,x1,z0,z1,y=0.,uvs=2.4,sub=2.2):
    if x1-x0<.05 or z1-z0<.05:return
    grid(m,(x0,y,z1),(1,0,0),(0,0,-1),x1-x0,z1-z0,sub,sub,(x0+300,-z1+300),uvs)
XC=[-184,-118,-56,56,118,184];ZN=[-178,-118,-58];ZS=[158,214]
def kerb(x0,x1,z0,z1):box('granite_v',((x0+x1)/2,.03,(z0+z1)/2),(max(x1-x0,.26),.1,max(z1-z0,.26)),1.2,4,'xzXYZ')
def streetV(x,z0,z1):ground('sett',x-3.7,x+3.7,z0,z1);[(ground('pave',a,b,z0,z1,0,2.2),kerb(k,k,z0,z1)) for a,b,k in((x-6,x-3.7,x-3.7),(x+3.7,x+6,x+3.7))]
def streetH(z,x0,x1):ground('sett',x0,x1,z-3.7,z+3.7);[(ground('pave',x0,x1,a,b,0,2.2),kerb(x0,x1,k,k)) for a,b,k in((z-6,z-3.7,z-3.7),(z+3.7,z+6,z+3.7))]
XN=[-184,-118,-56,0,56,118,184]
def lampsV(x,z0,z1,d=17):
    n=max(1,round((z1-z0)/d))
    for i in range(n):z=z0+(i+.5)*(z1-z0)/n;lampAt(x+(3.95 if i%2 else -3.95),z)
def lampsH(z,x0,x1,d=17):
    n=max(1,round((x1-x0)/d))
    for i in range(n):x=x0+(i+.5)*(x1-x0)/n;lampAt(x,z+(3.95 if i%2 else -3.95))
# vertical runs between crossings
def runV(x,zs):
    for a,b in zs:streetV(x,a,b);lampsV(x,a+1,b-1)
for x in XN:runV(x,[(-230,-184),(-172,-124),(-112,-64)]+([(-52,-2),(10,60)] if x in(-184,-118,118,184) else [(-52,60)] if x else [])+[(164,208),(220,264)])
for x in(-184,-118,-56,56,118,184):runV(x,[(134,152)])
ends=[-240]+[v for x in XN for v in(x-6,x+6)]+[240]
for z in ZN+ZS:
    for x in XN:ground('sett',x-6,x+6,z-6,z+6)
    for a,b in zip(ends[::2],ends[1::2]):streetH(z,a,b);lampsH(z,a+1,b-1)
for a,b in((-240,-190),(-178,-124),(-112,-62),(62,112),(124,178),(190,240)):streetH(4,a,b);lampsH(4,a+1,b-1)
for x in(-184,-118,-56,56,118,184):ground('sett',x-6,x+6,-2,10) if abs(x)!=56 else None
# embankment and quays beyond the old stretch
for a,b in((-240,-42),(42,240)):
    ground('pave',a,b,60,64,0,2.2);ground('sett',a,b,64,71);ground('pave',a,b,71,75,0,2.2);kerb(a,b,64,64);kerb(a,b,71,71);ground('sett' if a>0 else 'ground',a,b,110,134)
    cuts=[c for c in(-56,56) if a<c<b];
    for zz,sg in((74.75,1),(110.3,-1)):
        s=a
        for c in cuts+[b]:
            e=c-5.2 if c in cuts else c
            if e>s:
                if sg>0:box('stone_v',((s+e)/2,.55,zz),(e-s,1.1,.42),3,3);box('stone_v',((s+e)/2,1.12,zz),(e-s,.14,.6),3,4)
                else:box('stone_v',((s+e)/2,.13,zz),(e-s,.28,.6),3,4)
                COL.append([s,e,-zz-.4,-zz+.4,2.2])
            s=c+5.2
    grid('stone_v',(b,-5.2,75),(-1,0,0),Y,b-a,5.2,4,2.6,(0,0),3.2) if 0 else grid('stone_v',(a,-5.2,75),(1,0,0),Y,b-a,5.2,4,2.6,(0,0),3.2);grid('stone_v',(b,-5.2,110),(-1,0,0),Y,b-a,5.2,4,2.6,(0,0),3.2)
    n=round((b-a)/18)
    for i in range(n):
        x=a+(i+.5)*(b-a)/n
        if min(abs(x-c) for c in(-118,-56,56,118))<6:continue
        lampAt(x,73.6,680);lampAt(x+7,62.2,600) if min(abs(x+7-c) for c in(-184,-118,-56,56,118,184))>6 else None;lampAt(x,112.6,680);lampAt(x+8,131.5,520)
        for k in range(3):prop('bollard',x-6+k*4,111.2)
for x in(-184,-118,-56,56,118,184):lampAt(x-5,61.5,300)
# road bridges at x=-56 and 56, iron arches; the railway crosses at -118 and 118
for x in(-56,56):
    ground('sett',x-3.2,x+3.2,75,110);ground('pave',x-4.8,x-3.2,75,110,0,2.2);ground('pave',x+3.2,x+4.8,75,110,0,2.2);box('metal_v',(x,-.45,92.5),(9.8,.8,35),1.5,4,'xyX')
    for s in(-1,1):
        xx=x+s*4.95;box('metal_v',(xx,1.1,92.5),(.14,.12,35),1,4);COL.append([xx-.2,xx+.2,-110.3,-74.7,2.2])
        for i in range(36):beam('metal_v',(xx,0,75+i),(xx,1.1,75+i),.06)
        P=[(xx,-4.2+8.6*math.sin(math.pi*t/18),75+35*t/18) for t in range(19)]
        for a,b in zip(P,P[1:]):beam('metal_v',a,b,.42,.6)
        for a in P[3:-3]:
            if a[1]>1:beam('metal_v',(xx,1,a[2]),a,.12)
        for z in(80,105):lampAt(xx-s*.45,z,300,y=0)
    for z in(86.6,98.3):box('stone_v',(x,-2.6,z),(11.6,4.2,2),3,3)
# ---------------------------------------------------------------- the railway
TY=6.6;RX,RZ0,RZ1,RC=118.,-118.,158.,15.
def track():
    P=[];st=2.
    def ln(a,b):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,round(L/st));[P.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)) for i in range(n)]
    def arc(cx,cz,a0,a1):n=12;[P.append((cx+RC*math.cos(a0+(a1-a0)*i/n),cz+RC*math.sin(a0+(a1-a0)*i/n))) for i in range(n)]
    h=math.pi/2;ln((-RX+RC,RZ0),(RX-RC,RZ0));arc(RX-RC,RZ0+RC,-h,0);ln((RX,RZ0+RC),(RX,RZ1-RC));arc(RX-RC,RZ1-RC,0,h);ln((RX-RC,RZ1),(-RX+RC,RZ1));arc(-RX+RC,RZ1-RC,h,2*h);ln((-RX,RZ1-RC),(-RX,RZ0+RC));arc(-RX+RC,RZ0+RC,2*h,3*h);return P
TR=track();acc_=0
for i in range(len(TR)):
    a=np.array(TR[i]);b=np.array(TR[(i+1)%len(TR)]);d=b-a;L=np.linalg.norm(d);d/=L;n=np.array([-d[1],d[0]]);A3=lambda p,y:(p[0],y,p[1])
    for s in(-1,1):
        beam('metal_v',A3(a+n*s*2.35,TY-.55),A3(b+n*s*2.35,TY-.55),.18,1.1);beam('c_rail',A3(a+n*s*.72,TY+.10),A3(b+n*s*.72,TY+.10),.08,.12);beam('metal_v',A3(a+n*s*2.45,TY+1.0),A3(b+n*s*2.45,TY+1.0),.06)
    for k in range(2):c=a+d*L*(k+.5)/2;beam('wood_v',A3(c-n*2.4,TY-.02),A3(c+n*2.4,TY-.02),.26,.14)
    beam('metal_v',A3(a+n*2.45,TY),A3(a+n*2.45,TY+1.),.05);beam('metal_v',A3(a-n*2.45,TY),A3(a-n*2.45,TY+1.),.05)
    acc_+=L;river=75<a[1]<110
    if acc_>=12 and not river:
        acc_=0;cr=any(abs(a[0]-x)<7 for x in XN) and any(abs(a[1]-z)<7 for z in ZN+ZS+[4]) and abs(d[0]*d[1])<.01 and (abs(a[0]) != RX or any(abs(a[1]-z)<7 for z in ZN+ZS+[4])) and (abs(a[1]) not in(118,158) or any(abs(a[0]-x)<7 for x in XN))
        off=5.2 if cr else 3.1
        beam('metal_v',A3(a-n*(off+.3),TY-1.35),A3(a+n*(off+.3),TY-1.35),.34,.5)
        for s in(-1,1):
            p=a+n*s*off;beam('metal_v',A3(p,0),A3(p,TY-1.1),.36);box('granite_v',(p[0],.2,p[1]),(.7,.4,.7),1.2);COL.append([p[0]-.28,p[0]+.28,-p[1]-.28,-p[1]+.28,TY])
            q=p-n*s*1.2;beam('metal_v',A3(p,TY-2.6),A3(q,TY-1.4),.14)
for x in(-118,118):
    for z in(75.5,86.6,98.3,109.5):box('stone_v',(x,-.2,z),(7.4,10,1.8),3,3)
STA=[]
def station(n,x,z,ax):
    """ax 0: track runs along x"""
    L=46;W=3.6;off=2.75+W/2;PY=TY+.95;sg=1;U=np.array([1,0]) if ax==0 else np.array([0,1]);V_=np.array([0,1]) if ax==0 else np.array([1,0]);V_=V_*(1 if (z>0 if ax==0 else x>0) else -1)*-1;c=np.array([x,z],float)+V_*off;S3=lambda a,h,b:(abs(U[0])*a+abs(V_[0])*b,h,abs(U[1])*a+abs(V_[1])*b)
    box('wood_v',(c[0],PY-.12,c[1]),S3(L,.24,W),2,3);box('stone_v',(c[0]-V_[0]*(W/2-.12),PY+.01,c[1]-V_[1]*(W/2-.12)),S3(L,.05,.24),3,3)
    e=c+V_*(W/2-.05);
    for a in np.arange(-L/2,L/2+.1,5.75):
        p=c+U*a;q=e+U*a;beam('metal_v',(q[0],0,q[1]),(q[0],PY+3.2,q[1]),.24);beam('metal_v',(q[0],PY+3.1,q[1]),(q[0]-V_[0]*3.4,PY+3.5,q[1]-V_[1]*3.4),.12);beam('metal_v',(q[0],0,q[1]),(q[0]-V_[0]*2.6,TY-.8,q[1]-V_[1]*2.6),.14);COL.append([q[0]-.16,q[0]+.16,-q[1]-.16,-q[1]+.16,PY+3])
    r=c-V_*.1;box('roof_v',(r[0],PY+3.55,r[1]),S3(L+1,.12,W+.6),2.4,4);
    for h in(.55,1.1):box('metal_v',(e[0],PY+h,e[1]),S3(L,.05,.05),1,9)
    for s in(-1,1):q=c+U*s*L/2;box('metal_v',(q[0],PY+.6,q[1]),S3(.08,1.1,W),1,4)
    for a in(-16,-5.5,5.5,16):
        p=c+U*a;LG.append(dict(p=[p[0],PY+3.1,p[1]],c=[1,.74,.45],P=150,t='S'));box('lampS',(p[0],PY+3.3,p[1]),(.3,.16,.3),1,9);b=c+U*(a+3)+V_*(W/2-.55);prop('bench',b[0],b[1],math.atan2(-V_[0],-V_[1]),PY)
    q=c+V_*(W/2+.02);Nn=(-V_[0],0,-V_[1]);Xx=np.cross([0,1,0],Nn);sign('station',(q[0],PY+2.55,q[1]),Xx,Nn,3.6,.84,.07,0)
    # stair down to the pavement
    top=c+U*(L/2-3)+V_*(W/2);n=22;foot=None
    for i in range(n):
        t=i/(n-1);p=top+V_*.75-U*(t*8.5);box('metal_v',(p[0],PY*(1-t)-.05,p[1]),S3(.42,.06,1.2),1,9)
    a0=top+V_*.15;b0=a0-U*8.5;a1=top+V_*1.35;b1=a1-U*8.5
    for a,b in((a0,b0),(a1,b1)):beam('metal_v',(a[0],PY-.2,a[1]),(b[0],0,b[1]),.10,.3);beam('metal_v',(a[0],PY+.9,a[1]),(b[0],1.0,b[1]),.06)
    ft=top+V_*.75-U*9.6;up=top-V_*1.6;mn=np.minimum(a0,b1)-.1;mx=np.maximum(a0,b1)+.1
    # bounds that keep people on the platform, at platform height only
    lo=c-U*L/2-V_*W/2;hi=c+U*L/2+V_*W/2;x0,x1=sorted((lo[0],hi[0]));z0,z1=sorted((lo[1],hi[1]));T=PY+3;B=PY-.4;t=6
    for q_ in([x0-t,x0+.1,z0-t,z1+t],[x1-.1,x1+t,z0-t,z1+t],[x0-t,x1+t,z0-t,z0+.1],[x0-t,x1+t,z1-.1,z1+t]):COL.append([q_[0],q_[1],-q_[3],-q_[2],T,B+.5])
    STA.append(dict(n=n_,x=x,z=z,ax=ax,py=PY,foot=[float(ft[0]),float(ft[1])],up=[float(up[0]),float(up[1])],c=c.tolist(),v=V_.tolist(),u=U.tolist())) if 0 else STA.append(dict(x=x,z=z,ax=ax,py=PY,foot=[float(ft[0]),float(ft[1])],up=[float(up[0]),float(up[1])],c=c.tolist(),v=V_.tolist(),u=U.tolist()))
station(0,0,-118,0);station(1,118,4,1);station(2,0,158,0);station(3,-118,4,1)
# ---------------------------------------------------------------- signs, cars, street life
def front(x,z,N,y,n,w,h,mode=0,ph=0):X=np.cross([0,1,0],N);sign(n,(x,y,z),X,N,w,h,.14,mode,ph);c=NCOL.get(n);glow(x+N[0]*1.4,y,z+N[2]*1.4,c,min(230,w*h*11)) if c else None
def bladeS(x,z,N,y,n,w,h,mode=0,ph=0):X=np.cross([0,1,0],N);o=np.array([x,y,z])+np.array(N)*(w/2+.35);sign(n,o,N,-X,w,h,.09,mode,ph,True);c=NCOL.get(n);glow(o[0],y,o[2],c,170) if c else None
KS=['hotel','echo','gin','sight','shadow','mirror','bar','thread']
SZ=dict(hotel=(1.6,8),mirror=(1.6,8.2),echo=(4.8,3.6),gin=(6,2.1),sight=(4,4),shadow=(4.8,2.8),bar=(3,.9),thread=(4.6,1.06))
def dress(x,z,N,p):
    if R.random()>p:return
    n=R.choice(KS);w,h=SZ[n]
    if n in('hotel','mirror'):bladeS(x,z,N,10.6,n,w,h,R.choice((0,0,2)),R.random())
    elif n in('bar','thread'):front(x,z,N,3.55,n,w,h,R.choice((0,2)),R.random())
    else:front(x,z,N,R.choice((8.6,9.6)),n,w,h,R.choice((0,0,3,2)),R.random())
nz=dict(shops=.8,deco=.75,office=.35,tenement=.18,slum=.06,stucco=.05,factory=.05,warehouse=.12)
for rn,(z0,z1) in ROW.items():
    for (x0,x1),d in zip(XS,PLAN[rn]):
        if d not in nz:continue
        for t in(.2,.5-.18,.68,.85):dress(x0+(x1-x0)*t,z0,(0,0,-1),nz[d]);dress(x0+(x1-x0)*t,z1,(0,0,1),nz[d])
        if z1-z0>30:
            for t in(.25,.75):dress(x0,z0+(z1-z0)*t,(-1,0,0),nz[d]);dress(x1,z0+(z1-z0)*t,(1,0,0),nz[d])
for z in range(-44,44,14):dress(-50,z,(-1,0,0),.7);dress(50,z,(1,0,0),.7)
for x in(-28,-14,12,26):dress(x,-52,(0,0,-1),.8);dress(x,152,(0,0,1),.8)
CARS=['#0a0c0b','#101613','#2a0a0d','#0b1424','#3a2c14','#0f1f18','#241c1a']
def park_(x,z,rot,busy=.5):
    k=R.choices(('car','taxi','van'),(6,2,1.4))[0];prop(k,x,z,rot,0,1,'#050505' if k=='taxi' else R.choice(CARS));w,d=(.95,2.3) if abs(math.sin(rot))<.5 else (2.3,.95);COL.append([x-w,x+w,-z-d,-z+d,1.75])
for x in XN:
    for z in np.arange(-226,262,9.5):
        if any(abs(z-q)<11 for q in ZN+ZS+[4]) or 52<z<156 or (x==0 and -66<z<156) or R.random()>.27:continue
        s=R.choice((-1,1));park_(x+s*2.55,z,0 if s<0 else math.pi)
for z in ZN+ZS+[4]:
    for x in np.arange(-234,236,9.5):
        if any(abs(x-q)<11 for q in XN) or (z==4 and abs(x)<64) or R.random()>.27:continue
        s=R.choice((-1,1));park_(x,z+s*2.55,math.pi/2 if s<0 else -math.pi/2)
for x in np.arange(-230,236,13):
    if abs(x)>46 and all(abs(x-c)>9 for c in(-184,-118,-56,56,118,184)) and R.random()<.4:park_(x,65.4,math.pi/2)
# the old square gets the same cars
for x,z,r in((-16.9,26.5,0),(16.8,19.5,math.pi),(2.4,50,.07)):prop('car',x,z,r,0,1,R.choice(CARS))
for x,z,r in((24,68.8,math.pi/2),(-17,66.2,-math.pi/2)):prop('taxi',x,z,r,0,1,'#050505')
prop('van',33,118,0,0,1,'#1d2b1f')
def small(k,x,z,rot=0,w=.3,h=1.5,col=None):prop(k,x,z,rot,0,1,col);COL.append([x-w,x+w,-z-w,-z+w,h])
for x,z,r in((-20.6,10.5,math.pi/2),(20.4,14.5,-math.pi/2)):small('phone',x,z,r,.48,2.5);glow(x,1.7,z,(1,.8,.5),14)
small('post',-20.6,12.6,math.pi/2,.27);small('poster',10.5,36.2,0,.5,3);small('poster',-7.8,8.8,1,.5,3);small('cart',7.6,8.6,.4,.7,1.1)
for z in(16,26):prop('bench',-20.9,z,math.pi/2)
for x in XN:
    for z in ZN+ZS:
        for sx,sz in((-1,-1),(1,1),(1,-1),(-1,1)):
            k=R.random();px,pz=x+sx*7.6,z+sz*4.9
            if k<.22:small('phone',px,pz,0 if sz>0 else math.pi,.48,2.5);glow(px,1.7,pz,(1,.8,.5),14)
            elif k<.42:small('post',px,pz,0,.27)
            elif k<.58:small('poster',px,pz,k*20,.5,3)
            elif k<.8:small('hydrant',px,pz-sz*.6,0,.12,.6)
STEAM=[[float(x+R.uniform(-2,2)),.05,float(z+R.uniform(-2,2))] for x in XN for z in ZN+ZS+[4] if R.random()<.6]+[[-9,.05,13],[8,.05,28],[1.5,.05,46]]
# courts, passages, grass
for k,x0,x1,z0,z1 in COURT:
    if k=='grass':
        ground('c_grass',x0,x1,z0,z1,0,2.4,2.4);cx,cz=(x0+x1)/2,(z0+z1)/2;ground('ground',x0,x1,cz-1.3,cz+1.3,.02);ground('ground',cx-1.3,cx+1.3,z0,z1,.02)
    else:ground('pave' if k=='plaza' else 'ground',x0,x1,z0,z1,0,2.6)
# ---------------------------------------------------------------- light every vertex from the street lamps, with buildings in the way
Lp=np.array([l['p'] for l in LG]);Lc=np.array([np.array(l['c'])*l['P'] for l in LG])/(4*math.pi**2);RA=np.array(RECT)
def light(p,n):
    E=np.zeros((len(p),3));RR=44.
    cell={};key=np.floor(p[:,[0,2]]/22).astype(int);o=np.lexsort((key[:,1],key[:,0]));ks,st=np.unique(key[o],axis=0,return_index=True);st=np.r_[st,len(o)]
    for q,(kx,kz) in enumerate(ks):
        ix=o[st[q]:st[q+1]];P=p[ix];N=n[ix];lo=P.min(0);hi=P.max(0);d=np.maximum(np.maximum(lo[[0,2]]-Lp[:,[0,2]],Lp[:,[0,2]]-hi[[0,2]]),0);L=np.where(np.hypot(d[:,0],d[:,1])<RR)[0]
        if len(L)==0:continue
        B=RA[(RA[:,1]>lo[0]-RR)&(RA[:,0]<hi[0]+RR)&(RA[:,3]>lo[2]-RR)&(RA[:,2]<hi[2]+RR)]
        for l in L:
            D=Lp[l]-(P+N*.12);r2=np.maximum((D**2).sum(1),.35);c=(D*N).sum(1)/np.sqrt(r2);g=(c>0)&(r2<RR*RR)
            if not g.any():continue
            gi=np.where(g)[0];S0=(P+N*.12)[gi];DD=D[gi];vis=np.ones(len(gi),bool)
            for b in B:
                with np.errstate(divide='ignore',invalid='ignore'):
                    tx0=(b[0]+.05-S0[:,0])/DD[:,0];tx1=(b[1]-.05-S0[:,0])/DD[:,0];tz0=(b[2]+.05-S0[:,2])/DD[:,2];tz1=(b[3]-.05-S0[:,2])/DD[:,2]
                a=np.maximum(np.fmax(np.fmin(tx0,tx1),0),np.fmin(tz0,tz1));e=np.minimum(np.fmin(np.fmax(tx0,tx1),1),np.fmax(tz0,tz1));hit=(a<e)&(S0[:,1]+DD[:,1]*a<b[4])
                vis&=~hit
            E[ix[gi[vis]]]+=Lc[l]*(c[gi[vis]]/r2[gi[vis]])[:,None]
    # sky, a little light thrown back by wet stone, darker close to the ground between walls
    up=.5+.5*n[:,1:2];h=np.clip(p[:,1:2]/16,0,1);return E*1.05+np.array([.024,.019,.052])*(.35+.65*up)*(.45+.75*h)+np.array([.020,.013,.007])*(1-h)
LMAX=1.6;enc=lambda a:np.sqrt(np.clip(a/LMAX,0,1))
if __name__=='__main__':
    import os,time;t=time.time();names=[]
    for k in sorted(sect):
        G_=sect[k];buf=bytearray();H=[];tr=0
        def w(x):
            while len(buf)%4:buf.append(0)
            o=len(buf);buf.extend(x.tobytes());return o
        for m,g in G_.items():
            p,n,uv,i,a=[np.concatenate(g[q]) for q in('p','n','uv','i','a')]
            if m=='neon':md=np.floor(a);col=np.c_[md/8*255,(a-md)*255,np.zeros((len(p),2))]
            elif m=='lampS' or m=='c_stain':col=np.c_[np.full((len(p),3),200.),a*255]
            else:col=np.c_[enc(light(p,n))*255,a*255]
            mn=p.min(0);sz=np.maximum(p.max(0)-mn,1e-6);uv=uv-np.floor(uv.min(0));fl=int(uv.max()>3 or m=='neon' or m.startswith('f_'))
            H.append(dict(m=m,k='vc',n=len(p),c=len(i),min=mn.tolist(),size=sz.tolist(),p=w(np.c_[np.round((p-mn)/sz*65535),np.zeros(len(p))].astype(np.uint16)),nr=w(np.c_[np.round(n*127),np.zeros(len(p))].astype(np.int8)),uv=w(uv.astype(np.float32 if fl else np.float16)),f=fl,x=w(np.round(col).clip(0,255).astype(np.uint8)),i=w(i.astype(np.uint32))));tr+=len(i)//3
        h=json.dumps(dict(meshes=H,lights=[],col=[],walls=[],fog=[.0125,.0112,.034,.0135,.0020],lmax=LMAX)).encode();h+=b' '*(-len(h)%4);nm=f'c{k[0]}{k[1]}';names.append(nm);open(f'site/{nm}.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+bytes(buf),6));print(nm,'tris',tr,round(time.time()-t),'s',os.path.getsize(f'site/{nm}.bin')//1024,'KB',flush=True)
    # props: light at their feet and at head height
    P=np.array([[q[1],q[2]+1.2,q[3]] for q in INST]);e=sum(light(P,np.repeat(np.array([d],float),len(P),0)) for d in((0,1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)))/3.2
    kinds=sorted({q[0] for q in INST});hx=lambda c:[int(c[i:i+2],16)/255 for i in(1,3,5)] if c else None
    inst={k:[] for k in kinds}
    for q,l in zip(INST,e):inst[q[0]].append([round(float(v),3) for v in(q[1],q[2],q[3],q[4],q[5],*np.minimum(l,1.2),*(hx(q[6]) or (0,0,0)))])
    lin=[]
    for x in XN:
        for z in list(range(-215,-60,30))+([-35,-10,20,45] if x else [])+[175,195,235]:lin.append([x,z,x-6,z-45,x+6,z+45])
    for z in ZN+ZS+[4]:
        for x in range(-225,240,30):
            if z==4 and abs(x)<56:continue
            lin.append([x,z,x-45,z-6,x+45,z+6])
    for x in list(range(-225,-45,30))+list(range(55,240,30)):lin+=[[x,68,x-45,60,x+45,112],[x,121,x-45,74,x+45,134]]
    json.dump(dict(sectors=names,col=[[round(float(v),2) for v in c] for c in COL],lights=[dict(p=[round(float(v),2) for v in l['p']],c=l['c'],P=round(l['P']),t=l['t']) for l in LG],inst=inst,probes=lin,sta=STA,track=[[round(a,2),round(b,2)] for a,b in TR],ty=TY,smoke=SMOKE,steam=STEAM,rect=[[round(v,1) for v in r] for r in RECT]),open('site/city.json','w'),separators=(',',':'))
    print('lamps',len(LG),'col',len(COL),'inst',{k:len(v) for k,v in inst.items()},os.path.getsize('site/city.json')//1024,'KB',round(time.time()-t),'s')
