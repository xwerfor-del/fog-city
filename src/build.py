NEON=7
# Assembles the alley (three.js coords: y up, alley runs along -z; "s" = -z), bakes light in Cycles, writes world.bin
import bpy,numpy as np,glob,json,random,math,sys,gzip,time
from gl import load
import meshoptimizer as mo
RATIO=dict(modular_urban_apartments_facade=.5,horse_statue_01=.35,covered_car=.5,modular_street_seating=.3,large_iron_gate=.25,exterior_aircon_unit=.22,modular_metal_gutter=.3,street_lamp_01=.28,street_lamp_02=.35,metal_trash_can=.3,power_box_01=.1,trashbag=.35,wooden_crate_01=.3,hanging_industrial_lamp=.4,water_manhole_cover=.35,wooden_bookshelf_worn=.4)
FAST='fast' in sys.argv;ZONE=sys.argv[1]
random.seed(7);np.random.seed(7)
kits={}
BS=lambda L:.35 if L<4 or ZONE=='alley' else (1.1 if L<30 else 2.5)
if ZONE!='alley':RATIO.update({'modular_urban_apartments_facade':.2,'street_lamp_01':.06 if ZONE=='river' else .1,'wooden_crate_02':.12,'covered_car':.35,'water_manhole_cover':.2,'dutch_ship_medium':.22,'large_castle_door':.4,'ocean_buoy':.35,'lifebuoy':.15,'wooden_barrels_01':.3})
def kit(n):
    if n.endswith('#'):
        if n not in kits:
            import copy;K=copy.deepcopy(kit(n[:-1]));kits[n]=K
            for k_,o in K.items():
                if 'window' not in k_ or 'wall' in k_:continue
                for q in o['pr']:
                    if len(q['i'])<120:continue
                    P=q['p'].astype(np.float32);d=np.zeros(len(q['i']),np.uint32);c=mo.simplify_sloppy(d,q['i'].astype(np.uint32),P,target_index_count=int(len(q['i'])*.5)//3*3,target_error=.05);d=d[:c].astype(np.int64);u,inv=np.unique(d,return_inverse=True);q.update(p=q['p'][u],n=q['n'][u],uv=q['uv'][u],i=inv.ravel())
        return kits[n]
    if n not in kits:
        kits[n]=load(glob.glob(f'raw/models-*/{n}/1k/*.gltf')[0]);r=RATIO.get(n,.45)
        for o in kits[n].values():
            for q in o['pr']:
                if len(q['i'])<300 or n==APT and 'crown' in str(o):continue
                P=q['p'].astype(np.float32);d=np.zeros(len(q['i']),np.uint32);c=mo.simplify(d,q['i'].astype(np.uint32),P,target_index_count=int(len(q['i'])*r)//3*3,target_error=(.12 if ZONE!='alley' and n==APT else .02));d=d[:c].astype(np.int64);u,inv=np.unique(d,return_inverse=True);q.update(p=q['p'][u],n=q['n'][u],uv=q['uv'][u],i=inv.ravel())
    return kits[n]
APT='modular_urban_apartments_facade'
TILE=dict(water=6.,pave=2.2,sett=2.4,stone=3.2,granite=2.4,ground=2.6,brickA=2.4,brickB=1.8,brickC=2.6,plasterD=3.,plasterE=3.,floor=2.,roomwall=2.4)
vc={}   # material -> lists
def addv(m,p,n,uv,i):
    g=vc.setdefault(m,dict(p=[],n=[],uv=[],i=[],c=0));g['p'].append(p);g['n'].append(n);g['uv'].append(uv);g['i'].append(i+g['c']);g['c']+=len(p)
def rotY(a):
    a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
LIT=set()
def put(k,parts,pos,phi=0,scale=1,recenter=None,skip=(),rename={},tilt=None):
    """pos=(x,y,s). parts: name filter list or None"""
    K=kit(k);R=rotY(phi)
    if tilt is not None:R=R@tilt
    for name,o in K.items():
        if parts is not None and name not in parts:continue
        for q in o['pr']:
            m=rename.get(q['m'],q['m'])
            if m in skip or q['m'] in skip:continue
            W=o['W'];p=q['p']@W[:3,:3].T+(W[:3,3] if recenter is None else np.array(recenter));n=q['n']@W[:3,:3].T;n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            addv(m,(p*scale)@R.T+[pos[0],pos[1],-pos[2]],n@R.T,q['uv'],q['i'])
Z=[0,0,0]
charts=[];lm={}
def chart(m,O,U,V,w,h,dens,holes=(),uvo=(0,0),step=None):
    """planar surface with rectangular holes; O corner in three coords"""
    O,U,V=map(lambda a:np.array(a,float),(O,U,V));xs=sorted({0,w,*[a for q in holes for a in q[:2]]});ys=sorted({0,h,*[a for q in holes for a in q[2:]]})
    P=[];I=[];T=[];L=[]
    for x0,x1 in zip(xs,xs[1:]):
        for y0,y1 in zip(ys,ys[1:]):
            cx,cy=(x0+x1)/2,(y0+y1)/2
            if any(a<cx<b and c<cy<d for a,b,c,d in holes):continue
            b=len(P)
            for a,c in((x0,y0),(x1,y0),(x1,y1),(x0,y1)):P.append(O+U*a+V*c);T.append(((a+uvo[0])/TILE[m],(c+uvo[1])/TILE[m]));L.append((a/w,c/h))
            I+=[b,b+1,b+2,b,b+2,b+3]
    charts.append(dict(m=m,p=np.array(P),n=np.repeat(np.cross(U,V)[None],len(P),0),uv=np.array(T),l=np.array(L),i=np.array(I),w=max(4,int(w*dens)),h=max(4,int(h*dens))))
def box(m,c,sz,uvs=1.,seg=None):
    """vertex-lit box, subdivided"""
    c=np.array(c,float);sz=np.array(sz,float)
    for ax in range(3):
        for sg in(1,-1):
            u,v=[(1,2),(2,0),(0,1)][ax];nu=max(1,int(sz[u]/BS(sz[u])));nv=max(1,int(sz[v]/BS(sz[v])))
            a,b=np.meshgrid(np.linspace(-.5,.5,nu+1),np.linspace(-.5,.5,nv+1));a=a.ravel();b=b.ravel()
            P=np.zeros((len(a),3));P[:,ax]=sg*.5;P[:,u]=a;P[:,v]=b;P=P*sz+c;n=np.zeros((len(a),3));n[:,ax]=sg
            I=[]
            for j in range(nv):
                for i in range(nu):
                    q=j*(nu+1)+i;t=[q,q+1,q+nu+2,q,q+nu+2,q+nu+1];I+=t if sg>0 else t[::-1]
            uv=P[:,[u,v]] if ax==1 else (P[:,[2,1]] if ax==0 else P[:,[0,1]])
            addv(m,P,n,uv/uvs,np.array(I))
F0,F1=(44,18) if not FAST else(20,8)
WT={'small':[(-1.95,-1.05)],'large':[(-2.45,-.55)],'double':[(-2.7,-1.8),(-1.2,-.3)]}
WT3={'small':[(-1.87,-1.13)],'large':[(-2.3,-.7)],'double':[(-2.62,-1.88),(-1.12,-.38)]}
def frame(O,phi):
    R=rotY(phi);o=np.array([O[0],0,-O[1]],float);return o,R[:,0],R[:,2],R
def wall(O,phi,L,m,floors,ground={},bays=None,crown=True,lit=(),types=('small','large','double'),base=True,windows=True):
    """O=(x,s) of the local x=0 end, wall extends to local -x. ground: bay-> kind"""
    o,X,N,R=frame(O,phi);nb=int(L//3) if bays is None else bays;holes=[];gh=[];bg=[]
    at=lambda lx,y=0,z=0:(lambda p:(p[0],p[1],-p[2]))(o+X*lx+np.array([0,y,0])+N*z)
    for b in range(nb):
        ox=-3*b
        kind=ground.get(b)
        if kind=='door':put(APT,['door_centered_small_01'],at(ox),phi,1,Z,rename={APT+'_glass':'glass_dark'});gh.append((ox-2.15,ox-.85,0,2.7));bg.append((ox-2.24,ox-.76))
        elif kind=='bigdoor':put(APT,['door_centered_large_01'],at(ox),phi,1,Z,rename={APT+'_glass':'glass_dark'});gh.append((ox-2.45,ox-.55,0,2.7));bg.append((ox-2.54,ox-.46))
        elif kind=='plaindoor':put(APT,['door_centered_small_02'],at(ox),phi,1,Z);gh.append((ox-1.98,ox-1.02,0,2.18));bg.append((ox-2.06,ox-.94))
        elif kind in('shutter','graffiti'):
            q='rollershutter_door' if kind=='shutter' else 'rollershutter_door_graffiti';c=0 if kind=='shutter' else 2
            put('rollershutter_door',[q],at(ox-1.5,0,-.02),phi,1.12,[-c+ (0 if kind=='shutter' else 2-2),0,0] if False else [0 if kind=='shutter' else 0,0,0]);bg.append((ox-2.1,ox-.9))
        elif kind=='window':put(APT,['window_centered_large_02'],at(ox,.25),phi,1,Z,rename={APT+'_glass':'glass_dark'});gh.append((ox-2.45,ox-.55,.65,2.45))
        elif kind=='roomwin':put(APT,['window_centered_large_02'],at(ox),phi,1,Z,skip=(APT+'_glass',));gh.append((ox-2.4,ox-.6,.45,2.2))
        elif kind=='roomdoor':gh.append((ox-2.1,ox-.9,0,2.3));bg.append((ox-2.1,ox-.9))
        for f in range(1,floors) if windows else ():
            t=types[(b*7+f*3+int(abs(O[0]*10)))%len(types)];top=f==floors-1;v='01' if f==1 else('03' if top else'02')
            y0,y1={'01':(.1,2.2),'02':(.4,2.2),'03':(.5,2.08)}[v]
            if random.random()<.06:continue
            put(APT+('#' if ZONE=='river' and f>1 else ''),[f'window_centered_{t}_{v}'],at(ox,3*f),phi,1,Z,rename={APT+'_glass':'glass_lit' if(b,f) in lit else 'glass_dark'})
            for a,c in(WT3 if top else WT)[t]:holes.append((ox+a,ox+c,3*(f-1)+y0,3*(f-1)+y1))
    f=lambda hs:[(L+a,L+b,c,d) for a,b,c,d in hs]
    A=o-X*L;uvo=(abs(O[0])*1.3+abs(O[1])*.77,0)
    chart(m,A,X,[0,1,0],L,3,F0,f(gh),uvo);chart(m,A+[0,3,0],X,[0,1,0],L,3*(floors-1),F1,f(holes),(uvo[0],3))
    H=3*floors
    for b in range(int(L//3)):
        if crown:put(APT,['crown_standard_standard_01'],at(-3*b,H-.35),phi,1,Z)
        put(APT,['cornice_standard_standard_01'],at(-3*b,2.95),phi,1,Z)
    if base:
        cuts=sorted(bg);x=-L;seg=[]
        for a,b in cuts:
            if a>x:seg.append((x,a))
            x=b
        if x<0:seg.append((x,0))
        for a,b in seg:
            if b-a<.05:continue
            q=o+X*a+N*.09;chart('plasterE',q,X,[0,1,0],b-a,.55,F0*.75,(),(uvo[0]+a,0))
            c=o+X*(a+b)/2+N*.045+np.array([0,.565,0]);s=np.abs(X)*(b-a)+np.abs(N)*.12;s[1]=.05;box('plasterE_v',c,s,3)
    return at

def floor(m,x0,x1,s0,s1,y=0,d=None):d=d or F0;chart(m,[x0,y,-s0],[1,0,0],[0,0,-1],x1-x0,s1-s0,d,(),(x0+60,s0+60))
SG=json.load(open('signs.json'));LG=[];COL=[];WALLS=[];signs=[]
def sign(n,o,X,N,w,h,z,box_=True,mode=0,ph=0,both=False,dep=.16):
    """o: centre on the wall, X right, N outward; z distance from the wall. mode 0 steady 1 bulbs 2 bad tube 3 slow pulse 4 window"""
    x,y,W,H=SG[n];X,N,o=np.array(X,float),np.array(N,float),np.array(o,float);Y=np.array([0,1.,0]);e=2
    uv=np.array([[(x+e)/2048,1-(y+H-e)/2048],[(x+W-e)/2048,1-(y+H-e)/2048],[(x+W-e)/2048,1-(y+e)/2048],[(x+e)/2048,1-(y+e)/2048]])
    for k in((1,-1) if both else(1,)):
        c=o+N*(z if k>0 else z-dep-.03);q=np.array([c-X*k*w/2-Y*h/2,c+X*k*w/2-Y*h/2,c+X*k*w/2+Y*h/2,c-X*k*w/2+Y*h/2])
        addv('neon',q,np.repeat((N*k)[None],4,0),uv,np.array([0,1,2,0,2,3]));signs.append((mode,ph))
    if box_:
        c=o+N*(z-dep/2-.015);box('metal_v',c,np.abs(X)*(w+.1)+np.abs(N)*dep+Y*(h+.1),1)
def bulbs(o,X,N,w,z,k=0,n=None,s=.07):
    x,y,W,H=SG['k%d'%k];n=n or int(w/.22);X,N,o=map(lambda a:np.array(a,float),(X,N,o));Y=np.array([0,1.,0]);uv=np.tile([(x+30)/2048,1-(y+30)/2048],(4,1))
    for i in range(n):
        c=o+N*z+X*((i+.5)/n-.5)*w;q=np.array([c-X*s/2-Y*s/2,c+X*s/2-Y*s/2,c+X*s/2+Y*s/2,c-X*s/2+Y*s/2]);addv('neon',q,np.repeat(N[None],4,0),uv,np.array([0,1,2,0,2,3]));signs.append((1,(i%3)/3))
def tube(o,X,N,w,h,z,k):
    x,y,W,H=SG['k%d'%k];X,N,o=map(lambda a:np.array(a,float),(X,N,o));Y=np.array([0,1.,0]);uv=np.tile([(x+30)/2048,1-(y+30)/2048],(4,1));c=o+N*z;q=np.array([c-X*w/2-Y*h/2,c+X*w/2-Y*h/2,c+X*w/2+Y*h/2,c-X*w/2+Y*h/2]);addv('neon',q,np.repeat(N[None],4,0),uv,np.array([0,1,2,0,2,3]));signs.append((0,0))
def lamp(k,pos,phi,loc,col,P,tag,scale=1,r=.05,bake=1):
    put(k,None,pos,phi,scale,skip=(k+'_glass',k+'_bulb'));put(k,None,pos,phi,scale,skip=(k,k+'_bulb'),rename={k+'_glass':'lamp'+tag})
    p=rotY(phi)@(np.array(loc)*scale)+[pos[0],pos[1],-pos[2]];LG.append(dict(p=p.tolist(),c=col,P=P,t=tag,r=r))
def glow(p,c,P,t='n'):LG.append(dict(p=[p[0],p[1],-p[2]],c=c,P=P,t=t,r=.3,nobake=1))
def solid(k,x,s,phi,w,d,y=0,sc=1,h=1.,**a):
    put(k,None,(x,y,s),phi,sc,**a)
    if y==0:COL.append([x-w,x+w,s-d,s+d,h])
Y=np.array([0,1.,0]);G=4.2;FH=3.15
def grand(O,phi,nb,floors,shops,lit=(),pil=2,types=('double','large','small'),setback=True,roof=True):
    """deco block: granite shop floor, stone above, piers, stepped top"""
    o,X,N,R=frame(O,phi);L=nb*3;gh=[];holes=[];at=lambda lx,y=0,z=0:(lambda p:(p[0],p[1],-p[2]))(o+X*lx+Y*y+N*z);H=G+FH*(floors-1)
    for b in range(nb):
        ox=-3*b;k=shops.get(b)
        if k in('win1','win2','win3','win4'):
            gh.append((ox-2.7,ox-.3,.6,3.0));sign(k,o+X*(ox-1.5)+Y*1.8,X,N,2.4,2.4,-.34,False,4,b*.37)
            for a,c in((((-2.7,.6),(2.4,.0)),)):pass
            c=o+X*(ox-1.5)
            for yy in(.6,3.0):box('metal_v',c+Y*yy-N*.17,np.abs(X)*2.46+np.abs(N)*.36+Y*.05,1)
            for xx in(-1.2,1.2):box('metal_v',c+X*xx+Y*1.8-N*.17,np.abs(X)*.05+np.abs(N)*.36+Y*2.4,1)
        elif k=='door':put(APT,['door_centered_large_01'],at(ox),phi,1,Z,rename={APT+'_glass':'glass_dark'});gh.append((ox-2.45,ox-.55,0,2.7))
        elif k=='shutter':put('rollershutter_door',['rollershutter_door'],at(ox-1.5,0,-.02),phi,1.25,[0,0,0])
        for f in range(1,floors):
            t=types[(b*5+f*(1 if pil else 2)+int(abs(O[0])))%len(types)];v='02' if f<floors-1 else '03';y0,y1={'02':(.4,2.2),'03':(.5,2.08)}[v];yb=G+FH*(f-1)
            put(APT+('#' if f>=(3 if ZONE=='square' else 2) else ''),[f'window_centered_{t}_{v}'],at(ox,yb),phi,1,Z,rename={APT+'_glass':'glass_lit' if((b*13+f*7+int(abs(O[1])))%9 in(0,4)) else 'glass_dark'})
            for a,c in(WT3 if v=='03' else WT)[t]:holes.append((ox+a,ox+c,yb-G+y0,yb-G+y1))
    f=lambda hs:[(L+a,L+b,c,d) for a,b,c,d in hs];A=o-X*L;uo=(abs(O[0])*1.3+abs(O[1])*.77+3,0)
    chart('granite',A,X,Y,L,G,24 if not FAST else 12,f(gh),uo);chart('stone',A+Y*G,X,Y,L,H-G,13 if not FAST else 7,f(holes),(uo[0],G))
    ax=np.abs(X);an=np.abs(N)
    box('stone_v',o-X*L/2+Y*(G+.08)+N*.14,ax*(L+.1)+an*.34+Y*.26,3);box('metal_v',o-X*L/2+Y*(G-.09)+N*.16,ax*(L+.1)+an*.38+Y*.06,3)
    box('stone_v',o-X*L/2+Y*(H-.05)+N*.2,ax*(L+.2)+an*.5+Y*.3,3);box('stone_v',o-X*L/2+Y*(H+.55),ax*L+an*.5+Y*.9,3)
    if pil:
        for b in range(0,nb+1,pil):
            top=H+1.5+(.9 if (b//pil)%2 else 0);w=.42
            box('stone_v',o-X*min(max(b*3,.21),L-.21)+Y*((G+top)/2)+N*.13,ax*w+an*.30+Y*(top-G),3);box('granite_v',o-X*min(max(b*3,.21),L-.21)+Y*G/2+N*.09,ax*(w+.1)+an*.22+Y*G,2)
            if (b//pil)%2:box('stone_v',o-X*min(max(b*3,.21),L-.21)+Y*(top+.4)+N*.13,ax*.24+an*.24+Y*.8,3)
    if setback:
        for i,(w,h) in enumerate(((.7,2.6),(.44,2.2),(.2,1.8))):
            yb=H+1+sum((2.6,2.2,1.8)[:i]);box('stone_v',o-X*L/2+Y*(yb+h/2)-N*(2.5),ax*L*w+an*3.2+Y*h,3)
    if roof:
        q=o+Y*(H+.9);D=-N*10.5;addv('roof',np.array([q,q-X*L,q-X*L+D,q+D]),np.repeat(Y[None],4,0),np.zeros((4,2)),np.array([0,2,1,0,3,2]) if np.cross(-X,D)@Y<0 else np.array([0,1,2,0,2,3]))
    return o,X,N,at
S1=lambda *a:dict(a)
blade=lambda n,w_,lx,y,w,h,mode=0,ph=0:sign(n,w_[0]+w_[1]*lx+Y*y+w_[2]*(w/2+.35),w_[2],-w_[1],w,h,.09,True,mode,ph,both=True,dep=.18)
flat=lambda n,w_,lx,y,w,h,z=.3,mode=0,ph=0,b=True:sign(n,w_[0]+w_[1]*lx+Y*y,w_[1],w_[2],w,h,z,b,mode,ph)
FOGZ=[.0105,.0145,.0225];FOGD=.026;AIRK=.0034;SKY=((.32,.45,.75),.045);EXTRA=lambda:None
exec(open(f'zone_{ZONE}.py').read())
for m,g in vc.items():
    for k in'pnuvi'.replace('uv','')+'':pass
    vc[m]={k:np.concatenate(g[k]) for k in('p','n','uv','i')}
print('tris',{m:len(g['i'])//3 for m,g in vc.items()},'total',sum(len(g['i']) for g in vc.values())//3,'verts',sum(len(g['p']) for g in vc.values()))
# ---- lightmap packing
S=2048 if not FAST else 1024
def pack(k):
    x=y=row=0
    for c in sorted(charts,key=lambda c:-int(c['h']*k)):
        w,h=int(c['w']*k)+8,int(c['h']*k)+8
        if w>S:return False
        if x+w>S:x=0;y+=row;row=0
        if y+h>S:return False
        c['r']=(x+4,y+4,w-8,h-8);x+=w;row=max(row,h)
    return True
k=1.4
while not pack(k):k*=.98
print('density scale',round(k,3))
for c in charts:
    x,y,w,h=c['r'];c['lm']=np.c_[(x+.5+c['l'][:,0]*(w-1))/S,(y+.5+c['l'][:,1]*(h-1))/S]
# ---- blender
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=False;cy.max_bounces=6;cy.diffuse_bounces=5;cy.sample_clamp_indirect=3;cy.blur_glossy=1
ALB=dict(water=(.02,.025,.03),pave=(.2,.19,.18),sett=(.13,.12,.12),stone=(.42,.39,.35),granite=(.05,.05,.06),metal=(.05,.045,.04),ground=(.16,.15,.14),brickA=(.27,.11,.07),brickB=(.12,.09,.08),brickC=(.25,.21,.17),plasterD=(.4,.35,.3),plasterE=(.3,.27,.23),floor=(.16,.1,.07),roomwall=(.32,.28,.22))
def mat(name,col,emit=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*col,1)
    if emit:
        e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*emit[0],1);e.inputs[1].default_value=emit[1];a=t.nodes.new('ShaderNodeAddShader');t.links.new(d.outputs[0],a.inputs[0]);t.links.new(e.outputs[0],a.inputs[1]);t.links.new(a.outputs[0],o.inputs[0])
    else:t.links.new(d.outputs[0],o.inputs[0])
    return m
B=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]
def mesh(name,p,i):
    me=bpy.data.meshes.new(name);me.vertices.add(len(p));me.vertices.foreach_set('co',B(p).astype(np.float32).ravel());n=len(i)//3;me.loops.add(n*3);me.loops.foreach_set('vertex_index',i.astype(np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32));me.update(calc_edges=True);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);return ob
off=np.cumsum([0]+[len(c['p']) for c in charts]);P=np.concatenate([c['p'] for c in charts]);I=np.concatenate([c['i']+o for c,o in zip(charts,off)]);LMUV=np.concatenate([c['lm'] for c in charts])
ob=mesh('LM',P,I);uvl=ob.data.uv_layers.new(name='lm');uvl.data.foreach_set('uv',LMUV[I].astype(np.float32).ravel())
img=bpy.data.images.new('lm',S,S,alpha=False,float_buffer=True);ms=sorted({c['m'] for c in charts})
for m in ms:
    q=mat('LM_'+m,ALB[m]);nd=q.node_tree.nodes.new('ShaderNodeTexImage');nd.image=img;q.node_tree.nodes.active=nd;ob.data.materials.append(q)
ob.data.polygons.foreach_set('material_index',np.concatenate([np.full(len(c['i'])//3,ms.index(c['m']),np.int32) for c in charts]))
VOB={}
for m,g in vc.items():
    if m.startswith('lamp') or m=='skyline':continue
    v=mesh('VC_'+m,g['p'],g['i'].copy());col=(.12,.11,.1) if m!='roof' else (.04,.04,.05)
    if m=='neon':
        u=v.data.uv_layers.new(name='u');u.data.foreach_set('uv',g['uv'][g['i']].astype(np.float32).ravel());q=mat('neon',(0,0,0),((1,1,1),NEON));t=q.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/home/claude/alley/signs.png');t.links.new(im.outputs[0],next(n for n in t.nodes if n.type=='EMISSION').inputs[0]);v.data.materials.append(q);continue
    if m.endswith('_v') and m[:-2] in ALB:col=ALB[m[:-2]]
    if 'trim_02' in m or 'Arm' in m:col=(.3,.26,.22)
    v.data.materials.append(mat(m,(.02,.02,.02) if 'glass' in m else col,((1,.55,.22),1.6) if m=='glass_lit' else None))
    a=v.data.color_attributes.new('bake','FLOAT_COLOR','POINT');v.data.color_attributes.active_color=a;VOB[m]=v
for l in LG:
    if l.get('nobake'):continue
    d=bpy.data.lights.new('L'+l['t'],'POINT');d.energy=l['P'];d.color=l['c'];d.shadow_soft_size=l['r'];q=bpy.data.objects.new('L'+l['t'],d);q.location=(l['p'][0],-l['p'][2],l['p'][1]);sc.collection.objects.link(q)
d=bpy.data.lights.new('moon','SUN');d.energy=.09;d.color=(.5,.68,1);d.angle=.12;q=bpy.data.objects.new('moon',d);q.rotation_euler=(math.radians(28),math.radians(24),0);sc.collection.objects.link(q)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'] or [w.node_tree.nodes.new('ShaderNodeBackground')];bg[0].inputs[0].default_value=(*SKY[0],1);bg[0].inputs[1].default_value=SKY[1]
if not w.node_tree.links:
    ou=w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(bg[0].outputs[0],ou.inputs[0])
EXTRA()
def bake(o,target,samples):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;cy.samples=samples;t=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target=target,margin=6,use_clear=True);print(o.name,round(time.time()-t,1),'s',flush=True)
bake(ob,'IMAGE_TEXTURES',16 if FAST else 110)
a=np.array(img.pixels[:],np.float32).reshape(S,S,4)[:,:,:3];np.save(f'lm_{ZONE}.npy',a);print('lm',np.percentile(a,[5,50,90,99,99.9]))
out={}
for m,o in VOB.items():
    if m.startswith('glass') or m=='skyline':out[m]=np.ones((len(o.data.vertices),3))*.05;continue
    bake(o,'VERTEX_COLORS',16 if FAST else 64);c=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['bake'].data.foreach_get('color',c);out[m]=c.reshape(-1,4)[:,:3]
import pickle;pickle.dump(dict(vc=vc,vcol=out,charts=[{k:c[k] for k in('m','p','n','uv','lm','i')} for c in charts],LG=LG,COL=COL,S=S,walls=WALLS,signs=signs,fog=[*FOGZ,FOGD,AIRK]),open(f'{ZONE}.pkl','wb'))
