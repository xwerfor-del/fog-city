# 12 x 12 m facade sheets modelled in Blender and photographed flat: albedo+glass mask, normal+roughness
import bpy,math,sys,random,numpy as np
from mathutils import Vector as V
W=12.;G=4.8;F=3.6
def reset():bpy.ops.wm.read_factory_settings(use_empty=True)
MATS=[]
def nd(t,k,**a):
    n=t.nodes.new(k)
    for q,v in a.items():
        if q.startswith('i_'):n.inputs[q[2:].replace('_',' ')].default_value=v
        else:setattr(n,q,v)
    return n
def mat(name,kind,c1,c2=None,c3=None,rough=.8,bw=.225,bh=.075,mort=.010,bump=.5,glass=0,off=.5,var=.35):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
    geo=nd(t,'ShaderNodeNewGeometry');sep=nd(t,'ShaderNodeSeparateXYZ');L(geo.outputs['Position'],sep.inputs[0]);cb=nd(t,'ShaderNodeCombineXYZ');L(sep.outputs['X'],cb.inputs[0]);L(sep.outputs['Z'],cb.inputs[1]);P=cb.outputs[0]
    ns=lambda sc,vec=P,det=6:(lambda n:(L(vec,n.inputs['Vector']),n)[1])(nd(t,'ShaderNodeTexNoise',i_Scale=sc,i_Detail=det))
    fine=ns(38.);big=ns(.55)
    if kind=='brick':
        b=nd(t,'ShaderNodeTexBrick',offset=off,squash=1.);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=bw;b.inputs['Row Height'].default_value=bh;b.inputs['Mortar Size'].default_value=mort;b.inputs['Mortar Smooth'].default_value=.25;b.inputs['Bias'].default_value=0;b.inputs['Color1'].default_value=(*c1,1);b.inputs['Color2'].default_value=(*c2,1);b.inputs['Mortar'].default_value=(*c3,1)
        w=ns(5.);vm=nd(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD');vm.inputs[1].default_value=(.007,.007,0);L(w.outputs['Color'],vm.inputs[0]);L(P,vm.inputs[2]);L(vm.outputs[0],b.inputs['Vector']);col=b.outputs['Color']
        hm=nd(t,'ShaderNodeMath',operation='MULTIPLY_ADD');hm.inputs[1].default_value=-1.;L(b.outputs['Fac'],hm.inputs[0]);fm=nd(t,'ShaderNodeMath',operation='MULTIPLY');fm.inputs[1].default_value=.45;L(fine.outputs['Fac'],fm.inputs[0]);L(fm.outputs[0],hm.inputs[2]);hgt=hm.outputs[0]
    else:
        mx=nd(t,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(*c1,1);mx.inputs[7].default_value=(*(c2 or [q*.7 for q in c1]),1);md=ns(2.6);L(md.outputs['Fac'],mx.inputs[0]);col=mx.outputs[2];hgt=fine.outputs['Fac']
    # tint drift, soot, rain streaks, grime at the foot, darkness in the corners
    def mul(a,f,lo,hi,p0,p1):
        r=nd(t,'ShaderNodeMapRange');r.inputs[1].default_value=p0;r.inputs[2].default_value=p1;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;L(f,r.inputs[0]);x=nd(t,'ShaderNodeVectorMath',operation='SCALE');L(a,x.inputs[0]);L(r.outputs[0],x.inputs['Scale']);return x.outputs[0]
    if not glass:
        col=mul(col,big.outputs['Fac'],1-var,1+var*.5,.35,.65);col=mul(col,fine.outputs['Fac'],.82,1.12,.3,.7)
        s=nd(t,'ShaderNodeVectorMath',operation='MULTIPLY');s.inputs[1].default_value=(7.5,.30,1);L(P,s.inputs[0]);st=ns(1.,s.outputs[0],4);col=mul(col,st.outputs['Fac'],.52,1.06,.36,.56)
        col=mul(col,sep.outputs['Z'],.5,1.,-.1,.9)
        ao=nd(t,'ShaderNodeAmbientOcclusion',samples=12);ao.inputs['Distance'].default_value=.55;col=mul(col,ao.outputs['AO'],.10,1.,.12,.95)
    bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.012;L(hgt,bu.inputs['Height'])
    vt=nd(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD');vt.inputs[1].default_value=(.5,.5,.5);vt.inputs[2].default_value=(.5,.5,.5);L(bu.outputs[0],vt.inputs[0]);s2=nd(t,'ShaderNodeSeparateXYZ');L(vt.outputs[0],s2.inputs[0]);c2_=nd(t,'ShaderNodeCombineXYZ');L(s2.outputs['X'],c2_.inputs[0]);L(s2.outputs['Z'],c2_.inputs[1])
    rr=nd(t,'ShaderNodeMapRange');rr.inputs[3].default_value=max(.03,rough-.12);rr.inputs[4].default_value=min(1,rough+.12);rr.inputs[1].default_value=.3;rr.inputs[2].default_value=.7;L(fine.outputs['Fac'],rr.inputs[0]);L(rr.outputs[0],c2_.inputs[2])
    e=nd(t,'ShaderNodeEmission');o=nd(t,'ShaderNodeOutputMaterial');L(e.outputs[0],o.inputs[0]);g=nd(t,'ShaderNodeRGB');g.outputs[0].default_value=(0,0,0,1) if glass else (1,1,1,1)
    MATS.append((t,e,dict(d=col,n=c2_.outputs[0],m=g.outputs[0])));return m
def obj(vs,fs,m,sm=False):
    me=bpy.data.meshes.new('o');me.from_pydata([tuple(v) for v in vs],[],fs);me.update();o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);me.materials.append(m)
    if sm:
        for p in me.polygons:p.use_smooth=True
    return o
def box(m,x0,x1,z0,z1,y0,y1,bev=0):
    vs=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];o=obj(vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
    return o
# y negative = toward the street. wrap everything that crosses the sheet edge
HO=[]
def hole(x0,x1,z0,z1):HO.append((x0,x1,z0,z1))
def wallsheet(ms):
    """ms: list of (z0,z1,material)"""
    for z0,z1,m in ms:
        xs=sorted({0,W,*[a for h in HO for a in h[:2]]});zs=sorted({z0,z1,*[a for h in HO for a in h[2:] if z0<a<z1]});vs=[];fs=[]
        for a,b in zip(xs,xs[1:]):
            for c,d in zip(zs,zs[1:]):
                x,z=(a+b)/2,(c+d)/2
                if any(h[0]<x<h[1] and h[2]<z<h[3] for h in HO):continue
                k=len(vs);vs+=[(a,0,c),(b,0,c),(b,0,d),(a,0,d)];fs.append((k,k+1,k+2,k+3))
        obj(vs,fs,m)
        for h in HO:
            if not(z0<=(h[2]+h[3])/2<z1):continue
            a,b,c,d=h;D=.24;obj([(a,0,c),(a,D,c),(a,D,d),(a,0,d)],[(0,1,2,3)],m);obj([(b,0,c),(b,D,c),(b,D,d),(b,0,d)],[(3,2,1,0)],m);obj([(a,0,d),(b,0,d),(b,D,d),(a,D,d)],[(0,1,2,3)],m);obj([(a,0,c),(b,0,c),(b,D,c),(a,D,c)],[(3,2,1,0)],m)
def glass(x0,x1,z0,z1,y=.2):obj([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],M['glass'])
def frame(x0,x1,z0,z1,m,w=.07,y0=.10,y1=.2,nx=2,nz=2,b=.025):
    box(m,x0,x0+w,z0,z1,y0,y1);box(m,x1-w,x1,z0,z1,y0,y1);box(m,x0,x1,z0,z0+w,y0,y1);box(m,x0,x1,z1-w,z1,y0,y1)
    for i in range(1,nx):x=x0+(x1-x0)*i/nx;box(m,x-b,x+b,z0,z1,y0+.03,y1)
    for i in range(1,nz):z=z0+(z1-z0)*i/nz;box(m,x0,x1,z-b,z+b,y0+.03,y1)
def sash(cx,z0,w,h,wood,trim=None,sill=None,lint='flat',nx=2,nz=4,blind=0):
    x0,x1=cx-w/2,cx+w/2;hole(x0,x1,z0,z0+h);glass(x0,x1,z0,z0+h);frame(x0,x1,z0,z0+h,wood,nx=nx,nz=nz,b=.016);zm=z0+h*.5;box(wood,x0,x1,zm-.035,zm+.035,.07,.2)
    s=sill or trim;box(s,x0-.10,x1+.10,z0-.11,z0,-.13,.1,.01)
    if lint=='flat':box(trim,x0-.14,x1+.14,z0+h,z0+h+.26,-.035,.1,.012)
    if lint=='key':
        box(trim,x0-.16,x1+.16,z0+h,z0+h+.24,-.05,.1,.012);obj([(cx-.09,-.10,z0+h-.02),(cx+.09,-.10,z0+h-.02),(cx+.14,-.10,z0+h+.32),(cx-.14,-.10,z0+h+.32),(cx-.09,.05,z0+h-.02),(cx+.09,.05,z0+h-.02),(cx+.14,.05,z0+h+.32),(cx-.14,.05,z0+h+.32)],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],trim)
    if lint=='sold':
        n=max(5,int((w+.3)/.082))
        for i in range(n):x=x0-.15+(w+.3)*i/n;box(M['arch'],x+.005,x+(w+.3)/n-.005,z0+h,z0+h+.225,-.012,.1,.004)
    if lint=='hood':
        for s_ in(-1,1):box(trim,cx+s_*(w/2+.10)-.10,cx+s_*(w/2+.10)+.10,z0-.02,z0+h+.05,-.07,.1,.012)
        box(trim,x0-.26,x1+.26,z0+h,z0+h+.18,-.10,.1,.01);box(trim,x0-.34,x1+.34,z0+h+.18,z0+h+.27,-.24,.1,.02)
    if blind:box(M['blind'],x0+.07,x1-.07,z0+h*(1-blind),z0+h-.06,.186,.195)
def archfill(cx,w,z,m,trim=None):
    r=w/2;n=18;vs=[];fs=[]
    for i in range(n+1):a=math.pi*i/n;vs+=[(cx-r*math.cos(a),0,z+r*math.sin(a)),(cx-r*math.cos(a),0,z+r+.001),(cx-r*math.cos(a),.24,z+r*math.sin(a))]
    for i in range(n):q=3*i;fs+=[(q,q+3,q+4,q+1),(q,q+2,q+5,q+3)]
    obj(vs,fs,m);k=int(math.pi*r/.085)
    for i in range(k):
        a=math.pi*(i+.5)/k;c,s=math.cos(a),math.sin(a);u=V((-c,0,s));t=V((s,0,c));p=V((cx,0,z));e=[p+u*rr+t*q for rr,q in((r+.005,-.036),(r+.005,.036),(r+.235,.041),(r+.235,-.041))];obj([(v.x,-.02,v.z) for v in e]+[(v.x,.05,v.z) for v in e],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],trim or M['arch'])
def door(cx,w,h,wood,trim,fan=.45,steps=1,pil=1):
    x0,x1=cx-w/2,cx+w/2;hole(x0,x1,0,h+fan);box(wood,x0,x1,.0,h,.14,.2)
    for i in(0,1):
        for z0,z1 in((.18,h*.36),(h*.42,h*.68),(h*.73,h-.12)):
            a=x0+.09+i*(w/2-.02);b=a+w/2-.16;box(wood,a,b,z0,z1,.115,.15,.02)
    if fan:glass(x0,x1,h,h+fan);frame(x0,x1,h,h+fan,wood,nx=3,nz=1,w=.05)
    box(M['brass'],x1-.17,x1-.12,1.0,1.08,.07,.14,.01);box(M['brass'],cx-.13,cx+.13,1.12,1.17,.10,.14,.005)
    if pil:
        for s in(-1,1):
            c=cx+s*(w/2+.17);box(trim,c-.15,c+.15,0,.3,-.13,.1,.01);box(trim,c-.12,c+.12,.3,h+fan+.02,-.09,.1,.01);box(trim,c-.16,c+.16,h+fan+.02,h+fan+.14,-.14,.1,.01)
        box(trim,x0-.36,x1+.36,h+fan+.14,h+fan+.36,-.13,.1,.01);box(trim,x0-.44,x1+.44,h+fan+.36,h+fan+.46,-.34,.1,.02)
    for i in range(steps):box(M['step'],x0-.25,x1+.25,0,.14*(steps-i),-.30*(i+1),.1,.012)
def shop(x0,w,wood,z1=3.05,dr=True,fas=None,trans=1):
    x1=x0+w;hole(x0+.12,x1-.12,.0,z1);sz=.55;d=.95 if dr else 0;a=x0+.12;b=x1-.12-d
    box(wood,a,b,0,sz,.03,.2);n=max(1,round((b-a)/.8))
    for i in range(n):box(wood,a+(b-a)*i/n+.07,a+(b-a)*(i+1)/n-.07,.1,sz-.08,.0,.05,.015)
    box(M['step'],a,b,sz,sz+.05,-.05,.2);glass(a,b,sz+.05,z1);frame(a,b,sz+.05,z1,wood,nx=n if n<4 else 3,nz=1,w=.06,b=.022)
    if trans:box(wood,a,b,z1-.62,z1-.56,.09,.2);[box(wood,a+(b-a)*(i/8)-.012,a+(b-a)*(i/8)+.012,z1-.56,z1,.12,.2) for i in range(1,8)]
    if dr:
        q=b;box(wood,q,x1-.12,0,.62,.14,.2);glass(q,x1-.12,.62,2.15);glass(q,x1-.12,2.25,z1);frame(q+.02,x1-.14,.0,2.2,wood,nx=1,nz=1,w=.11);box(wood,q,x1-.12,2.15,2.25,.1,.2);box(M['brass'],q+.16,q+.19,.95,1.4,.04,.12,.01)
    for x in(x0+.02,x1-.02):
        X0,X1=max(x-.13,0),min(x+.13,W);box(wood,X0,X1,0,z1,-.08,.1,.01);box(wood,X0,X1,z1-.02,z1+.62,-.17,.1,.02)
    f=fas or wood;box(f,x0+.1,x1-.1,z1+.02,z1+.52,-.05,.1);box(wood,x0,x1,z1+.52,z1+.60,-.24,.1,.015);box(wood,x0,x1,z1+.60,z1+.66,-.30,.1,.015)
def band(m,z,h,y,b=.012):box(m,0,W,z,z+h,-y,.1)
def pipe(x,z0=0,z1=W):
    n=10;vs=[];fs=[]
    for z in(z0,z1):
        for i in range(n):a=2*math.pi*i/n;vs.append((x+.055*math.cos(a),-.09+.055*math.sin(a),z))
    for i in range(n):fs.append((i,(i+1)%n,n+(i+1)%n,n+i))
    obj(vs,fs,M['iron'],True)
    for z in np.arange(z0+.6,z1,1.8):box(M['iron'],x-.085,x+.085,z,z+.09,-.16,0,.01)
M={}
def base():
    M.update(glass=mat('glass','plain',(.02,.02,.022),rough=.06,bump=.0,glass=1),brass=mat('brass','plain',(.45,.28,.10),rough=.3,bump=.1),iron=mat('iron','plain',(.045,.045,.05),(.09,.055,.035),rough=.5,bump=.3),step=mat('step','plain',(.34,.32,.30),rough=.75),blind=mat('blind','plain',(.42,.37,.27),rough=.9,bump=.1),
      arch=mat('arch','plain',(.36,.115,.06),(.22,.07,.045),rough=.85),wood_g=mat('wg','plain',(.035,.085,.055),(.02,.05,.035),rough=.38,bump=.15),wood_r=mat('wr','plain',(.19,.022,.022),(.11,.015,.015),rough=.36,bump=.15),wood_b=mat('wb','plain',(.022,.045,.10),(.015,.03,.06),rough=.36,bump=.15),wood_k=mat('wk','plain',(.018,.017,.018),rough=.34,bump=.12),wood_w=mat('ww','plain',(.52,.49,.42),(.36,.33,.28),rough=.55,bump=.2),wood_n=mat('wn','plain',(.15,.075,.035),(.09,.045,.022),rough=.5,bump=.3),gold=mat('gold','plain',(.62,.42,.12),rough=.4,bump=.1),
      stone=mat('stone','plain',(.50,.46,.39),(.36,.33,.28),rough=.8,bump=.45),white=mat('white','plain',(.66,.63,.56),(.54,.51,.45),rough=.7,bump=.2,var=.18))
C=[1.5,4.5,7.5,10.5];Z1=G;Z2=G+F
def s_tenement():
    b=mat('b','brick',(.30,.085,.05),(.17,.05,.035),(.17,.155,.14),bump=.8);t=M['stone'];band(t,G-.18,.18,.07);band(b,Z2-.02,.08,.03)
    for i,c in enumerate(C):
        for z in(Z1,Z2):sash(c,z+.85,1.15,2.0,M['wood_w'],t,lint='sold' if z==Z2 else 'flat',nx=2,nz=4,blind=(.4 if (i+int(z))%3==0 else 0))
    door(C[0],1.05,2.25,M['wood_g'],t,steps=2);sash(C[1],1.0,1.25,2.1,M['wood_w'],t,lint='flat',nz=4);door(C[2],1.05,2.25,M['wood_r'],t,steps=2);sash(C[3],1.0,1.25,2.1,M['wood_w'],t,lint='flat',nz=4);pipe(6.0);return[(0,W,b)]
def s_shops():
    b=mat('b','brick',(.40,.29,.15),(.27,.19,.10),(.20,.18,.155),bump=.8);t=M['white']
    for c in C:
        sash(c,Z1+.75,1.2,2.15,M['wood_w'],t,lint='key',nz=4);sash(c,Z2+.8,1.1,1.95,M['wood_w'],t,lint='sold',nz=4,blind=.35 if c>9 else 0)
    band(t,G-.16,.2,.10);shop(0,6,M['wood_g'],fas=M['wood_g']);shop(6,3,M['wood_r'],fas=M['wood_k'],dr=True);door(C[3],1.0,2.2,M['wood_b'],t,steps=1);pipe(9.05,G);return[(0,W,b)]
def s_stucco():
    w=M['white'];r=mat('r','brick',(.62,.59,.52),(.58,.55,.49),(.30,.28,.24),bw=1.0,bh=.40,mort=.025,bump=1.6,var=.2)
    for c in C:
        sash(c,Z1+.35,1.25,2.75,M['wood_w'],w,lint='hood',nz=4);sash(c,Z2+.7,1.15,2.1,M['wood_w'],w,lint='key',nz=4)
    band(w,G-.30,.30,.16);band(w,G-.05,.09,.30);band(w,Z2-.02,.14,.08)
    for c in(C[0],C[2]):
        door(c,1.15,2.45,M['wood_k'],w,fan=.6,steps=3,pil=0)
        for s in(-1,1): # round columns
            x=c+s*1.0;n=20;pr=[(.24,0),(.24,.12),(.19,.2),(.185,1.4),(.155,3.2),(.17,3.22),(.23,3.34),(.24,3.45)];vs=[];fs=[]
            for i in range(n):a=2*math.pi*i/n;vs+=[(x+q*math.cos(a),-.32+q*math.sin(a),z) for q,z in pr]
            for i in range(n):
                for j in range(len(pr)-1):fs.append((i*len(pr)+j,((i+1)%n)*len(pr)+j,((i+1)%n)*len(pr)+j+1,i*len(pr)+j+1))
            obj(vs,fs,w,True)
        box(w,c-1.32,c+1.32,3.45,3.85,-.62,.1,.015);box(w,c-1.42,c+1.42,3.85,3.98,-.74,.1,.02)
    for c in(C[1],C[3]):sash(c,1.0,1.3,2.35,M['wood_w'],w,lint='key',nz=4)
    return[(0,G,r),(G,W,w)]
def s_office():
    st=mat('st','brick',(.46,.42,.35),(.38,.35,.29),(.17,.155,.13),bw=1.15,bh=.45,mort=.022,bump=1.3,var=.3);t=M['stone'];g=mat('gr','brick',(.10,.10,.11),(.075,.075,.085),(.03,.03,.032),bw=1.0,bh=.6,mort=.012,rough=.3,bump=.8)
    for c in C:
        sash(c,Z1+.6,1.5,2.5,M['iron'],t,lint='hood' if c in(C[1],C[2]) else 'key',nx=3,nz=4);sash(c,Z2+.65,1.5,2.3,M['iron'],t,lint='flat',nx=3,nz=4)
        x=c;hole(x-1.0,x+1.0,.55 if c!=C[1] else 0,3.95);archfill(x,2.0,2.95,st,t);
        if c!=C[1]:glass(x-1,x+1,.55,3.95);frame(x-1,x+1,.55,3.95,M['iron'],nx=4,nz=5,b=.02);box(t,x-1.1,x+1.1,.42,.55,-.12,.1,.01)
        else:glass(x-1,x+1,2.4,3.95);frame(x-1,x+1,2.4,3.95,M['iron'],nx=4,nz=2,b=.02);box(M['wood_n'],x-1,x+1,0,2.4,.13,.2);[box(M['wood_n'],x+a,x+a+.8,z,z+zz,.10,.14,.02) for a in(-.92,.12) for z,zz in((.2,.8),(1.15,1.1))];box(M['brass'],x-.12,x-.07,.9,1.5,.03,.12,.01);box(M['brass'],x+.07,x+.12,.9,1.5,.03,.12,.01)
    for x in(0,3,6,9,12):box(t,max(0,x-.2),min(W,x+.2),G,W,-.11,.1,.01)
    band(t,G-.35,.35,.14);band(t,G-.06,.10,.30);band(t,Z2-.06,.16,.14);return[(0,1.0,g),(1.0,G,st),(G,W,st)]
def s_deco():
    c0=mat('t','brick',(.48,.42,.31),(.43,.375,.28),(.25,.22,.17),bw=.6,bh=.3,mort=.008,rough=.42,bump=.5,var=.22);bk=mat('bk','plain',(.022,.022,.028),rough=.14,bump=.05);gn=mat('gn','plain',(.03,.16,.14),(.02,.10,.09),rough=.3,bump=.1);t=M['stone']
    for i,c in enumerate(C):
        for z in(Z1,Z2):
            hole(c-.95,c+.95,z+.7,z+3.0);glass(c-.95,c+.95,z+.7,z+3.0);frame(c-.95,c+.95,z+.7,z+3.0,M['iron'],nx=4,nz=5,w=.05,b=.014);box(gn,c-.95,c+.95,z-.55 if z>Z1 else z,z+.62,-.02,.1)
            for k in range(5):x=c-.72+k*.36;box(M['gold'],x-.035,x+.035,z+.02,z+.58-.09*abs(k-2),-.07,.0,.008)
            box(M['gold'],c-.95,c+.95,z+.62,z+.68,-.05,.1)
        for s in(-1,1):box(c0,c+s*1.2-.12,c+s*1.2+.12,G,W,-.13,.1,.01)
    for x in(0,3,6,9,12):
        for q,y in((.26,.18),(.14,.27)):box(c0,max(0,x-q),min(W,x+q),G-.4,W,-y,.1,.01)
    for x0,w in((0,6),(6,6)):
        hole(x0+.4,x0+w-.4,0,3.3);a,b=x0+.4,x0+w-.4;m=(a+b)/2;glass(a,m-.8,.5,3.3);glass(m+.8,b,.5,3.3);glass(m-.8,m+.8,0,3.3);box(bk,a,m-.8,0,.5,.0,.2);box(bk,m+.8,b,0,.5,.0,.2);frame(a,m-.8,.5,3.3,M['brass'],nx=2,nz=1,w=.05);frame(m+.8,b,.5,3.3,M['brass'],nx=2,nz=1,w=.05);frame(m-.8,m+.8,0,3.3,M['brass'],nx=2,nz=1,w=.07);box(M['brass'],m-.8,m+.8,2.4,2.46,.08,.2);[box(M['brass'],m+s*.12-.02,m+s*.12+.02,.8,1.7,.02,.1,.008) for s in(-1,1)]
        for k in range(4):box(M['gold'],x0+.2,x0+w-.2,3.55+k*.17,3.60+k*.17,-.07-.02*k,.1,.006)
    band(bk,4.25,.5,.16);return[(0,G,bk),(G,W,c0)]
def s_factory():
    b=mat('b','brick',(.19,.075,.05),(.105,.045,.035),(.085,.078,.072),bump=.9,var=.5);
    for x in(0,4,8,12):box(b,max(0,x-.36),min(W,x+.36),0,W,-.16,.1)
    for c in(2,6,10):
        for z,h in((Z1+.5,2.0),(Z2+.5,2.0)):
            x0,x1=c-1.25,c+1.25;hole(x0,x1,z,z+h+.55);r=(x1-x0);glass(x0,x1,z,z+h+.55);frame(x0,x1,z,z+h+.55,M['iron'],nx=6,nz=6,w=.05,b=.014);n=20;vs=[];fs=[]
            for i in range(n+1):t=-1+2*i/n;zz=z+h+.55*(1-t*t);vs+=[(c+t*1.25,0,zz),(c+t*1.25,0,z+h+.56),(c+t*1.25,.24,zz)]
            for i in range(n):q=3*i;fs+=[(q,q+3,q+4,q+1),(q,q+2,q+5,q+3)]
            obj(vs,fs,b);box(M['stone'],x0-.1,x1+.1,z-.14,z,-.12,.1,.01)
            for i in range(26):t=-1+2*(i+.5)/26;zz=z+h+.55*(1-t*t);box(M['arch'],c+t*1.25-.042,c+t*1.25+.042,zz+.01,zz+.23,-.02,.05,.004)
    hole(4.6,7.4,0,3.6);box(M['wood_n'],4.6,7.4,0,3.6,.12,.2);[box(M['wood_n'],4.62+i*.235,4.62+i*.235+.215,0,3.58,.10,.13,.006) for i in range(12)];[box(M['iron'],4.6,7.4,z,z+.11,.06,.12) for z in(.5,1.9,3.2)];box(M['iron'],4.5,7.5,3.6,3.85,-.06,.1)
    for c in(2,10):hole(c-1.25,c+1.25,1.3,3.7);glass(c-1.25,c+1.25,1.3,3.7);frame(c-1.25,c+1.25,1.3,3.7,M['iron'],nx=6,nz=6,w=.05,b=.014);box(M['stone'],c-1.35,c+1.35,1.16,1.3,-.12,.1,.01);box(M['stone'],c-1.4,c+1.4,3.7,3.98,-.03,.1,.01)
    band(b,G-.2,.24,.10);pipe(3.4);pipe(8.7,G);return[(0,W,b)]
def s_warehouse():
    b=mat('b','brick',(.34,.20,.10),(.21,.12,.065),(.15,.135,.115),bump=.9,var=.45);t=M['stone']
    for c in(1.5,10.5):
        for z in(Z1,Z2):hole(c-.6,c+.6,z+.8,z+2.9);glass(c-.6,c+.6,z+.8,z+2.9);frame(c-.6,c+.6,z+.8,z+2.9,M['iron'],nx=3,nz=6,w=.05,b=.013);archfill(c,1.2,z+2.3,b);box(t,c-.72,c+.72,z+.68,z+.8,-.1,.1,.01)
    for z in(0,Z1,Z2): # loading bays
        for c in(4.5,7.5):
            if z==0:hole(c-1.05,c+1.05,0,3.5);archfill(c,2.1,2.45,b);h=3.5
            else:hole(c-.85,c+.85,z+.1,z+2.8);h=z+2.8;box(t,c-1,c+1,z-.02,z+.1,-.25,.1,.01)
            w=1.05 if z==0 else .85;z0=z if z==0 else z+.1;box(M['wood_g'] if c<5 else M['wood_n'],c-w,c+w,z0,h,.12,.2);[box(M['wood_g'] if c<5 else M['wood_n'],c-w+.02+i*(2*w/8),c-w+(i+1)*(2*w/8)-.01,z0,h,.10,.13,.006) for i in range(8)];[box(M['iron'],c-w,c+w,q,q+.09,.07,.12) for q in(z0+.35,h-.6)];box(M['iron'],c-.02,c+.02,z0,h,.08,.12)
    for c in(1.5,10.5):hole(c-.6,c+.6,1.2,3.3);glass(c-.6,c+.6,1.2,3.3);frame(c-.6,c+.6,1.2,3.3,M['iron'],nx=3,nz=6,w=.05,b=.013);archfill(c,1.2,2.7,b);box(t,c-.72,c+.72,1.08,1.2,-.1,.1,.01)
    band(t,G-.12,.18,.06);[box(M['iron'],x-.16,x+.16,z,z+.32,-.03,.05,.05) for x in(3,9) for z in(G+3.0,W-.5)];return[(0,W,b)]
def s_slum():
    p=mat('p','plain',(.33,.29,.23),(.20,.17,.135),rough=.92,bump=.9,var=.55);b=mat('b','brick',(.27,.11,.07),(.17,.075,.05),(.16,.145,.125),bump=1.,var=.5);t=M['wood_n'];rnd=random.Random(5)
    for i,c in enumerate(C):
        for z in(Z1,Z2):
            sash(c+rnd.uniform(-.12,.12),z+.8+rnd.uniform(-.06,.1),1.0,1.7,M['wood_n'] if i%2 else M['wood_g'],M['stone'],lint='sold',nx=2,nz=3,blind=.5 if rnd.random()<.4 else 0)
    door(C[0],.95,2.1,M['wood_n'],t,fan=.3,pil=0);sash(C[1],1.0,1.1,1.8,M['wood_n'],M['stone'],lint='sold',nz=3);hole(C[2]-.55,C[2]+.55,1.0,2.7);[box(M['wood_n'],C[2]-.62,C[2]+.62,1.0+k*.29,1.24+k*.29+rnd.uniform(-.02,.02),.02,.07,.006) for k in range(6)];door(C[3],.95,2.1,M['wood_b'],t,fan=0,pil=0)
    # plaster fallen off the brick
    for k in range(26):
        x,z,r=rnd.uniform(.6,11.4),rnd.uniform(.2,11.4),rnd.uniform(.25,.95);n=22;a0=rnd.random()*6;vs=[(x+r*(.7+.3*math.sin(a0+3*a)+.18*math.sin(7*a+k))*math.cos(a)*1.25,-.016,z+r*(.7+.3*math.sin(a0+3*a)+.18*math.sin(7*a+k))*math.sin(a)) for a in[2*math.pi*i/n for i in range(n)]]
        vs=[(min(max(v[0],0),W),v[1],min(max(v[2],0),W)) for v in vs]
        if all(not(h[0]-.12<v[0]<h[1]+.12 and h[2]-.15<v[2]<h[3]+.28) for v in vs for h in HO):obj(vs,[tuple(range(n))],b)
    pipe(3.0);pipe(9.1);[box(M['iron'],0,W,z,z+.03,-.05,0) for z in(G+.2,)];return[(0,W,p)]
S=dict(tenement=s_tenement,shops=s_shops,stucco=s_stucco,office=s_office,deco=s_deco,factory=s_factory,warehouse=s_warehouse,slum=s_slum)
def shoot(n,res=1024,smp=20):
    global HO;reset();HO=[];MATS.clear();M.clear();base();random.seed(3);wallsheet(S[n]());sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=smp;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;sc.render.resolution_x=sc.render.resolution_y=res;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='PNG';sc.cycles.filter_width=1.1
    cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=W;o=bpy.data.objects.new('c',cd);o.location=(W/2,-9,W/2);o.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(o);sc.camera=o
    for k in'dnm':
        for t,e,q in MATS:t.links.new(q[k],e.inputs[0])
        if k!='d':sc.cycles.samples=10
        sc.render.filepath=f'{n}_{k}.png';bpy.ops.render.render(write_still=True)
    from PIL import Image
    d=np.array(Image.open(f'{n}_d.png').convert('RGB')).astype(float)/255;d=np.where(d<.0031308,d*12.92,1.055*np.maximum(d,1e-6)**(1/2.4)-.055);m=np.array(Image.open(f'{n}_m.png').convert('L'));Image.fromarray(np.dstack([(d*255+.5).clip(0,255).astype(np.uint8),m])).save(f'{n}.png')
if __name__=='__main__':
    for n in(sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else S):shoot(n,int(sys.argv[2]) if len(sys.argv)>2 else 1024);print(n,flush=True)
