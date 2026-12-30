# The neon square: x -23.4..23.4, s -39..-3 ; avenue runs south to s -60
FOGZ=[.0165,.0115,.040];FOGD=.0135;AIRK=.0024;SKY=((.34,.24,.95),.17)
floor('pave',-23.4,23.4,-7.4,-3,0,26);floor('pave',-23.4,-6,-39,-34.6,0,26);floor('pave',6,23.4,-39,-34.6,0,26);floor('pave',-23.4,-19,-34.6,-7.4,0,26);floor('pave',19,23.4,-34.6,-7.4,0,26)
floor('sett',-19,19,-34.6,-7.4,0,26);floor('sett',-6,6,-39,-34.6,0,26);floor('sett',-3.6,3.6,-60,-39,0,22);floor('pave',-6,-3.6,-60,-39,0,22);floor('pave',3.6,6,-60,-39,0,22)
K=lambda c,z:box('granite_v',c,z,1.2)
K((0,.03,7.4),(38.3,.09,.28));K((-19,.03,21),(.28,.09,27.2));K((19,.03,21),(.28,.09,27.2));K((-12.5,.03,34.6),(13,.09,.28));K((12.5,.03,34.6),(13,.09,.28));K((-3.6,.03,49.5),(.28,.09,21));K((3.6,.03,49.5),(.28,.09,21))
# north side: the alley mouth sits between these two
n1=grand((-2.4,-3),0,7,6,S1((0,'win1'),(1,'door'),(2,'win1'),(4,'win3'),(5,'win3'),(6,'door')))
n2=grand((23.4,-3),0,7,7,S1((0,'door'),(1,'win2'),(2,'win2'),(4,'win4'),(5,'door'),(6,'win4')))
# west: the Eclipse theatre   east: hotel and shops
w1=grand((-23.4,-3),90,12,7,S1((1,'win2'),(2,'win2'),(4,'win4'),(5,'door'),(6,'door'),(7,'win4'),(9,'win1'),(10,'win1')),setback=True)
e1=grand((23.4,-39),-90,12,6,S1((0,'win3'),(1,'win3'),(3,'door'),(4,'win4'),(6,'win2'),(7,'win2'),(8,'door'),(10,'win1')))
# south side, two corners of the avenue
s1=grand((-23.4,-39),180,0,1,{}) if False else None
s2=grand((-23.4+0,-39),180,5,7,S1((0,'win1'),(1,'win1'),(2,'door'),(3,'win3'),(4,'win3')))
s3=grand((8.4,-39),180,5,6,S1((0,'win2'),(1,'win2'),(2,'door'),(3,'win4'),(4,'shutter')))
for a,b in((-8.4,-6),(6,8.4)):   # quoins that close the corner to the avenue
    x0,x1=min(a,b),max(a,b);chart('granite',[x1,0,39],[-1,0,0],Y,2.4,G,14,(),(2,0));chart('stone',[x1,G,39],[-1,0,0],Y,2.4,15,7,(),(2,G));box('stone_v',((x0+x1)/2,19.6,39.1),(2.6,1,.8),3)
av1=grand((-6,-39),90,7,6,S1((0,'win3'),(2,'door'),(3,'win1'),(5,'shutter')),setback=False)
av2=grand((6,-60),-90,7,7,S1((1,'win2'),(3,'door'),(4,'win4'),(6,'win2')),setback=False)
# roofs of the alley blocks, seen from the tower
def roofq(x0,x1,s0,s1,h):addv('roof',np.array([[x0,h,-s0],[x1,h,-s0],[x1,h,-s1],[x0,h,-s1]],float),np.repeat(Y[None],4,0),np.zeros((4,2)),np.array([0,1,2,0,2,3]))
for r_ in((-12,-2.4,8,12,15.2),(-12,-2.4,12,30,12.2),(2.4,14,8,21,15.2),(7,14,21,24,12.2),(2.4,14,24,30,12.2),(-18,-8.4,30,42,12.2),(6.6,16,30,42,15.2),(-16,16,42,52,12.2)):roofq(*r_)
# ---- the Eclipse
o,X,N,at=w1;c=o-X*18
sign('eclipse',c+Y*12.9,X,N,11.6,9.75,1.15,False,1,.2);sign('eclipseT',c+Y*7.1,X,N,10.6,2.03,1.6,True,1,.5,dep=.5);sign('marquee',c+Y*5.35,X,N,10.6,1.45,1.62,True,4,dep=.5)
e_=c+Y*(12.9+4.875-9.75*640/860)+N*1.08;a_=np.linspace(0,2*np.pi,41)[:-1];q=np.vstack([e_[None],e_+np.outer(np.cos(a_),X)*1.92+np.outer(np.sin(a_),Y)*1.92]);addv('cable',q,np.repeat(N[None],41,0),np.zeros((41,2)),np.array([[0,1+i,1+(i+1)%40] for i in range(40)]).ravel())
box('metal_v',c+Y*4.45+N*1.5,np.abs(X)*11.4+np.abs(N)*3+Y*.28,1);bulbs(c+Y*4.45,X,N,11.2,3.03);
for k in range(6):
    q=c+Y*4.29+N*(.45+k*.46);xx,yy,_,_=SG['k0'];u=np.tile([(xx+30)/2048,1-(yy+30)/2048],(4,1));q=np.array([q-X*5.3-N*.04,q+X*5.3-N*.04,q+X*5.3+N*.04,q-X*5.3+N*.04]);addv('neon',q,np.repeat(-Y[None],4,0),u,np.array([0,2,1,0,3,2]));signs.append((1,k/6))
box('metal_v',c+Y*12.6+N*.6,np.abs(X)*.3+np.abs(N)*.5+Y*9,1)
for s_ in(-1,1):
    tube(c+X*s_*6.1+Y*12,X,N,.12,15.6,.5,4);tube(c+X*s_*6.4+Y*11.4,X,N,.12,14.4,.5,3);tube(c+X*s_*6.7+Y*10.8,X,N,.12,13.2,.5,2)
for y in(4.6,):
    for s_ in(-1,1):box('metal_v',c+X*s_*5.5+Y*2.15+N*2.7,np.abs(X)*.16+np.abs(N)*.16+Y*4.3,1);COL.append([*sorted((float((c+X*s_*5.5+N*2.7)[0])-.12,float((c+X*s_*5.5+N*2.7)[0])+.12)),-float((c+X*s_*5.5)[2])-.12,-float((c+X*s_*5.5)[2])+.12,4])
# ---- east
blade('hotel',e1,-10.5,11,1.75,9);flat('echo',e1,-3,8.4,5.4,4,.4,3,.1);flat('gin',e1,-19.6,10.2,7.4,2.6,.4,2,.6);flat('sight',e1,-31.5,9,4.4,4.4,.4,3,.7);flat('bar',e1,-13.5,3.62,3.2,.95,.32);flat('shadow',e1,-26.5,6.2,4.6,2.7,.4,0)
# ---- north, either side of the alley
flat('thread',n1,-4.5,3.62,5.2,1.2,.32);blade('mirror',n2,-19.6,10.4,1.75,9.6,0);flat('echo',n1,-14.9,8.8,5.6,4.15,.4,3,.4);flat('gin',n2,-6.2,9.4,7,2.45,.4,0);flat('bar',n2,-16.5,3.62,3.2,.95,.32,2,.3)
# ---- south corners and avenue
flat('sight',s2,-4.4,10.5,5,5,.4,3,.2);flat('shadow',s2,-11.4,9.3,5.8,3.4,.4);flat('thread',s2,-10.5,3.62,5.2,1.2,.32);blade('hotel',s3,-1.0,11.4,1.75,9,2,.2);flat('gin',s3,-9.6,9.8,7.2,2.5,.4);flat('bar',s3,-10.5,3.62,3.2,.95,.32)
blade('mirror',av1,-10,9.6,1.6,8.8);blade('shadow',av2,-14,5.9,3.2,1.9);blade('hotel',av2,-5,11,1.5,7.7);blade('bar',av1,-3.4,5.2,2,.6)
# ---- monument
for r,y0,y1 in((4.2,0,.22),(3.6,.22,.44),(3.0,.44,.66)):box('granite_v',(0,(y0+y1)/2,21),(r*2,y1-y0,r*2),2)
box('stone_v',(0,1.9,21),(2.6,2.5,2.6),3);box('stone_v',(0,3.25,21),(3,.25,3),3);box('metal_v',(0,3.42,21),(2.6,.1,2.6),2);put('horse_statue_01',None,(0,3.46,-21),35,1.0/.22*.9 if False else 11)
COL.append([-4.2,4.2,-25.2,-16.8,3.4])
for sx in(-1,1):
    for sz in(-1,1):lamp('street_lamp_01',(sx*3.7,.22,-21+sz*3.7),0,(0,3.27,0),(1,.74,.5),210,'S');COL.append([sx*3.7-.18,sx*3.7+.18,-21+sz*3.7-.18,-21+sz*3.7+.18,4])
for x,s_ in((-11.5,-7.0),(11.5,-7.0),(-18.6,-14),(18.6,-14),(-18.6,-30),(18.6,-30),(-9,-35),(9,-35)):lamp('street_lamp_01',(x,0,s_),0,(0,3.27,0),(1,.74,.5),240,'S',1.1);COL.append([x-.18,x+.18,s_-.18,s_+.18,4])
# ---- life on the pavement
def car(x,s_,phi,w,d):put('covered_car',None,(x,0,s_),phi);COL.append([x-w,x+w,s_-d,s_+d,1.5])
car(-16.9,-26.5,0,1.1,2.4);car(16.8,-19.5,180,1.1,2.4);car(2.4,-50,4,1.1,2.4)
# newspaper kiosk
kx,ks=12.6,-31.2
box('wood_v',(kx,1.1,-ks),(2.4,2.2,1.6),2);box('metal_v',(kx,2.42,-ks),(3,.12,2.3),1);box('metal_v',(kx,2.6,-ks),(1.6,.24,1.1),1);sign('papers',(kx,2.12,-ks-.8),(-1,0,0),(0,0,-1),2.1,.52,.04,False);sign('win3',(kx,1.35,-ks-.8),(-1,0,0),(0,0,-1),1.8,.85,.03,False,4);COL.append([kx-1.25,kx+1.25,ks-.85,ks+.85,2.6])
# underground entrance: railing, stairs mouth, arch sign
ux,us=-11,-30.5
for dx in(-1.5,1.5):box('stone_v',(ux+dx,.5,-us),(.3,1,4),2);box('metal_v',(ux+dx,2.3,-us-1.9),(.12,3.6,.12),1)
box('stone_v',(ux,.5,-us+2),(3.3,1,.3),2);box('granite_v',(ux,.02,-us),(2.7,.05,3.7),2)
sign('station',(ux,3.7,-us-1.9),(-1,0,0),(0,0,-1),3.9,.91,.08,True,0,both=True);COL.append([ux-1.65,ux+1.65,us-2.1,us+2.1,1.1])
sp=['modular_street_seating_01'] if 'modular_street_seating_01' in kit('modular_street_seating') else [list(kit('modular_street_seating'))[0]]
print('seating parts',list(kit('modular_street_seating')))
bar_=lambda x,s_,phi=0:None
def can2(x,s):put('metal_trash_can',['metal_trash_can','metal_trash_can_handle_left','metal_trash_can_handle_right'],(x-.5,0,s),0);COL.append([x-.32,x+.32,s-.32,s+.32,1])
can2(-3.4,-4.2);can2(20.9,-11);can2(-20.4,-33.6);put('trashbag',None,(-3.9,0,-3.7),40,1.1);solid('wooden_crate_02',22.4,-36.6,10,.35,.65);solid('Barrel_02',21.6,-37.6,0,.26,.26)
for x,s_ in((-9,-13),(8,-28),(1.5,-46)):put('water_manhole_cover',None,(x,-.02,s_),30,1.05)
def cab(a,b,g):cable_(a,b,g)
# alley mouth: arch over the passage
chart('stone',[-2.4,3.5,3],[1,0,0],Y,4.8,16,7,(),(5,3.5));box('metal_v',(0,3.45,3.06),(4.8,.14,.3),1);sign('k5',(0,3.35,3.0),(1,0,0),(0,0,1),4.6,.05,.24,False)
# lights the hero and the wet highlights feel, standing in for the signs
glow((-20.5,12.5,-21),(.42,.45,1),520);glow((-20,5.2,-21),(1,.62,.34),190);glow((21.4,9,-28),(1,.2,.25),260);glow((21,9.6,-17),(.35,1,.6),110);glow((21,8.6,-6),(.3,.85,1),200)
glow((4.2,10,-5.4),(1,.25,.65),230);glow((-17,8.6,-5),(1,.25,.3),220);glow((-15,9.5,-37),(.5,.45,1),260);glow((13.5,9.8,-37),(.45,1,.65),110);glow((-4.4,9,-49),(1,.25,.65),150);glow((4.6,9,-51),(.7,.3,1),150);glow((11,2,-29.5),(1,.7,.35),40)
WALLS+=[[-34,-2.4,-3,4],[2.4,34,-3,4],[-34,-23.4,-40,-3],[23.4,34,-40,-3],[-34,-6,-62,-39],[6,34,-62,-39]]
