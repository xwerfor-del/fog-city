import bpy,bmesh,math,sys,random
from mathutils import Vector as V,Matrix
random.seed(4)
def reset():bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c,metal=0,rough=.5,em=None,es=0,bump=0,scale=20,wear=None,trans=0,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['Coat Weight'].default_value=coat
    if PROC:
        nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=scale;nz.inputs['Detail'].default_value=8;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],nz.inputs['Vector'])
        if bump:bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.02;t.links.new(nz.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
        r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.7;r.inputs[3].default_value=max(.05,rough-.14);r.inputs[4].default_value=min(1,rough+.22);t.links.new(nz.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness'])
        if wear:
            g=t.nodes.new('ShaderNodeNewGeometry');cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.47;cr.color_ramp.elements[1].position=.56;n2=t.nodes.new('ShaderNodeMath');n2.operation='MULTIPLY_ADD';n2.inputs[1].default_value=.18;t.links.new(nz.outputs['Fac'],n2.inputs[0]);s_=t.nodes.new('ShaderNodeMath');s_.operation='SUBTRACT';s_.inputs[1].default_value=.09;t.links.new(g.outputs['Pointiness'],s_.inputs[0]);t.links.new(s_.outputs[0],n2.inputs[2]);t.links.new(n2.outputs[0],cr.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(*wear,1);t.links.new(cr.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
    return m
def obj(n,vs,fs,m,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(v) for v in vs],[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(m)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return o
def lathe(n,pr,m,seg=48,f=None):
    vs=[];fs=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for j,(r,z) in enumerate(pr):
            p=V((r*math.cos(a),r*math.sin(a),z));vs.append(f(p,a,j) if f else p)
    k=len(pr)
    for i in range(seg):
        for j in range(k-1):fs.append((i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+j+1,i*k+j+1))
    return obj(n,vs,fs,m)
def tube(n,pts,r,m,seg=8,cap=True):
    vs=[];fs=[];N=len(pts);up=V((0,0,1))
    for i,p in enumerate(pts):
        t=(pts[min(N-1,i+1)]-pts[max(0,i-1)]).normalized();a=t.cross(up)
        if a.length<.1:a=t.cross(V((1,0,0)))
        a.normalize();b=t.cross(a);rr=r(i/(N-1)) if callable(r) else r
        for k in range(seg):q=2*math.pi*k/seg;vs.append(p+(a*math.cos(q)+b*math.sin(q))*rr)
    for i in range(N-1):
        for k in range(seg):fs.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    if cap:fs+= [tuple(range(seg))[::-1],tuple((N-1)*seg+k for k in range(seg))]
    return obj(n,vs,fs,m)
def torus(n,R,r,m,M=None,a=56,b=12):
    vs=[];fs=[]
    for i in range(a):
        u=2*math.pi*i/a
        for j in range(b):w=2*math.pi*j/b;p=V(((R+r*math.cos(w))*math.cos(u),(R+r*math.cos(w))*math.sin(u),r*math.sin(w)));vs.append(M@p if M else p)
    for i in range(a):
        for j in range(b):fs.append((i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b))
    return obj(n,vs,fs,m)
def ball(n,c,r,m,seg=24,sq=(1,1,1)):
    o=lathe(n,[(r*math.sin(math.pi*i/(seg//2)),-r*math.cos(math.pi*i/(seg//2))) for i in range(seg//2+1)],m,seg);o.data.transform(Matrix.Translation(c)@Matrix.Diagonal((*sq,1)));return o
def bevel(o,w=.012,s=3):
    q=o.modifiers.new('b','BEVEL');q.width=w;q.segments=s;q.limit_method='ANGLE';q.angle_limit=.6;return o
RY=lambda a:Matrix.Rotation(a,4,'Y');RX=lambda a:Matrix.Rotation(a,4,'X');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda x,y,z:Matrix.Translation((x,y,z))
# all objects face -Y (toward the camera)
def crow(H):
    br=mat('brass',(.72,.43,.15),1,.26,bump=.12,scale=14,wear=(.98,.76,.4));bk=mat('feather',(.012,.013,.02),0,.36,bump=.25,scale=60,coat=.5);W=mat('white',(.93,.9,.82),0,.12,coat=1);I=mat('iris',(.05,.32,.75),0,.1,em=(.1,.5,1),es=.85 if PROC else 1.0,coat=1);P=mat('pupil',(.0,.0,.002),0,.05,coat=1)
    F=RX(math.pi/2)
    ball('eye',(0,0,0),.40,W,40 if H else 20)
    # iris: a ring of thin blades standing on the ball
    n=46 if H else 22
    for i in range(n):
        a=2*math.pi*i/n;d=math.pi/n*.86;vs=[]
        for r_,da in((.095,-d*.7),(.21,-d),(.21,d),(.095,d*.7)):q=a+da;x,z=r_*math.cos(q),r_*math.sin(q);vs.append((x,-math.sqrt(max(.0,.405**2-x*x-z*z))-.006-.006*(i%2),z))
        obj('i',vs,[(0,1,2,3)],I)
    lathe('limb',[(.205,-.0),(.222,.012),(.236,0)],P,40).data.transform(TR(0,-.345,0)@F)
    o=ball('pup',(0,0,0),.1,P,24,(.42,1,1.15));o.data.transform(TR(0,-.34,0)@Matrix.Diagonal((1,.75,1,1)))
    torus('ring',.44,.055,br,F,72 if H else 28,14 if H else 7);torus('ring2',.50,.022,br,TR(0,.04,0)@F,72 if H else 28,8 if H else 5)
    for k in range(12):
        a=2*math.pi*k/12;ball('rv',(.44*math.cos(a),-.055,.44*math.sin(a)),.017,br,8)
    for a in(math.radians(90),math.radians(210),math.radians(330)): # talons over the glass
        pts=[V((math.cos(a)*r_,y,math.sin(a)*r_)) for r_,y in((.50,.02),(.50,-.12),(.44,-.25),(.36,-.33),(.27,-.375))];pp=[]
        for i in range(len(pts)-1):
            for t in range(4 if H else 2):pp.append(pts[i].lerp(pts[i+1],t/(4 if H else 2)))
        pp.append(pts[-1]);tube('tal',pp,lambda t:.05*(1-t)**.8+.006,br,10 if H else 6)
    fan=[-78,-58,-38,-18,0,18,38,58,78]
    for k,g in enumerate(fan): # feathers behind
        L=.92-.0028*abs(g)*1.2;a=math.radians(90+g);d=V((math.cos(a),0,math.sin(a)));s_=V((-math.sin(a),0,math.cos(a)));N=18 if H else 6;vs=[];fs=[]
        for i in range(N+1):
            t=i/N;w=.105*math.sin(math.pi*min(1,t*.93+.07)**.62)**.8;c=d*(.36+L*t*.86)+V((0,.10+.02*(k%2)+.12*t*t,0));j=.012*random.random() if H else 0
            for u in(-1,-.5,0,.5,1):vs.append(c+s_*(w*u)*(1-j*6*(abs(u)==1))+V((0,.035*u*u,0))-d*(.09*abs(u)*(1-t)))
        for i in range(N):
            for q in range(4):fs.append((i*5+q,i*5+q+1,(i+1)*5+q+1,(i+1)*5+q))
        o=obj('fe',vs,fs,bk);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.006
        tube('quill',[d*(.36+L*t*.86)+V((0,.085+.02*(k%2)+.12*t*t,0)) for t in[i/6 for i in range(7)]],lambda t:.011*(1-t)+.002,bk,5)
def coat(H):
    cl=mat('cloth',(.030,.026,.038),0,.82,bump=.35,scale=160);bd=mat('band',(.13,.02,.2),0,.3,bump=.1,scale=60,coat=.3);gl=mat('void',(.25,.08,.8),0,.6,em=(.42,.16,1),es=2.4 if PROC else 1.6);br=mat('brass',(.72,.43,.15),1,.26,wear=(.98,.76,.4));li=mat('lining',(.10,.015,.17),0,.35,coat=.3)
    S=72 if H else 24
    def hat(p,a,j):
        x,y,z=p
        if z>.13:
            pin=max(0,1-abs(x)/.16)*(1 if y<0 else .35);z-=.075*pin*max(0,(z-.2)/.16);x*=1-.16*max(0,-y/.3)*max(0,(z-.12)/.2)
        else:z+=.075*(abs(x)/.5)**2.2-.05*(max(0,-y)/.5)**2
        return V((x*.93,y*1.08,z))
    pr=[(0,.36),(.10,.365),(.20,.352),(.255,.315),(.275,.25),(.285,.15),(.29,.075),(.305,.045),(.36,.028),(.43,.022),(.50,.026),(.505,.012),(.43,.004),(.30,.012),(.27,.05),(.26,.2),(0,.3)]
    h=lathe('hat',pr,cl,S,hat);b_=lathe('bandm',[(.289,.06),(.297,.062),(.292,.128),(.284,.13)],bd,S,lambda p,a,j:V((p.x*.95,p.y*1.10,p.z)))
    M=TR(0,0,.40)@RY(.14)@RX(-.06)
    for o in(h,b_):o.data.transform(M)
    # raised collar and shoulders with nobody inside
    N=40 if H else 14;R_=[(.20,.24,.02),(.235,.17,.0),(.215,.06,.0),(.235,-.04,0),(.33,-.14,0),(.47,-.24,.0),(.565,-.38,.0),(.60,-.60,0)];vs=[];fs=[]
    for i in range(N+1):
        a=math.radians(-90+26+ (360-52)*i/N);op=1-abs(2*i/N-1)
        for j,(r_,z,_) in enumerate(R_):
            sx=1 if j<4 else 1.08;sy=.86 if j<4 else .56;front=max(0,-math.sin(a));fl=.10*(j<2)*(1-op)**2;x=math.cos(a)*r_*sx+math.copysign(fl,math.cos(a));y=math.sin(a)*r_*sy-(.10*(1-op)**2 if j<3 else 0);vs.append(V((x,y,z-.10*(1-op)*(j<2)-(.02*math.sin(a*7) if j>6 else 0))))
    k=len(R_)
    for i in range(N):
        for j in range(k-1):fs.append((i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1))
    o=obj('coat',vs,fs,cl);o.data.materials.append(li);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.03;so.offset=-1;so.material_offset=1
    for s_ in(-1,1): # lapels
        vs=[V((s_*.10,-.235,.10)),V((s_*.30,-.27,-.02)),V((s_*.27,-.30,-.12)),V((s_*.34,-.30,-.17)),V((s_*.06,-.36,-.60)),V((s_*.02,-.33,-.58))];o=obj('lap',vs,[(0,1,2,5),(2,3,4,5)],cl,False);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.022;bevel(o,.006,2)
    for z in(-.40,-.52):ball('btn',(.13,-.345,z),.026,br,12,(1,.5,1))
    # the hollow: nobody, only two slits of light and cold smoke
    dk=mat('hollow',(.004,.002,.008),0,.9);ball('void',(0,.02,.14),.19,dk,24 if H else 12,(1,.72,1.35))
    for s_ in(-1,1):
        N=8;vs=[];fs=[]
        for i in range(N+1):t=i/N;w=.026*math.sin(math.pi*t)**.7+.0008;x=s_*(.030+.095*t);z=.235+.030*t;y=-.128-.012*(1-t)+.028*t;vs+=[V((x,y,z+w*.75)),V((x,y-.004,z-w*.55))]
        for i in range(N):fs.append((2*i,2*i+1,2*i+3,2*i+2))
        obj('eye',vs,fs,gl)
def fist(H):
    ir=mat('iron',(.085,.083,.088),1,.38,bump=.45,scale=22,wear=(.62,.56,.5));ht=mat('hot',(1,.18,.03),0,.4,em=(1,.17,.03),es=2.6 if PROC else 2);br=mat('brass',(.72,.43,.15),1,.26,wear=(.98,.76,.4));F=RX(math.pi/2)
    for i,x in enumerate((-.42,-.14,.14,.42)):
        z=.10+.055*(1-(x/.42)**2);torus('r',.150,.052,ir,TR(x,0,z)@F@Matrix.Diagonal((.93,1.05,2.0,1)),44 if H else 18,14 if H else 7)
        # piston head on each knuckle
        lathe('p',[(0,.40),(.055,.40),(.088,.375),(.092,.33),(.07,.32),(.07,.27),(.10,.262),(.105,.20),(.08,.17)],ir,28 if H else 12).data.transform(TR(x,0,z-.02));lathe('ph',[(.074,.268),(.0745,.322)],ht,28 if H else 12).data.transform(TR(x,0,z-.02)@Matrix.Diagonal((1.02,1.02,1,1)))
        lathe('pc',[(0,.408),(.03,.406),(.036,.398)],ht,20 if H else 8).data.transform(TR(x,0,z-.02))
    pts=[V((x,0,-.20-.05*math.cos(x*3.3))) for x in[-.52+1.04*i/16 for i in range(17)]];tube('bar',pts,.062,ir,14 if H else 7)
    for x in(-.46,-.16,.16,.46):tube('post',[V((x,0,-.24)),V((x*.97,0,-.08)),V((x*.95,0,.0))],.05,ir,12 if H else 6)
    for s_ in(-1,1):
        ball('end',(s_*.54,0,-.17),.085,br,18 if H else 8);torus('er',.085,.016,br,TR(s_*.54,0,-.17)@RY(math.pi/2),24 if H else 10,6)
        pts=[V((s_*(.54+.045*math.sin(t*3)),-.02,-.17+.40*t)) for t in[q/10 for q in range(11)]];tube('pipe',pts,.022,br,8)
    for i in range(9):ball('rv',(-.44+.11*i,-.062,-.205-.05*math.cos((-.44+.11*i)*3.3)),.016,br,8)
def wire(H):
    br=mat('brass',(.72,.43,.15),1,.24,bump=.12,scale=14,wear=(.98,.76,.4));go=mat('wire',(1,.62,.18),1,.2,em=(1,.55,.12),es=.35 if PROC else .5);st=mat('steel',(.42,.43,.46),1,.24,bump=.2,scale=26,wear=(.85,.85,.88));wd=mat('wood',(.12,.045,.02),0,.4,bump=.3,scale=30,coat=.5)
    T=TR(-.10,0,.12)@RZ(.35)@RY(math.pi/2+.0)
    s_=48 if H else 20
    for z in(-.30,.30):lathe('fl',[(0,z-.03),(.30,z-.03),(.37,z-.022),(.385,z),(.37,z+.022),(.30,z+.03),(0,z+.03)],br,s_).data.transform(T);torus('fr',.30,.012,br,T@TR(0,0,z+math.copysign(.034,z)),s_,6)
    for z in(-.35,.35):lathe('nut',[(0,z+math.copysign(.05,z)),(.05,z+math.copysign(.05,z)),(.07,z)],wd,16).data.transform(T)
    if PROC:
        for l,R_ in enumerate((.235,.262,.285)):
            N=620;L=.26;tube('w',[T@V((R_*math.cos(t*2*math.pi*15),R_*math.sin(t*2*math.pi*15),(-L+2*L*t)*(1 if l%2 else -1)*.96)) for t in[i/N for i in range(N+1)]],.0125,go,6)
    else:
        pr=[];n=15 if H else 9
        for i in range(n):z=-.265+.53*i/n;pr+=[(.262,z),(.288,z+.265/n)]
        lathe('w',[(.2,-.27)]+pr+[(.2,.27)],go,s_).data.transform(T)
    # loose end with a three-pronged hook
    a=T@V((.27,0,.18));ctl=[a,a+V((.16,-.22,.10)),V((.44,-.30,.12)),V((.52,-.26,-.10)),V((.46,-.22,-.20))];pp=[]
    n=30 if H else 10
    for i in range(n+1):
        t=i/n;q=[c.copy() for c in ctl]
        while len(q)>1:q=[q[k].lerp(q[k+1],t) for k in range(len(q)-1)]
        pp.append(q[0])
    tube('loose',pp,.014,go,8 if H else 5);e=pp[-1];tube('sh',[e+V((0,0,.02)),e+V((0,0,-.30))],.030,st,12 if H else 6);torus('eye',.042,.013,st,TR(*(e+V((0,0,.03))))@RX(math.pi/2),18,6)
    for k in range(3):
        an=k*2*math.pi/3+.5;d=V((math.cos(an),math.sin(an),0));N=14 if H else 7;pts=[]
        for i in range(N+1):th=math.pi*1.06*i/N;pts.append(e+V((0,0,-.30))+d*(.125-.125*math.cos(th))+V((0,0,-.13*math.sin(th)+(.07*max(0,i/N-.7)/.3))))
        tube('pr',pts,lambda t:.027*(1-t)**.6+.003,st,10 if H else 6)
        q=pts[-3];obj('barb',[q,q-d*.055+V((0,0,-.045)),q+V((0,0,-.035))],[(0,1,2)],st).modifiers.new('s','SOLIDIFY').thickness=.012
def step(H):
    br=mat('brass',(.74,.46,.17),1,.22,bump=.1,scale=12,wear=(1,.8,.45));wd=mat('wood',(.11,.035,.016),0,.32,bump=.25,scale=26,coat=.8);bk=mat('black',(.012,.012,.012),0,.22,coat=.6);gl=mat('echo',(.1,.9,.55),0,.5,em=(.12,1,.55),es=1.0 if PROC else 1.3);S=80 if H else 28
    def petal(p,a,j):
        k=(j/11)**3;s_=1+.085*k*abs(math.sin(a*4.5));return V((p.x*s_,p.y*s_,p.z-.05*k*abs(math.sin(a*4.5))))
    pr=[(.030+.40*(t**2.6),.62*t+.02*math.sin(t*3)) for t in[i/11 for i in range(12)]];M=TR(.02,.10,.02)@RX(math.radians(62))@RZ(.2)
    M=TR(.0,.18,.05)@Matrix.Rotation(math.radians(58),4,'X')
    o=lathe('horn',pr,br,S,petal);o.data.transform(M);o.modifiers.new('s','SOLIDIFY').thickness=.012
    # glow deep in the throat, as rings of sound
    for t in(.34,.52,.70):r_=.030+.40*t**2.6;torus('snd',r_*.93,.0075 if PROC else .012,gl,M@TR(0,0,.62*t+.045),S,6)
    ball('th',M@V((0,0,.12)),.055,gl,16)
    el=[M@V((0,0,.0)),M@V((0,0,-.10)),V((0,.30,-.06)),V((0,.30,-.22)),V((0,.22,-.30))];pp=[]
    for i in range(17):
        t=i/16;q=[c.copy() for c in el]
        while len(q)>1:q=[q[k].lerp(q[k+1],t) for k in range(len(q)-1)]
        pp.append(q[0])
    tube('elb',pp,.034,br,14 if H else 7)
    def bx(n,c,s_,m,b):
        x,y,z=[q/2 for q in s_];vs=[(a*x+c[0],d*y+c[1],e*z+c[2]) for a in(-1,1) for d in(-1,1) for e in(-1,1)];o=obj(n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False);return bevel(o,b,3 if H else 1)
    bx('box',(0,.02,-.42),(.70,.62,.20),wd,.03);bx('b2',(0,.02,-.535),(.78,.70,.05),wd,.015);bx('pl',(0,-.295,-.42),(.26,.012,.09),br,.004)
    lathe('disc',[(0,-.30),(.24,-.30),(.25,-.306),(.25,-.314),(0,-.314)],bk,S).data.transform(TR(-.02,-.02,0))
    for r_ in(.10,.14,.18,.22):torus('gr',r_,.0016,bk,TR(-.02,-.02,-.2995),S,4)
    lathe('lab',[(0,-.2985),(.07,-.2985),(.072,-.30)],gl,24).data.transform(TR(-.02,-.02,0))
    tube('crk',[V((.35,.02,-.42)),V((.44,.02,-.42)),V((.44,-.10,-.36)),V((.53,-.10,-.36))],.014,br,8);ball('kn',(.55,-.10,-.36),.032,wd,14)
def medal(H):
    br=mat('brass',(.62,.37,.13),1,.3,bump=.25,scale=20,wear=(.98,.76,.4));dk=mat('dark',(.05,.035,.03),1,.5,bump=.3);F=RX(math.pi/2);S=96 if H else 32
    lathe('d',[(0,.03),(.40,.03),(.41,.055),(.50,.055),(.52,.03),(.52,-.03),(.50,-.05),(0,-.05)],br,S).data.transform(F)
    for R_ in(.455,):
        for i in range(36):a=i*math.pi/18;ball('dot',(R_*math.cos(a),-.055,R_*math.sin(a)),.014,br,8)
    torus('i1',.36,.010,br,TR(0,-.034,0)@F,S,6)
    for i in range(12): # clock hours
        a=i*math.pi/6;d=V((math.cos(a),0,math.sin(a)));tube('h',[d*.27+V((0,-.034,0)),d*.335+V((0,-.034,0))],.013 if i%3 else .02,br,6)
    for a,l,w in((math.radians(62),.25,.02),(math.radians(118),.18,.026)):d=V((math.cos(a),0,math.sin(a)));tube('hd',[d*-.05+V((0,-.045,0)),d*l*.6+V((0,-.045,0)),d*l+V((0,-.045,0))],lambda t:w*(1-t*.85),dk,6)
    ball('c',(0,-.045,0),.035,br,14)
ALL=dict(crow=crow,coat=coat,fist=fist,wire=wire,step=step,medal=medal);COL=dict(crow=(.25,.55,1),coat=(.5,.25,1),fist=(1,.22,.08),wire=(1,.62,.18),step=(.15,1,.55),medal=(1,.7,.35))
def area(loc,E,c,size,tgt=(0,0,0)):
    d=bpy.data.lights.new('a','AREA');d.energy=E;d.color=c;d.size=size;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;bpy.context.collection.objects.link(o)
if __name__=='__main__':
    mode=sys.argv[1];names=sys.argv[2].split(',') if len(sys.argv)>2 else list(ALL)
    for n in names:
        PROC=mode=='img';reset();ALL[n](PROC)
        sc=bpy.context.scene
        if PROC:
            sc.render.engine='CYCLES';sc.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 160;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=int(sys.argv[4]) if len(sys.argv)>4 else 768;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy'
            w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.035,1)
            c=COL[n];area((-2.2,-2.4,2.6),190,(1,.86,.68),1.3);area((2.6,1.4,1.2),300,c,1.2);area((-2.4,1.8,.2),170,c,1.0);area((.4,-3,-1.6),26,(.5,.6,1),2.4);area((0,.6,3),70,(1,.95,.9),.8)
            cd=bpy.data.cameras.new('c');cd.lens=85;o=bpy.data.objects.new('c',cd);tg=dict(crow=(0,0,.26),coat=(0,0,.06),fist=(0,0,.12),wire=(.10,0,-.04),step=(.04,0,-.06)).get(n,(0,0,0));dist=dict(crow=4.3,coat=3.9,fist=3.7,wire=3.6,step=3.8,medal=3.1)[n];az=dict(crow=-.24,coat=-.32,fist=-.42,wire=-.25,step=-.42,medal=0)[n];ele=dict(crow=.08,coat=.10,fist=.24,wire=.20,step=.24,medal=0)[n]
            o.location=(tg[0]+dist*math.sin(az)*math.cos(ele),-dist*math.cos(az)*math.cos(ele),tg[2]+dist*math.sin(ele));o.rotation_euler=(V(tg)-o.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o;sc.render.filepath=f'/home/claude/alley/relic/{n}.png';bpy.ops.render.render(write_still=True)
        else:
            for o in list(bpy.data.objects):
                bpy.context.view_layer.objects.active=o;o.select_set(True)
                for q in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=q.name)
                o.select_set(False)
            by={}
            for o in bpy.data.objects:by.setdefault(o.data.materials[0].name,[]).append(o)
            for k,v in by.items():
                bpy.ops.object.select_all(action='DESELECT')
                for o in v:o.select_set(True)
                bpy.context.view_layer.objects.active=v[0]
                if len(v)>1:bpy.ops.object.join()
            print(n,sum(len(o.data.polygons) for o in bpy.data.objects),'polys')
            bpy.ops.export_scene.gltf(filepath=f'/home/claude/alley/relic/{n}.glb',export_format='GLB',export_yup=True,export_texcoords=False,export_animations=False)
    print('done')
