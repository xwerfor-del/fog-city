# The clock tower (walkable gallery at y=34) and the far skyline. Always drawn.
FOGZ=[.0085,.0105,.036];FOGD=.012;AIRK=.0022;SKY=((.34,.26,.95),.17)
TX,TS,TH=0,-125,34.
b=lambda y0,y1,w,m='stone_v':box(m,(TX,(y0+y1)/2,-TS),(w,y1-y0,w),3)
BS=lambda L:.8 if L<12 else 2.2
b(0,1.4,9.8,'granite_v');b(1.4,TH-1.2,9);
for sx in(-1,1):
    for sz in(-1,1):box('stone_v',(TX+sx*4.35,TH/2,-TS+sz*4.35),(1.1,TH-1.2,1.1),3)
for i in range(4):   # slim piers and lancet slots on each face
    a=i*90;R=rotY(a);X,N=R[:,0],R[:,2]
    for k in(-1.5,0,1.5):
        c=np.array([TX,0,-TS])+N*4.55+X*k;box('stone_v',c+Y*17,np.abs(X)*.35+np.abs(N)*.35+Y*30,3)
        if k:
            for y in(7,13,19,25):box('glass_dark',c-X*np.sign(k)*.75+Y*y-N*.03,np.abs(X)*.6+np.abs(N)*.1+Y*3.4,1)
    for y in(4.6,10.6,16.6,22.6,28.6):box('stone_v',np.array([TX,y,-TS])+N*4.6,np.abs(X)*9.4+np.abs(N)*.4+Y*.35,3)
for y,w in((TH-1.1,10.4),(TH-.75,12),(TH-.4,13.4)):b(y-.2,y+.2,w)
# gallery floor as a proper lit surface, then the parapet
chart('stone',[TX-7.1,TH,-TS+7.1],[1,0,0],[0,0,-1],14.2,14.2,18,[(3,11.2,3,11.2)],(0,0));b(TH-.35,TH-.02,14.2)
for sx,sz,wx,wz in((0,1,14.2,.35),(0,-1,14.2,.35),(1,0,.35,14.2),(-1,0,.35,14.2)):
    c=(TX+sx*6.95,TH+.5,-TS+sz*6.95);box('stone_v',c,(wx,1,wz),3);box('stone_v',(c[0],TH+1.06,c[2]),(wx+.15,.14,wz+.15),3)
for sx in(-1,1):
    for sz in(-1,1):box('stone_v',(TX+sx*6.9,TH+.9,-TS+sz*6.9),(.8,1.8,.8),3);lamp('street_lamp_01',(TX+sx*5.6,TH-.25,TS+sz*5.6),0,(0,3.27,0),(1,.66,.34),190,'S',.7)
b(TH,TH+15,8.2);b(TH+15,TH+15.8,9.4);b(TH+15.8,TH+19,6.4);b(TH+19,TH+19.5,7);b(TH+19.5,TH+23,4.6);b(TH+23,TH+27,3);b(TH+27,TH+31,1.5);b(TH+31,TH+37,.5)
for sx in(-1,1):
    for sz in(-1,1):box('stone_v',(TX+sx*3.9,TH+8.6,-TS+sz*3.9),(1,17.2,1),3);box('stone_v',(TX+sx*3.9,TH+18.6,-TS+sz*3.9),(.5,3,.5),3)
for i in range(4):
    R=rotY(i*90);X,N=R[:,0],R[:,2];c=np.array([TX,TH+9.2,-TS]);sign('clock',c+N*4.1,X,N,6.6,6.6,.12,False,0)
    for k in range(4):box('metal_v',c+N*4.2+(Y if k<2 else X)*(1 if k%2 else -1)*3.5,(np.abs(X) if k<2 else Y)*7.2+np.abs(N)*.3+(Y if k<2 else np.abs(X))*.25,1)
    tube(np.array([TX,TH+17.4,-TS]),X,N,3.6,.12,3.28,1)
put(APT,['door_centered_large_01'],(TX+1.5,TH,TS+4.1),0,1,Z,rename={APT+'_glass':'glass_dark'}) if False else None
put('large_castle_door',None,(TX,.02,TS+4.62),0,1.15);box('stone_v',(TX,3.65,-TS+4.75),(3,.4,.5),3);tube(np.array([TX,3.35,-TS]),(1,0,0),(0,0,1),2.4,.08,5.05,0)
put('large_castle_door',None,(TX,TH,TS+4.14),0,.95)
glow((TX,3.2,TS+5.8),(1,.75,.45),70,'S')
for i in range(4):
    N=rotY(i*90)[:,2];q=np.array([TX,TH+9,-TS])+N*7;glow((q[0],q[1],-q[2]),(1,.85,.6),130)
# far skyline: blocks beyond every playable district, windows are drawn in the shader
rng=random.Random(3);P=[]
def blk(x,s,w,d,h):
    for ax,sg in((0,1),(0,-1),(2,1),(2,-1),(1,1)):
        u,v=[(1,2),(2,0),(0,1)][ax];c=np.array([x,h/2,-s],float);sz=np.array([w,h,d],float);q=[]
        for a,e in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):p=c.copy();p[ax]+=sg*sz[ax]/2;p[u]+=a*sz[u];p[v]+=e*sz[v];q.append(p)
        n=np.zeros(3);n[ax]=sg;addv('skyline',np.array(q),np.repeat(n[None],4,0),np.zeros((4,2)),np.array([0,1,2,0,2,3] if sg>0 else [0,2,1,0,3,2]))
for ix in range(-26,27):
    for js in range(-24,22):
        x=ix*13+rng.uniform(-2,2);s=js*13+rng.uniform(-2,2)
        if abs(x)<262 and -282<s<242:continue          # the playable city
        if rng.random()<.25:continue
        far=max(abs(x)/60,abs(s+50)/110);h=rng.choice((10,13,16,19,22))+rng.uniform(0,5)*far;blk(x,s,rng.uniform(8,11.5),rng.uniform(8,11.5),h)
        if rng.random()<.35:blk(x+rng.uniform(-2,2),s+rng.uniform(-2,2),rng.uniform(1,3.4),rng.uniform(1,3.4),h+rng.uniform(2,7))
WALLS+=[]
COL+=[[TX-4.9,TX+4.9,TS-4.9,TS+4.9,33,-9],[TX-4.45,TX+4.45,TS-4.45,TS+4.45,60,33],[TX-9,TX+9,TS+6.75,TS+9,60,33],[TX-9,TX+9,TS-9,TS-6.75,60,33],[TX-9,TX-6.75,TS-9,TS+9,60,33],[TX+6.75,TX+9,TS-9,TS+9,60,33]]
