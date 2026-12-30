
# ground: U=+x, V=-z  => normal +y
floor('ground',-2.4,2.4,-3,30);floor('ground',2.4,7,21,24);floor('ground',-8.4,6.6,30,42)
# --- left side of the alley
w1=wall((-2.4,30),90,18,'plasterD',4,{0:'shutter',1:'door',2:'window',4:'roomwin',5:'roomdoor'},lit={(1,2),(3,3)})
w2=wall((-2.4,12),90,15,'brickA',5,{0:'graffiti',1:'plaindoor',2:'window',4:'shutter'},lit={(2,1),(0,3)})
# --- right side
w3=wall((2.4,-3),-90,24,'brickB',5,{0:'window',1:'plaindoor',4:'window',5:'door',6:'graffiti'},lit={(5,2),(1,3)})
w4=wall((2.4,24),-90,6,'brickC',4,{1:'plaindoor'},lit={(0,2)})
# --- dead-end niche
wall((2.4,21),180,4.6,'brickB',5,bays=0,crown=False);wall((7,24),0,4.6,'brickC',4,bays=0,crown=False);wall((7,21),-90,3,'brickC',4,{},lit=set())
# --- court
wall((-8.4,30),180,6,'plasterD',4,{0:'window'});wall((2.4,30),180,4.2,'brickC',4,bays=0)
wall((-8.4,42),90,12,'brickA',4,{0:'window',2:'door',3:'shutter'},lit={(1,1),(3,2)});wall((6.6,30),-90,12,'brickB',5,{1:'window',2:'graffiti',3:'plaindoor'},lit={(1,2)})
w9=wall((6.6,42),0,6,'plasterE',4,{0:'window',1:'plaindoor'},lit={(0,2)});wall((-3.4,42),0,5,'plasterE',4,{0:'window'},lit={(0,3)})
# the way out to the north street
floor('ground',-3.4,.6,42,52);wall((-3.4,52),90,10,'brickA',4,{1:'plaindoor',2:'graffiti'},lit={(1,2)});wall((.6,42),-90,10,'brickC',4,{0:'window',2:'plaindoor'},lit={(2,1)})
# --- behind the start
chart('brickB',[2.4,3.5,3],[-1,0,0],[0,1,0],4.8,3.2,F1);box('brickB_v',(0,3.42,3.25),(4.8,.16,.6),1.8);box('plasterE_v',(0,6.75,3.2),(4.8,.2,.8),3)
# --- the room, x -8.1..-2.7  s 12..18
floor('floor',-8.1,-2.4,12,18,.015)
def inner(O,phi,L,holes=()):
    o,X,N,R=frame(O,phi);chart('roomwall',o-X*L,X,[0,1,0],L,3,F0,[(L+a,L+b,c,d) for a,b,c,d in holes],(O[0]+O[1],0))
inner((-2.7,12),-90,6,[(-2.1,-.9,0,2.3),(-5.4,-3.6,.45,2.2)]);inner((-8.1,18),90,6);inner((-8.1,12),180,5.4);inner((-2.7,18),0,5.4)
chart('roomwall',[-8.1,3,-12],[0,0,-1],[1,0,0],6,5.4,F0*.6) # ceiling (normal down)
for s in(12.9-.04,14.1+.04):box('wood_v',(-2.53,1.17,-s),(.36,2.34,.1),2)
box('wood_v',(-2.53,2.36,-13.5),(.36,.1,1.36),2)
for s in(15.6,17.4):box('roomwall_v',(-2.62,1.32,-s),(.16,1.75,.02),2.4)
for y in(.45,2.2):box('roomwall_v',(-2.62,y,-16.5),(.16,.02,1.8),2.4)
for s in(12.9,14.6,16.4,17.6)[1:3]:box('wood_v',(-5.4,2.92,-s),(5.4,.16,.18),2)
box('wood_v',(-5.4,.09,-12.02),(5.4,.16,.03),2);box('wood_v',(-5.4,.09,-17.98),(5.4,.16,.03),2);box('wood_v',(-8.08,.09,-15),(.03,.16,6),2)
put('WoodenTable_01',None,(-5.5,0,15.1),14,1.25);put('ArmChair_01',None,(-6.9,0,14.3),70);put('wooden_bookshelf_worn',None,(-5.9,0,17.66),180);put('vintage_wooden_drawer_01',None,(-7.6,0,16.2),90,.95)
put('wooden_crate_02',None,(-3.4,0,17.3),25);put('wooden_crate_01',None,(-3.35,.45,17.25),50,.8);put('vintage_oil_lamp',None,(-7.6,1.035,16.5),0,skip=('vintage_oil_lamp_glass',));put('Barrel_02',None,(-7.6,0,12.55),0)
put('hanging_industrial_lamp',None,(-5.4,2.98,15),0,.85,skip=('hanging_industrial_lamp_glass',))
put('hanging_industrial_lamp',None,(-5.4,2.98,15),0,.85,skip=('hanging_industrial_lamp',),rename={'hanging_industrial_lamp_glass':'lampE'})
# --- lamps
lamp('street_lamp_02',(-2.4,3.,6),90,(0,.68,.61),(1,.6,.27),330,'A')
lamp('industrial_wall_lamp',(2.4,2.75,19.4),-90,(0,0,.3),(.62,.95,.86),95,'B',1.25)
lamp('street_lamp_01',(1.6,0,36.5),20,(0,3.27,0),(1,.6,.27),420,'C')
lamp('industrial_wall_lamp',(1.9,3.12,42),0,(0,0,.32),(1,.09,.04),190,'D',1.2)
LG.append(dict(p=[-5.4,2.98-1.2*.85,-15],c=(1,.5,.18),P=95,t='E',r=.05));LG.append(dict(p=[-7.6,1.55,-16.5],c=(1,.42,.12),P=9,t='F',r=.02))
# --- street clutter
cans=['metal_trash_can','metal_trash_can_handle_left','metal_trash_can_handle_right','metal_trash_can_lid']
rust=['metal_trash_can_rust','metal_trash_can_rust_handle_left','metal_trash_can_rust_handle_right','metal_trash_can_rust_lid']
def can(x,s,phi,r):
    c=rotY(phi)@np.array([(-.5 if r else .5),0,0]);put('metal_trash_can',rust if r else cans,(x-c[0],0,s+c[2]),phi);COL.append([x-.32,x+.32,s-.32,s+.32,1])
can(1.98,8.2,40,1);can(2.0,9.1,200,0);can(-1.98,22.2,120,1);can(6.4,21.6,10,1);can(5.7,21.5,80,0);can(5.9,30.5,20,1)
bag=lambda x,s,phi,k=1:(put('trashbag',None,(x,-.01,s),phi,k),COL.append([x-.25*k,x+.25*k,s-.25*k,s+.25*k,.6]))
bag(1.85,7.45,0,1.1);bag(-1.95,23.,70,1.2);bag(-1.75,23.6,170,1);bag(6.5,22.6,30,1.3);bag(6.35,23.4,200,1.1);bag(5.8,23.55,100,1);bag(-7.9,31,10,1.2)
solid('wooden_crate_02',2.02,16.2,0,.28,.6);solid('wooden_crate_01',2.0,16.1,85,0,0,y=.44);solid('Barrel_02',1.98,17.4,20,.26,.26);solid('Barrel_02',4.2,23.6,20,.26,.26);solid('utility_box_01',-2.08,10.9,90,.24,.28,h=1.2);solid('wooden_crate_02',5.9,40.8,90,.6,.3);solid('Barrel_02',-7.8,38.2,0,.26,.26);solid('utility_box_01',-6.4,41.7,0,.28,.24,h=1.2);solid('Barrel_02',-7.9,37.5,70,.26,.26)
put('water_manhole_cover',None,(.35,-.02,9.2),30,1.05);put('water_manhole_cover',None,(-1.2,-.02,33.5),75,1.05)
put('power_box_01',None,(2.33,1.7,12.35),-90)
# air conditioners
def ac(O,phi,lx,y,ru):
    o,X,N,R=frame(O,phi);p=o+X*lx+N*.24;c=-.49 if not ru else .51
    q=p-R@np.array([c,0,0]);put('exterior_aircon_unit',['exterior_aircon_unit_rusted' if ru else 'exterior_aircon_unit'],(q[0],y,-q[2]),phi)
ac((-2.4,30),90,-4.5,3.5,1) if False else None
for a in(((-2.4,30),90,-7.6,4.0,1),((-2.4,30),90,-13.5,6.9,0),((-2.4,12),90,-5.9,6.8,1),((2.4,-3),-90,-15.05,3.9,0),((2.4,-3),-90,-20.9,6.9,1),((2.4,24),-90,-3.0,6.9,0),((-8.4,42),90,-6.,3.9,1),((6.6,42),0,-3.,6.9,1)):ac(*a)
# downpipes
def pipe(O,phi,lx,H,z=.17):
    o,X,N,R=frame(O,phi);p=o+X*lx+N*z
    for y in range(H-1):
        q=p-R@np.array([-.35,0,-.19]);put('modular_metal_gutter',['modular_metal_gutter_section'],(q[0],y+.55,-q[2]),phi)
        if y%3==1:q=p-R@np.array([-.35,1.16,-.19]);put('modular_metal_gutter',['modular_metal_gutter_coupler'],(q[0],y+1.5-1.16*0-1.16,-q[2]),phi)
for a in(((-2.4,12),90,-.12,14),((2.4,-3),-90,-23.8,14),((2.4,24),-90,-.14,11),((-2.4,30),90,-.14,11),((6.6,42),0,-5.8,11),((2.4,-3),-90,-9.0,14)):pipe(*a)
# fire escape on the right wall
FE='modular_fire_escape';o,X,N,R=frame((2.4,-3),-90);p=o+X*-7.5+N*.8
for k in(1,2,3):
    y=3*k+.02;P=lambda part,mn:put(FE,[FE+part],(p[0],y-mn,-p[2]),-90)
    P('_platform_middle',4.10);P('_railing_middle',5.12)
    if k<3:P('_stairs',-.9)
# cables
def cable(a,b,sag,r=.012):
    a,b=np.array(a,float),np.array(b,float);n=14;t=np.linspace(0,1,n+1);c=a+(b-a)*t[:,None];c[:,1]-=sag*4*t*(1-t);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,d);P=[];Nn=[];I=[]
    for i in range(n+1):
        for k in range(4):q=u*math.cos(k*math.pi/2)+v*math.sin(k*math.pi/2);P.append(c[i]+q*r);Nn.append(q)
    for i in range(n):
        for k in range(4):e=i*4+k;f=i*4+(k+1)%4;I+=[e,f,e+4,f,f+4,e+4]
    addv('cable',np.array(P),np.array(Nn),np.zeros((len(P),2)),np.array(I))
for a,b,g in(((-2.38,7.2,-3),(2.38,8,-4.5),.5),((-2.38,8.2,-10),(2.38,7,-12),.6),((-2.38,6.6,-16),(2.38,7.6,-15),.35),((-2.38,5.6,-20),(2.38,6.5,-26),.5),((-2.38,8.7,-24),(2.38,8.7,-22),.4),((-8.3,7,-38),(6.5,8,-33),1.2),((-8.3,8.5,-34),(6.5,7,-40),1.1),((-2.38,3.2,-6),(-2.38,6.2,-11.5),.25)):cable(a,b,g)

WALLS+=[[-12,-2.4,-3,12],[-2.7,-2.4,12,12.9],[-2.7,-2.4,14.1,18],[-12,-8.1,12,18],[-12,-2.4,18,30],[2.4,14,-3,21],[7,14,21,24],[2.4,14,24,30],[-16,-8.4,30,42],[6.6,16,30,42],[-16,-3.4,42,52],[.6,16,42,52]]
COL+=[[1.43,1.77,36.33,36.67,3],[-6.65,-4.35,14.55,15.65,.7],[-7.35,-6.45,13.85,14.75,1],[-6.6,-5.2,17.35,18,2],[-8.1,-7.15,15.35,17.05,1],[-7.85,-7.3,12.3,12.85,.9],[-3.85,-2.95,16.9,17.7,.5]]
def EXTRA():
    d=bpy.data.lights.new('mouth','AREA');d.energy=150;d.color=(.75,.38,1);d.shape='RECTANGLE';d.size=9;d.size_y=7;q=bpy.data.objects.new('mouth',d);q.location=(0,-9,4);q.rotation_euler=(math.radians(90),0,0);sc.collection.objects.link(q)
