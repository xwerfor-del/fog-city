# street objects, written as npz: material -> p,n,i (y up, metres, front = +z)
import sys;sys.argv=['x','none'];SRC=open('/home/claude/alley/relic/relic.py').read().split("if __name__=='__main__':")[0];exec(SRC)
PROC=False
import numpy as np
MC={}
def mt(n):
    if n not in bpy.data.materials:bpy.data.materials.new(n)
    return bpy.data.materials[n]
def bx(m,c,s,b=0,rot=None):
    x,y,z=[q/2 for q in s];vs=[V((a*x,d*y,e*z)) for a in(-1,1) for d in(-1,1) for e in(-1,1)]
    if rot:vs=[rot@v for v in vs]
    vs=[v+V(c) for v in vs];o=obj('b',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mt(m),False);
    if b:bevel(o,b,1)
    return o
def cyl(m,a,b,r,r2=None,seg=10,cap=True):return tube('c',[V(a),V(b)],(lambda t:r+(r2-r)*t) if r2 is not None else r,mt(m),seg,cap)
def L(m,pr,seg=20,M=None):
    o=lathe('l',pr,mt(m),seg)
    if M:o.data.transform(M)
    return o
# profile loft: sections along Y(length), each a closed ring of (x,z)
def loft(m,secs,cap=True,smooth=True):
    k=len(secs[0][1]);vs=[V((x,y,z)) for y,r in secs for x,z in r];n=len(secs);fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]
    if cap:fs+=[tuple(range(k)),tuple((n-1)*k+j for j in range(k))]
    return obj('lo',vs,fs,mt(m),smooth)
def ring(w,z0,z1,k=16,p=3.2,top=1.):
    o=[];h=(z1-z0)/2;c=(z0+z1)/2
    for i in range(k):
        a=2*math.pi*(i+.5)/k;x=math.copysign(abs(math.cos(a))**(2/p),math.cos(a))*w/2;z=math.copysign(abs(math.sin(a))**(2/p),math.sin(a))*h
        if z>0:x*=1-(1-top)*z/h
        o.append((x,c+z))
    return o
def car(kind='saloon'):
    B='c_body';D='c_black';K='c_chrome'
    # bonnet, cabin, boot. front toward -Y
    loft(B,[(-1.95,ring(.62,.62,1.10,16,3)),(-1.90,ring(.68,.58,1.17,16,3)),(-1.2,ring(.86,.55,1.22,16,3)),(-.62,ring(1.14,.52,1.28,16,3.4)),(-.50,ring(1.24,.50,1.30,16,3.6))])
    loft(B,[(-.52,ring(1.30,.42,1.18,18,5)),(-.1,ring(1.46,.40,1.20,18,6)),(.9,ring(1.50,.40,1.20,18,6)),(1.45,ring(1.42,.42,1.18,18,5)),(1.85,ring(1.18,.48,1.10,18,4)),(2.02,ring(.92,.58,.98,18,3.4))])
    loft('glass_dark',[(-.40,ring(1.20,1.12,1.60,18,6,.93)),(-.2,ring(1.28,1.12,1.70,18,6,.90)),(.95,ring(1.30,1.12,1.70,18,6,.90)),(1.35,ring(1.18,1.12,1.58,18,5,.88))])
    loft(B,[(-.34,ring(1.12,1.60,1.66,18,3)),(-.18,ring(1.22,1.63,1.78,18,3)),(.4,ring(1.24,1.64,1.84,18,3)),(1.0,ring(1.22,1.62,1.80,18,3)),(1.42,ring(1.06,1.52,1.68,18,3)),(1.60,ring(.92,1.36,1.52,18,3))])
    loft(B,[(1.30,ring(1.24,1.10,1.60,16,4,.9)),(1.62,ring(1.14,1.02,1.46,16,3.4,.86)),(1.95,ring(.98,.80,1.12,16,3,.86))])
    for s in(-1,1):
        for y in(-.36,.42,1.16):bx(B,(s*.625,y,1.42),(.05,.07,.56),0,Matrix.Rotation(-s*.10,3,'Y'))
        # wings
        for y0,R,l0 in((-1.38,.47,1.02),(1.30,.47,.95)):
            sec=[]
            for i in range(13):
                a=math.radians(-28+i*(208/12)) if y0<0 else math.radians(-8+i*(190/12));y=y0-math.cos(a)*R*1.10;z=.36+math.sin(a)*R*1.05
                if i==12 and y0<0:y+=.42;z=.40
                wd=.27+.05*math.sin(math.pi*i/12);u=V((0,-math.cos(a),math.sin(a)));r=[]
                for q,h in((-wd/2,-.05),(-wd/2,.0),(-wd/4,.035),(0,.045),(wd/4,.03),(wd/2,-.02),(wd/2,-.09)):r.append(V((s*(.70+q*1.0),y+u.y*h,z+u.z*h)))
                sec.append(r)
            k=7;vs=[v for r in sec for v in r];fs=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(12) for j in range(k-1)];o=obj('w',vs,fs,mt(D));so=o.modifiers.new('s','SOLIDIFY');so.thickness=.015
            c=V((s*.70,y0,.36));Mx=Matrix.Translation(c)@Matrix.Rotation(math.pi/2,4,'Y');L('c_rubber',[(.25,-.07),(.34,-.075),(.365,-.03),(.365,.03),(.34,.075),(.25,.07)],20,Mx);L(K,[(0,.082),(.07,.078),(.09,.055),(.23,.03),(.255,.06)],20,Mx@Matrix.Scale(s,4,(0,0,1)));L(D,[(0,-.04),(.25,-.04)],12,Mx)
        bx(D,(s*.74,-.02,.36),(.28,1.7,.045),.01)
        cyl(K,(s*.40,-1.86,.98),(s*.40,-1.70,.98),.135,.10,14);L('c_lampglass',[(0,.012),(.07,.01),(.122,0)],14,Matrix.Translation((s*.40,-1.865,.98))@Matrix.Rotation(math.pi/2,4,'X'));cyl(K,(s*.40,-1.76,.84),(s*.40,-1.76,.70),.022)
        for y in(.02,.82):bx(K,(s*.752,y,1.0),(.03,.13,.025),.005)
        ball('t',V((s*.50,2.0,.78)),.045,mt('c_taillamp'),8)
        bx(K,(s*.74,.4,1.10),(.018,1.9,.018));bx(D,(s*.30,-2.10,.46),(.04,.22,.05))
    bx(K,(0,-2.2,.46),(1.50,.045,.09),.015);bx(K,(0,-2.2,.60),(1.44,.03,.04),.01);bx(K,(0,2.22,.48),(1.30,.045,.09),.015)
    o=loft(K,[(-2.0,ring(.50,.52,1.16,14,2.8)),(-1.93,ring(.56,.50,1.19,14,2.8))]);
    for i in range(11):bx(D,(-.2+i*.04,-2.004,.82),(.022,.012,.52))
    L(K,[(0,.09),(.015,.085),(.022,.03),(.04,0)],8,Matrix.Translation((0,-1.96,1.18)));bx(D,(0,0,.44),(1.2,3.6,.16));bx('c_plate',(0,-2.23,.72),(.42,.01,.11));bx('c_plate',(0,2.10,.70),(.42,.01,.11))
    if kind=='taxi':bx(D,(0,-.24,1.93),(.42,.12,.15),.02);bx('c_lampglass',(0,-.31,1.93),(.34,.01,.09))
    if kind=='van':
        loft(B,[(-.05,ring(1.54,.62,2.12,18,9)),(2.0,ring(1.54,.62,2.12,18,9))]);bx(D,(0,2.01,1.35),(.02,.01,1.3))
def phone():
    R='c_red';bx('c_black',(0,0,.06),(.94,.94,.12),.01)
    for x in(-.41,.41):
        for y in(-.41,.41):bx(R,(x,y,1.12),(.11,.11,2.0),.012)
    for a in range(4):
        M=Matrix.Rotation(a*math.pi/2,3,'Z')
        def q(m,c,s,b=0):bx(m,M@V(c),s,b,M)
        q(R,(0,-.42,.26),(.76,.06,.30));q(R,(0,-.42,2.05),(.76,.07,.12))
        if a!=2:q('c_boothglass',(0,-.405,1.2),(.74,.006,1.6))
        else:q(R,(0,-.405,1.2),(.74,.03,1.6))
        for x in(-.24,.24):q(R,(x,-.42,1.2),(.018,.03,1.6))
        for z in range(9):q(R,(0,-.42,.42+z*.196),(.74,.03,.016))
        q('c_boothsign',(0,-.462,2.245),(.62,.008,.13));q(R,(0,-.44,2.245),(.86,.04,.22),.008)
    bx(R,(0,0,2.38),(.96,.96,.07),.012);loft(R,[],False) if False else None;L(R,[(0,.17),(.18,.155),(.34,.10),(.44,.0)],4*6,Matrix.Translation((0,0,2.41)));bx('c_black',(0,.32,1.3),(.3,.14,.5),.02)
def post():L('c_red',[(0,1.62),(.10,1.60),(.21,1.55),(.27,1.48),(.27,1.44),(.235,1.42),(.235,.12),(.255,.12),(.255,0)],22);bx('c_black',(0,-.232,1.28),(.2,.02,.035));bx('c_plate',(0,-.238,1.02),(.12,.01,.16))
def lampost():
    m='c_iron';L(m,[(0,3.52),(.05,3.52),(.055,3.4),(.03,3.36),(.03,1.2),(.055,1.12),(.05,.9),(.075,.84),(.075,.30),(.13,.22),(.14,0)],8);cyl(m,(-.24,0,3.22),(.24,0,3.22),.014,None,5)
    L('lampS',[(0,3.58),(.115,3.58),(.165,3.96),(0,3.96)],6);L(m,[(.21,3.96),(.19,4.02),(.07,4.14),(.05,4.2),(0,4.28)],6)
    for i in range(6):a=i*math.pi/3;cyl(m,(.118*math.cos(a),.118*math.sin(a),3.56),(.17*math.cos(a),.17*math.sin(a),3.97),.009,None,4,False)
def bench():
    for i in range(4):bx('wood_v',(0,-.16+i*.11,.45),(1.7,.085,.035),.005)
    for i in range(3):bx('wood_v',(0,.24+i*.03,.60+i*.13),(1.7,.03,.09),.005,Matrix.Rotation(-.2,3,'X'))
    for x in(-.7,.7):
        tube('l',[V((x,-.24,0)),V((x,-.18,.22)),V((x,-.2,.42)),V((x,.2,.42)),V((x,.31,.95))],.022,mt('c_iron'),6);cyl('c_iron',(x,.2,.42),(x,.28,0),.02)
def awning(w=2.8):
    n=int(w/.28);d=1.15
    for i in range(n):
        x0=-w/2+w*i/n;x1=x0+w/n;m='c_awnA' if i%2 else 'c_awnB';vs=[V((x0,0,3.05)),V((x1,0,3.05)),V((x1,-d,2.42)),V((x0,-d,2.42)),V((x1,-d,2.22)),V((x0+ (x1-x0)/2,-d,2.18)),V((x0,-d,2.22))];o=obj('a',vs,[(0,1,2,3),(3,2,4,5,6)],mt(m),False);o.modifiers.new('s','SOLIDIFY').thickness=.012
    for s in(-1,1):cyl('c_iron',(s*w/2,0,2.42),(s*w/2,-d,2.42),.013,None,5)
def balcony(w=2.4):
    m='c_iron';bx('stone_v',(0,-.42,-.06),(w,.84,.12),.01)
    for x in(-w/2+.2,w/2-.2):bx('stone_v',(x,-.2,-.24),(.13,.4,.26),.02)
    bx(m,(0,-.80,.96),(w,.045,.045));bx(m,(0,-.80,.10),(w,.03,.03))
    for s in(-1,1):bx(m,(s*w/2,-.42,.96),(.045,.8,.045));bx(m,(s*w/2,-.42,.10),(.03,.8,.03))
    n=int(w/.15)
    for i in range(n+1):cyl(m,(-w/2+w*i/n,-.80,.1),(-w/2+w*i/n,-.80,.95),.009,None,4,False)
    for i in range(5):
        for s in(-1,1):cyl(m,(s*w/2,-.8+.16*i,.1),(s*w/2,-.8+.16*i,.95),.009,None,4,False)
    for i in range(int(w/.6)):torus('r',.13,.009,mt(m),Matrix.Translation((-w/2+.3+i*.6,-.80,.55))@RX(math.pi/2),12,4)
def stair():# iron fire stair, one 3.6 m flight module on the wall
    m='c_iron';bx(m,(0,-.55,0),(3.4,1.0,.05))
    for x in(-1.7,1.7):bx(m,(x,-.55,-.12),(.05,1.0,.2))
    for z in(.5,1.0):bx(m,(0,-1.04,z),(3.4,.03,.03));[bx(m,(s*1.7,-.55,z),(.03,1.0,.03)) for s in(-1,1)]
    for i in range(12):cyl(m,(-1.7+3.4*i/11,-1.04,0),(-1.7+3.4*i/11,-1.04,1.0),.010,None,4,False)
    for i in range(14):t=i/13;bx(m,(-1.25+2.3*t,-.78,.12+3.4*t),(.24,.42,.02))
    for y in(-.57,-.99):cyl(m,(-1.4,y,0),(1.12,y,3.6),.022,None,5);
def stack():# chimney pots
    bx('brickB_v',(0,0,.8),(1.5,.62,1.6),.01);bx('stone_v',(0,0,1.62),(1.62,.74,.1),.01)
    for x in(-.5,0,.5):L('c_pot',[(.10,2.25),(.12,2.24),(.12,2.18),(.095,2.12),(.12,1.67)],9,Matrix.Translation((x,0,0)))
def tree(seed=1):
    R=random.Random(seed);m=mt('c_bark')
    def br(p,d,l,r,k):
        pts=[p];q=p.copy();dd=d.copy()
        for i in range(4):dd=(dd+V((R.uniform(-.22,.22),R.uniform(-.22,.22),R.uniform(-.04,.16)))).normalized();q=q+dd*l/4;pts.append(q.copy())
        tube('b',pts,lambda t:r*(1-t*.45),m,6 if k<1 else 4 if k<3 else 3,False)
        if k<4:
            for j in range(3 if k<3 else 2):
                a=R.uniform(0,6.28);n=dd.cross(V((math.cos(a),math.sin(a),.2))).normalized();br(pts[R.choice((2,3,4))] if j else pts[4],(dd+n*R.uniform(.5,.95)).normalized(),l*R.uniform(.58,.78),r*.55,k+1)
    br(V((0,0,0)),V((0,0,1)),2.4,.17,0)
def grave(k):
    if k==0:loft('stone_v',[(-.07,[(-.3,0),(.3,0),(.3,.75),(.21,.95),(0,1.04),(-.21,.95),(-.3,.75)]),(.07,[(-.3,0),(.3,0),(.3,.75),(.21,.95),(0,1.04),(-.21,.95),(-.3,.75)])],True,False);bx('stone_v',(0,0,.06),(.8,.34,.12),.01)
    if k==1:bx('stone_v',(0,0,.7),(.16,.14,1.4),.01);bx('stone_v',(0,0,1.02),(.66,.14,.16),.01);bx('stone_v',(0,0,.12),(.6,.44,.24),.02);torus('r',.2,.035,mt('stone_v'),Matrix.Translation((0,0,1.02))@RX(math.pi/2),16,5)
    if k==2:bx('stone_v',(0,0,.35),(.95,2.0,.7),.02);bx('stone_v',(0,0,.74),(1.12,2.16,.1),.02)
    if k==3: # weeping angel
        bx('stone_v',(0,0,.35),(.7,.7,.7),.03);L('stone_v',[(.30,.7),(.22,1.2),(.17,1.6),(.19,1.8),(.10,1.95),(0,1.97)],14);ball('h',V((0,-.05,2.06)),.12,mt('stone_v'),12)
        for s in(-1,1):loft('stone_v',[(.12,[(s*.05,1.75),(s*.32,2.25),(s*.48,2.1),(s*.40,1.4),(s*.25,1.0),(s*.12,1.2)]),(.19,[(s*.05,1.75),(s*.32,2.25),(s*.48,2.1),(s*.40,1.4),(s*.25,1.0),(s*.12,1.2)])],True,False)
def fence(w=3.):
    for z in(.18,1.25):bx('c_iron',(0,0,z),(w,.035,.04))
    n=int(w/.15)
    for i in range(n):x=-w/2+w*(i+.5)/n;cyl('c_iron',(x,0,.05),(x,0,1.42),.011,None,4,False);cyl('c_iron',(x,0,1.42),(x,0,1.56),.024,.001,4,False)
    bx('c_iron',(-w/2,0,.8),(.07,.07,1.6),.01);ball('b',V((-w/2,0,1.66)),.06,mt('c_iron'),8)
def laundry(w=4.5):
    R=random.Random(2);tube('l',[V((-w/2+w*i/10,0,-.35*4*(i/10)*(1-i/10))) for i in range(11)],.008,mt('cable'),4,False);x=-w/2+.4
    while x<w/2-.7:
        ww=R.uniform(.4,.8);h=R.uniform(.5,1.0);z=-.35*4*((x+w/2)/w)*(1-(x+w/2)/w);n=6;vs=[];
        for i in range(n+1):
            for j in range(3):vs.append(V((x+ww*i/n,.04*math.sin(i*1.9+j),z-h*j/2)))
        obj('c',vs,[(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1) for i in range(n) for j in range(2)],mt(R.choice(['c_cloth1','c_cloth2','c_cloth3'])));x+=ww+R.uniform(.12,.3)
def kioskpost():L('c_green',[(0,3.0),(.12,2.98),(.35,2.75),(.62,2.62),(.62,2.52),(.5,2.5),(.5,.3),(.56,.28),(.58,0)],24);[bx('c_poster%d'%(i%3),V((.505*math.sin(i*1.05),-.505*math.cos(i*1.05),1.4)),(.42,.01,.62),0,Matrix.Rotation(i*1.05,3,'Z')) for i in range(6)]
def hydrant():L('c_iron',[(0,.62),(.06,.6),(.09,.52),(.07,.48),(.07,.1),(.1,.08),(.1,0)],10)
def bollard():L('c_iron',[(0,.95),(.05,.94),(.075,.88),(.05,.82),(.06,.2),(.085,.16),(.09,0)],9)
def cart():
    bx('wood_v',(0,0,.85),(1.7,.95,.08),.01);[bx('wood_v',(0,s*.46,1.02),(1.7,.04,.28)) for s in(-1,1)]
    for s in(-1,1):
        M=Matrix.Translation((.1,s*.56,.45))@RX(math.pi/2);torus('t',.42,.025,mt('c_iron'),M,22,5);[bx('wood_v',(.1+.2*math.cos(a),s*.56,.45+.2*math.sin(a)),(.4,.03,.035),0,Matrix.Rotation(-a,3,'Y')) for a in[i*math.pi/3 for i in range(6)]]
    for s in(-1,1):cyl('wood_v',(-.8,s*.35,.85),(-1.7,s*.3,.8),.025)
    R=random.Random(1);[ball('f',V((R.uniform(-.7,.7),R.uniform(-.35,.35),.96)),.09,mt(R.choice(['c_red','c_awnB','c_green'])),6) for _ in range(20)]
def carriage():# 14 m train car, open windows; floor at z 0
    B='c_train';D='c_black';Ln=13.6;w=2.7
    bx(D,(0,0,-.12),(w,Ln,.2));bx('wood_v',(0,0,.0),(w-.1,Ln-.1,.04))
    for s in(-1,1):
        x=s*w/2;bx(B,(x,0,.5),(.07,Ln,1.0));bx(B,(x,0,2.25),(.07,Ln,.5));bx('c_gold',(x+s*.04,0,.98),(.012,Ln,.05));bx('c_gold',(x+s*.04,0,2.02),(.012,Ln,.04))
        for i in range(10):y=-Ln/2+Ln*i/9;bx(B,(x,y,1.5),(.075,.24 if i in(0,3,6,9) else .10,1.05))
        for y in(-4.6,0,4.6):bx('wood_v',(s*(w/2-.42),y,.45),(.62,2.6,.08),.02);bx('c_awnB',(s*(w/2-.42),y,.53),(.6,2.5,.09),.03);bx('c_awnB',(s*(w/2-.12),y,.85),(.1,2.5,.55),.03)
    for y in(-Ln/2,Ln/2):
        for s in(-1,1):bx(B,(s*.95,y,1.25),(.85,.07,2.5))
        bx(B,(0,y,2.3),(1.1,.07,.45))
    loft(B,[(y,[(w/2+.08,2.45),(w/2,2.62),(.8,2.92),(0,3.02),(-.8,2.92),(-w/2,2.62),(-w/2-.08,2.45)]) for y in(-Ln/2-.12,Ln/2+.12)],True)
    for y in(-4.6,-1.5,1.5,4.6):L('lampS',[(0,2.42),(.09,2.44),(.11,2.52),(0,2.6)],10,Matrix.Translation((0,y,.12)));cyl('c_gold',(0,y,2.7),(0,y,2.95),.02)
    for y in(-4.4,4.4):
        for s in(-1,1):
            for q in(-.55,.55):L('c_iron',[(0,-.07),(.38,-.07),(.40,0),(.38,.07),(0,.07)],16,Matrix.Translation((s*.75,y+q,-.42))@Matrix.Rotation(math.pi/2,4,'Y'))
            bx(D,(s*.86,y,-.40),(.08,1.7,.26))
def loco():
    D='c_black';G_='c_train';bx(D,(0,0,-.05),(2.5,9.6,.22));Mx=lambda y:Matrix.Translation((0,y,1.35))@Matrix.Rotation(math.pi/2,4,'X')
    L(G_,[(0,4.5),(.74,4.5),(.80,4.42),(.80,-1.0),(0,-1.0)],26,Mx(0));L(D,[(0,4.56),(.6,4.55),(.72,4.5)],24,Mx(0))
    for y in(-3.6,-2.4,-1.2,0):L('c_gold',[(.805,.03),(.812,.03),(.812,-.03),(.805,-.03)],26,Mx(y))
    L(D,[(.24,3.05),(.27,3.0),(.19,2.8),(.17,2.1)],16,Matrix.Translation((0,-3.7,0)));L('c_gold',[(0,2.55),(.16,2.5),(.24,2.3),(.26,2.05)],14,Matrix.Translation((0,-1.7,0)))
    bx(G_,(0,2.4,1.1),(2.5,.08,2.0));[bx(G_,(s*1.22,3.4,.75),(.07,2.1,1.3)) for s in(-1,1)];[bx(G_,(s*1.22,y,1.9),(.07,.12,1.1)) for s in(-1,1) for y in(2.45,4.4)];loft(G_,[(y,[(1.36,2.45),(.8,2.8),(0,2.92),(-.8,2.8),(-1.36,2.45)]) for y in(2.2,4.7)],True)
    ball('hl',V((0,-4.62,2.05)),.17,mt('c_lampglass'),14);bx(D,(0,-4.5,2.05),(.42,.25,.42),.04);bx('c_red',(0,-4.86,.0),(2.4,.12,.4),.02);[L(D,[(0,.35),(.16,.34),(.17,.30),(.07,.28),(.07,0)],12,Matrix.Translation((s*.85,-4.9,.0))@Matrix.Rotation(math.pi/2,4,'X')) for s in(-1,1)]
    for s in(-1,1):
        for y in(-2.2,-.7,.8):Mw=Matrix.Translation((s*.80,y,-.15))@Matrix.Rotation(math.pi/2,4,'Y');torus('w',.62,.05,mt('c_red'),Mw,24,5);[bx('c_red',(s*.80,y+.3*math.cos(a),-.15+.3*math.sin(a)),(.05,.6,.05),0,Matrix.Rotation(a,3,'X')) for a in[i*math.pi/4 for i in range(4)]]
        bx('c_chrome',(s*.90,-.7,-.32),(.05,3.4,.10));bx(D,(s*.95,-3.5,.05),(.42,1.0,.42),.05)
ITEMS=dict(car=lambda:car(),taxi=lambda:car('taxi'),van=lambda:car('van'),phone=phone,post=post,lampost=lampost,bench=bench,awning=awning,balcony=balcony,stair=stair,stack=stack,tree1=lambda:tree(1),tree2=lambda:tree(7),grave0=lambda:grave(0),grave1=lambda:grave(1),grave2=lambda:grave(2),grave3=lambda:grave(3),fence=fence,laundry=laundry,poster=kioskpost,hydrant=hydrant,bollard=bollard,cart=cart,carriage=carriage,loco=loco)
out={}
for n,f in ITEMS.items():
    reset();f()
    for o in list(bpy.data.objects):
        bpy.context.view_layer.objects.active=o
        for q in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=q.name)
    T=0
    for o in bpy.data.objects:
        me=o.data;me.calc_loop_triangles();sm=me.polygons[0].use_smooth if len(me.polygons) else False;ts=np.array([t.vertices for t in me.loop_triangles]);vp=np.array([v.co for v in me.vertices]);m=me.materials[0].name
        if len(ts)==0:continue
        if sm:p=vp;nn=np.array([v.normal for v in me.vertices]);i=ts
        else:p=vp[ts].reshape(-1,3);nn=np.repeat(np.array([t.normal for t in me.loop_triangles]),3,0);i=np.arange(len(p)).reshape(-1,3)
        # blender z-up, front -y  ->  y-up, front +z
        C=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]];g=out.setdefault(n,{}).setdefault(m,dict(p=[],n=[],i=[],c=0));g['p'].append(C(p));g['n'].append(C(nn));g['i'].append(i+g['c']);g['c']+=len(p);T+=len(ts)
    for g in out[n].values():
        for k in'pni':g[k]=np.concatenate(g[k])
    print(n,T,flush=True)
import pickle;pickle.dump(out,open('/home/claude/alley/props/props.pkl','wb'))
