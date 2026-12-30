# Embankment s -75..-60, river to -110, south bank with harbour to -134
FOGZ=[.0085,.0105,.036];FOGD=.016;AIRK=.0016;SKY=((.30,.30,1.),.27);W=-4.5
floor('pave',-42,42,-64,-60,0,22);floor('sett',-42,42,-71,-64,0,22);floor('pave',-42,42,-75,-71,0,22)
floor('sett',-3.4,3.4,-110,-75,0,24);floor('pave',-5.2,-3.4,-110,-75,0,24);floor('pave',3.4,5.2,-110,-75,0,24)
floor('pave',-12,12,-134,-110,0,22);floor('ground',-42,-12,-134,-110,0,22);floor('sett',12,42,-134,-110,0,22)
floor('water',-120,120,-110,-75,W,3)
K=lambda c,z:box('granite_v',c,z,1.2)
for x0,x1 in((-42,42),):
    K((0,.03,64),(84,.09,.28));K((0,.03,71),(84,.09,.28))
for sx in(-1,1):K((sx*3.4,.05,92.5),(.26,.13,35))
# river walls
chart('stone',[-60,W-1,75],[1,0,0],Y,120,4.55,7,(),(0,0)) if False else None
def quay(O,phi,L):
    o,X,N,R=frame(O,phi);chart('stone',o-X*L+Y*(W-.6),X,Y,L,-W+.6,8,(),(O[0]+90,0));box('stone_v',o-X*L/2+N*.12+Y*-.18,np.abs(X)*L+np.abs(N)*.5+Y*.36,3)
    for k in range(int(L//10)):box('stone_v',o-X*(5+k*10)+N*.2+Y*(W/2),np.abs(X)*.7+np.abs(N)*.5+Y*(-W),3)
quay((42,-75),0,84);quay((-42,-110),180,84)
# north parapet with lamps, open at the bridge
for x0,x1 in((-42,-5.4),(5.4,42)):
    box('stone_v',((x0+x1)/2,.5,75-.25),(x1-x0,1,.4),3);box('stone_v',((x0+x1)/2,1.05,75-.25),(x1-x0,.14,.56),3);COL.append([x0,x1,-75.2,-74.4,2.2])
for x in(-37,-26,-15,15,26,37):
    box('stone_v',(x,.75,74.75),(.9,1.5,.75),3);lamp('street_lamp_01',(x,1.4,-74.75),0,(0,3.27,0),(1,.62,.30),340,'S',.85)
for x in(-31,31,-20,20):lamp('street_lamp_01',(x,0,-63.2),0,(0,3.27,0),(1,.62,.30),380,'S',1.05);COL.append([x-.18,x+.18,-63.38,-63.02,4])
# ---- the bridge: three stone arches
o_=lambda x:x
SP=35/3
for sx in(-1,1):
    for k in range(3):
        n=14;t=np.linspace(0,1,n+1);z0=75+k*SP;zz=z0+.9+(SP-1.8)*t;yy=W+.2+(3.55)*np.sqrt(np.clip(1-(2*t-1)**2,0,1));P=[];I=[]
        for z,y in zip(zz,yy):P+=[[sx*5.35,y,z],[sx*5.35,.1,z]]
        for i in range(n):q=i*2;I+=[q,q+1,q+3,q,q+3,q+2]
        P=np.array(P);addv('stone_v',P,np.repeat([[sx,0.,0]],len(P),0),P[:,[2,1]]/3,np.array(I if sx<0 else I[::-1]))
        if sx>0:
            P=[];I=[]
            for z,y in zip(zz,yy):P+=[[-5.35,y,z],[5.35,y,z]]
            for i in range(n):q=i*2;I+=[q,q+1,q+3,q,q+3,q+2]
            P=np.array(P);addv('stone_v',P,np.repeat([[0,-1.,0]],len(P),0),P[:,[0,2]]/3,np.array(I))
    for k in range(4):z=75+k*SP;box('stone_v',(sx*5.3,W/2,z),(1.1,-W,1.8),3);box('stone_v',(sx*5.55,.75,z),(1.0,1.6,1.5),3)
    box('stone_v',(sx*5.35,-.05,92.5),(.5,.35,35),3);box('stone_v',(sx*5.3,.52,92.5),(.34,.95,35),3);box('stone_v',(sx*5.3,1.06,92.5),(.5,.14,35),3);COL.append([sx*5.3-.35,sx*5.3+.35,-110.6,-74.5,2.2])
    for z in(75+SP,75+2*SP,75.4,109.6):lamp('street_lamp_01',(sx*5.55,1.5,-z),90,(0,3.27,0),(1,.62,.30),310,'S',.8)
# ---- north embankment fronts, either side of the avenue
r1=grand((-6,-60),0,12,5,S1((0,'win2'),(1,'door'),(3,'win3'),(4,'win3'),(6,'win1'),(7,'door'),(9,'win4'),(10,'win4')))
r2=grand((42,-60),0,12,6,S1((1,'win4'),(2,'win4'),(4,'door'),(5,'win2'),(7,'win1'),(8,'win1'),(10,'door'),(11,'win3')))
r3=grand((-42,-60),90,5,5,S1((1,'win2'),(3,'shutter')),setback=False);r4=grand((42,-75),-90,5,5,S1((1,'door'),(3,'win3')),setback=False)
flat('bar',r1,-5,3.62,3.2,.95,.32);flat('echo',r1,-14.8,8.6,5.4,4,.4,3,.3);blade('mirror',r1,-26,10,1.7,9.2);flat('gin',r2,-9,9.4,7.2,2.5,.4,0);blade('hotel',r2,-21,11,1.75,9,2,.4);flat('shadow',r2,-29,8.6,5.6,3.3,.4)
# ---- south bank: warehouses west, terrace east, tower yard between
h1=wall((-42,-134),180,30,'brickA',4,{1:'shutter',3:'shutter',5:'plaindoor',7:'shutter',8:'window'},lit={(2,2),(6,1),(8,2)},types=('double','small'))
h2=wall((-42,-110),90,24,'brickB',4,{1:'shutter',3:'plaindoor',5:'shutter'},lit={(2,1),(4,3)},types=('double','small'))
h3=grand((-12,-134),180,8,5,S1((1,'win1'),(3,'door'),(4,'door'),(6,'win2')));h4=grand((12,-134),180,10,5,S1((0,'win3'),(2,'door'),(3,'win1'),(5,'win4'),(6,'win4'),(8,'door')));h5=grand((42,-134),-90,8,5,S1((1,'win2'),(4,'door'),(6,'win1')),setback=False)
def roofq(x0,x1,s0,s1,h):addv('roof',np.array([[x0,h,-s0],[x1,h,-s0],[x1,h,-s1],[x0,h,-s1]],float),np.repeat(Y[None],4,0),np.zeros((4,2)),np.array([0,1,2,0,2,3]))
roofq(-52,-12,-144,-134,12.2);roofq(-52,-42,-134,-110,12.2)
flat('thread',h4,-15,3.62,5.2,1.2,.32);flat('sight',h4,-24,9,4.2,4.2,.4,3,.5)
o,X,N=h1[0:3] if isinstance(h1,tuple) else (None,)*3
fo,fX,fN,_=frame((-42,-134),180);HW=(fo,fX,fN)
sign('harbour',fo-fX*13.5+Y*7.35,fX,fN,11,1.6,.35,True,2,.3)
# quay edge: kerb, bollards, ladders
for x0,x1 in((-42,-5.4),(5.4,42)):box('stone_v',((x0+x1)/2,.12,110.3),(x1-x0,.26,.6),3);COL.append([x0,x1,-110.5,-109.4,2.2])
for x in range(-39,-8,5):box('metal_v',(x,.4,110.9),(.34,.6,.34),1);box('metal_v',(x,.74,110.9),(.5,.14,.5),1)
for x in(-36,-24,-13,14,26,37):lamp('street_lamp_01',(x,0,-112.6),0,(0,3.27,0),(1,.62,.30),380,'S',1.05);COL.append([x-.18,x+.18,-112.78,-112.42,4])
for x in(-8.5,8.5):lamp('street_lamp_01',(x,0,-114),0,(0,3.27,0),(1,.62,.30),380,'S',1.05);COL.append([x-.18,x+.18,-114.18,-113.82,4])
# ---- ships and boats
put('dutch_ship_medium',None,(-27,W+.1,-104.6),4,1.05)
def barge(x,s,phi,L=13,k=2):
    R=rotY(phi);c=np.array([x,W,-s]);X,Zz=R[:,0],R[:,2]
    def bx(m,p,z):
        if phi%180==0:box(m,c+X*p[0]+Y*p[1]+Zz*p[2],z,2)
    bx('metal_v',(0,.35,0),(L,1.3,3.6));bx('wood_v',(0,1.02,0),(L-.4,.06,3.3));bx('metal_v',(L/2+.5,.5,0),(1,1,2.2));bx('metal_v',(0,1.12,1.75),(L,.22,.1));bx('metal_v',(0,1.12,-1.75),(L,.22,.1))
    bx('wood_v',(-L*.3,1.95,0),(3,1.8,2.4));bx('metal_v',(-L*.3,2.9,0),(3.4,.12,2.8));bx('metal_v',(-L*.3+.9,3.7,0),(.42,1.6,.42));bx('wood_v',(L*.18,1.5,0),(L*.4,.9,2.4))
    for sg in(1,-1):tube(c+X*(-L*.3)+Y*2.15,X*sg,Zz*sg,1.5,.55,1.215,1)
    tube(c+X*(-L*.3)+Y*3.15,X,Zz,.22,.22,.12,k);tube(c+X*(-L*.3)+Y*3.15,-X,-Zz,.22,.22,.12,k);return c
barge(18,-79.5,0,13,2);barge(33,-106.5,180,14,5);barge(-14.5,-80,180,11,2);barge(60,-95,0,15,2);barge(-62,-88,0,15,5)
for x,s_ in((14,-93),(-19,-90),(-44,-97)):put('ocean_buoy',None,(x,W+.35,s_),0,1.1);c=np.array([x,W+2.55,-s_]);[tube(c,a,n,.2,.24,.1,2) for a,n in(((1,0,0),(0,0,1)),((-1,0,0),(0,0,-1)))]
# ---- dockside crane, built from lattice boxes
def beam(a,b_,w,m='metal_v'):
    a,b_=np.array(a,float),np.array(b_,float);d=b_-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u)
    for n,t in((u,v),(-u,-v),(v,-u),(-v,u)):
        k=max(2,int(L/2.5));P=[];I=[]
        for i in range(k+1):p=a+d*L*i/k+n*w/2;P+=[p-t*w/2,p+t*w/2]
        for i in range(k):q=i*2;I+=[q,q+2,q+3,q,q+3,q+1]
        P=np.array(P);nn=np.repeat(n[None],len(P),0);T=np.array(I).reshape(-1,3);g=np.cross(P[T[0,1]]-P[T[0,0]],P[T[0,2]]-P[T[0,0]]);addv(m,P,nn,np.zeros((len(P),2)),np.array(I if g@n>0 else I[::-1]))
def crane(x,s):
    z=-s
    for a in(-1.7,1.7):
        for b1 in(-1.7,1.7):beam((x+a,0,z+b1),(x+a*.8,9,z+b1*.8),.2);COL.append([x+a-.2,x+a+.2,-(z+b1)-.2,-(z+b1)+.2,4])
        beam((x+a,1,z-1.7),(x+a*.8,8,z+1.4),.12);beam((x-1.7,1,z+a),(x+1.4,8,z+a*.8),.12)
    box('metal_v',(x,9.1,z),(4,.3,4),1);box('metal_v',(x,10.6,z+.6),(2.6,2.6,3),1);tube(np.array([x,10.9,z+.6]),(0,0,-1),(-1,0,0),1.2,.8,1.33,1);tube(np.array([x,10.9,z+.6]),(-1,0,0),(0,0,-1),1.4,.8,1.53,1)
    T=(x,21,z-13)
    for a in(-.6,.6):beam((x+a,10.6,z-.6),(x+a*.3,21,z-13),.18);beam((x+a,12,z+1.6),(x+a*.3,16.6,z+.8),.14)
    beam((x,16.6,z+.8),T,.07);beam((x,16.6,z+.8),(x,10.6,z+3.4),.09);box('metal_v',(x,10,z+3.6),(2,1.4,1.2),1)
    for i in range(7):t=i/7;p=np.array([x,10.6,z-.6])*(1-t)+np.array(T)*t;beam((p[0]-.55*(1-t),p[1],p[2]),(p[0]+.55*(1-t*.9),p[1]+.8,p[2]-1),.07)
    beam(T,(x,5,z-13),.05);box('wood_v',(x,4.3,z-13),(1.7,1.3,1.4),2);tube(np.array([x,21.3,z-13]),(1,0,0),(0,0,1),.24,.24,.1,2)
crane(-35.5,-113.6);crane(-18.5,-113.6)
# cargo
for x,s_,a in((-30,-121,5),(-28.9,-121.6,40),(-22,-128,0),(-20.7,-127.4,80),(-38,-125,20),(-14.5,-119,0)):solid('wooden_crate_02',x,s_,a,.55,.55,sc=1.5,h=.7)
for x,s_ in((-30,-121),(-22,-128)):put('wooden_crate_02',None,(x,.66,s_),50,1.2)
def crate(x,s_,w,h,a=0):box('wood_v',(x,h/2,-s_),(w,h,w),1.1);[box('wood_v',(x+dx*w/2,h/2,-s_+dz*w/2),(.12,h+.06,.12),1) for dx in(-1,1) for dz in(-1,1)];COL.append([x-w/2,x+w/2,s_-w/2,s_+w/2,h])
crate(-32.5,-126,2.2,2.1);crate(-30.1,-126.4,1.9,1.8);crate(-26,-119.2,1.7,1.6);crate(-39.4,-119,2.3,2.2);crate(-17,-131,2,1.9);crate(-24.5,-131.2,2.4,2.3);crate(-21.9,-131.4,1.8,1.7)
for x,s_ in((-34.8,-119.5),(-35.5,-120),(-34.9,-120.3),(-16.2,-123.6),(-15.5,-123.9)):solid('Barrel_02',x,s_,int(x*30)%360,.26,.26,h=.9)
put('lifebuoy',None,(-10,1.3,-110.9),0,.9);box('wood_v',(-10,.8,110.75),(.14,1.6,.14),1)
def car(x,s_,phi,w,d):put('covered_car',None,(x,0,s_),phi);COL.append([x-w,x+w,s_-d,s_+d,1.5])
car(24,-68.8,90,2.4,1.1);car(-17,-66.2,90,2.4,1.1);car(33,-118,0,1.1,2.4)
for x,s_ in((-9,-67),(12,-68),(-20,-116),(20,-121)):put('water_manhole_cover',None,(x,-.02,s_),30,1.05)
glow((-20.5,8.6,-61.6),(1,.3,.35),200);glow((-32,10,-62),(1,.25,.65),200);glow((33,9.4,-62),(.35,1,.6),110);glow((13,8.8,-62),(.6,.35,1),190);glow((-29,7.3,-132),(1,.62,.28),190);glow((27,9,-131.5),(.3,.85,1),190);glow((21,11,-61.5),(1,.2,.25),170)
WALLS+=[[-50,-6,-60,-46],[6,50,-60,-46],[-56,-42,-140,-58],[42,56,-140,-58],[-56,56,-146,-134]]

# braziers: oil drums with fire
for x,s_ in((-27.6,-125.4),(-37.2,-116.6),(28,-114.5)):
    solid('Barrel_02',x,s_,0,.27,.27,h=.9);c=np.array([x,.95,-s_])
    for a in range(0,180,45):
        R=rotY(a);xx,yy,_,_=SG['k1'];u=np.array([[xx+20,yy+20]]*4)/2048;u[:,1]=1-u[:,1];X,N=R[:,0],R[:,2]
        for sg in(1,-1):P=np.array([c-X*.2,c+X*.2,c+X*.1+Y*.38,c-X*.08+Y*.5]);addv('neon',P,np.repeat((N*sg)[None],4,0),u,np.array([0,1,2,0,2,3]));signs.append((5,a/180))
    LG.append(dict(p=[x,1.35,-s_],c=(1,.45,.13),P=170,t='G',r=.15))
