import sys;sys.argv=['x','none'];exec(open('relic.py').read().split("if __name__=='__main__':")[0])
PROC=True
def scene(w,h,n,ortho,smp=90):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=smp;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy'
    W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.03,.03,.045,1)
    cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=ortho;o=bpy.data.objects.new('c',cd);o.location=(0,0,6);sc.collection.objects.link(o);sc.camera=o;sc.render.filepath=f'/home/claude/alley/relic/{n}.png';bpy.ops.render.render(write_still=True)
def rr(x,y,w,h,r,z,k=8):
    o=[]
    for cx,cy,a0 in((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,90),(x-w/2+r,y-h/2+r,180),(x+w/2-r,y-h/2+r,270)):
        for i in range(k+1):a=math.radians(a0+90*i/k);o.append(V((cx+r*math.cos(a),cy+r*math.sin(a),z)))
    return o
def loft(n,L,m,cap=False):
    vs=[p for l in L for p in l];k=len(L[0]);fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(L)-1) for j in range(k)]
    if cap:fs.append(tuple((len(L)-1)*k+j for j in range(k)))
    return obj(n,vs,fs,m)
br=lambda:mat('brass',(.72,.43,.15),1,.27,bump=.14,scale=9,wear=(.98,.76,.4))
velvet=lambda c=(.13,.018,.034):mat('velvet',c,0,.95,bump=.5,scale=90)
def slot(lock):
    reset();b=br();v=velvet();L=[rr(0,0,2-2*i,2-2*i,max(.04,.26-i*.8),z) for i,z in((0,0),(.0,.05),(.02,.085),(.05,.10),(.075,.085),(.09,.05),(.095,-.02))];loft('bz',L,b)
    if not lock:loft('in',[rr(0,0,1.82-2*i,1.82-2*i,max(.05,.18-i*.6),z,8) for i,z in((0,0),(.02,-.14),(.06,-.24),(.14,-.28))],v,True)
    else:
        ir=mat('iron',(.05,.05,.056),1,.42,bump=.5,scale=14,wear=(.4,.38,.36));loft('lid',[rr(0,0,1.80-2*i,1.80-2*i,.17,z) for i,z in((0,-.02),(.0,.02),(.03,.045))],ir,True);loft('l2',[rr(0,0,1.36-2*i,1.36-2*i,.12,z) for i,z in((0,.04),(.02,.075))],ir,True)
        lathe('esc',[(0,.10),(.24,.10),(.27,.09),(.28,.05)],b,40);dk=mat('dk',(.003,.003,.003),0,1);lathe('k',[(0,.106),(.062,.106),(.064,.10)],dk,24).data.transform(TR(0,.05,0));obj('k2',[V((-.028,.04,.107)),V((.028,.04,.107)),V((.06,-.14,.107)),V((-.06,-.14,.107))],[(0,1,2,3)],dk)
        for x in(-.72,.72):
            for y in(-.72,.72):ball('rv',(x,y,.05),.05,b,14,(1,1,.6))
    area((-2,2.4,2.6),130,(1,.86,.68),1.2);area((2.2,-1.4,2.2),36,(.5,.55,1),1.6);scene(320,320,'locked' if lock else 'slot',2.06)
def bezel():
    reset();b=br();lathe('b',[(.80,-.02),(.80,.05),(.83,.09),(.87,.075),(.89,.10),(.95,.10),(.985,.07),(1.0,.0)],b,120)
    for i in range(24):a=i*math.pi/12;ball('d',(.92*math.cos(a),.92*math.sin(a),.10),.017,b,8)
    area((-2,2.4,2.6),130,(1,.86,.68),1.2);area((2.2,-1.4,2.2),40,(.5,.55,1),1.6);scene(256,256,'bezel',2.04)
def leather():
    reset();m=mat('lea',(.030,.013,.009),0,.42,bump=.55,scale=26,coat=.12);obj('p',[V((-6,-3,0)),V((6,-3,0)),V((6,3,0)),V((-6,3,0))],[(0,1,2,3)],m);area((-3,2.6,3.6),330,(1,.80,.6),2.2);area((4,-2,3),50,(.45,.4,1),3);scene(1280,640,'leather',9.6,70)
def corner():
    reset();b=br();pts=[(-1,1),(1,1),(1,.72),(.45,.62),(-.25,.52),(-.52,.25),(-.62,-.45),(-.72,-1),(-1,-1)];o=obj('c',[V((x,y,z)) for z in(0,.08) for x,y in pts],[tuple(range(9,18))]+[(i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9)],b,False);bevel(o,.03,4)
    for x,y in((-.78,.78),(.55,.82),(-.82,-.55)):ball('r',(x,y,.085),.075,b,18,(1,1,.55))
    area((-2,2.4,2.6),130,(1,.86,.68),1.2);area((2.2,-1.4,2.2),36,(.5,.55,1),1.6);scene(200,200,'corner',2.1)
def niche():
    reset();v=velvet((.17,.022,.045));b=br()
    # draped back wall and a round pedestal
    N=160;vs=[];fs=[]
    for i in range(N+1):
        x=-2+4*i/N;y=.09*math.sin(x*11+.6*math.sin(x*3))+.05*math.sin(x*23)
        for z in(-1.4,1.4):vs.append(V((x,z,-.9+y)))
    for i in range(N):fs.append((2*i,2*i+2,2*i+3,2*i+1))
    obj('dr',vs,fs,v);area((-.6,2.0,1.6),120,(1,.84,.62),.6,(0,0,-.8));area((1.6,-1,1.4),18,(.6,.4,1),1.2,(0,0,-.8));scene(640,560,'niche',2.6)
import os
for f in(lambda:slot(False),lambda:slot(True),bezel,leather,corner,niche):f()
