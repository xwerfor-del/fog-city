
import pickle,numpy as np,json,gzip
CO=dict(c_body=[.03,.05,.04,.18,0,0,1],c_black=[.02,.02,.022,.25],c_chrome=[.75,.72,.66,.15,1],c_rubber=[.03,.03,.03,.9],glass_dark=[.02,.025,.03,.05],c_lampglass=[1,.85,.6,.3,0,.6],lampS=[1,.62,.30,.3,0,3.6],c_taillamp=[1,.05,.02,.3,0,.35],c_plate=[.7,.7,.6,.5],c_red=[.42,.02,.02,.25],c_boothglass=[.95,.66,.32,.3,0,.55],c_boothsign=[1,.9,.7,.4,0,1.1],c_iron=[.05,.05,.055,.5,.6],wood_v=[.16,.085,.045,.6],stone_v=[.30,.28,.26,.8],brickB_v=[.17,.08,.06,.9],c_pot=[.36,.16,.09,.9],c_awnA=[.45,.05,.05,.9,0,0,1],c_awnB=[.62,.57,.45,.9],c_bark=[.07,.058,.048,.9],cable=[.02,.02,.02,.9],c_cloth1=[.55,.53,.48,.9],c_cloth2=[.24,.27,.38,.9],c_cloth3=[.38,.2,.17,.9],c_green=[.03,.14,.08,.35],c_poster0=[.6,.45,.24,.9],c_poster1=[.5,.12,.08,.9],c_poster2=[.16,.28,.33,.9],c_train=[.20,.02,.03,.18],c_gold=[.8,.55,.2,.3,1])
P=pickle.load(open('props.pkl','rb'));buf=bytearray();H={}
def w(x):
    while len(buf)%4:buf.append(0)
    o=len(buf);buf.extend(x.tobytes());return o
P['awning']={k:v for k,v in P['awning'].items()}
for k,G in P.items():
    p=[];n=[];c=[];e=[];i=[];o=0
    for m,g in G.items():
        q=(CO[m]+[0,0,0,0])[:7];
        if k in('carriage','loco') and m=='c_black':q[3]=.35
        N=len(g['p']);p.append(g['p']);n.append(g['n']);c.append(np.tile(np.r_[np.sqrt(q[:3]),q[3]]*255,(N,1)));e.append(np.tile([q[4]*255,min(q[5]/4,1)*255,q[6]*255,0],(N,1)));i.append(np.asarray(g['i']).ravel()+o);o+=N
    p,n,c,e,i=[np.concatenate(a) for a in(p,n,c,e,i)]
    H[k]=dict(n=len(p),c=len(i),r=round(float(np.linalg.norm(p,axis=1).max()),2),p=w(p.astype(np.float32)),nr=w(np.c_[np.round(n*127),np.zeros(len(p))].astype(np.int8)),col=w(c.round().astype(np.uint8)),ex=w(e.round().astype(np.uint8)),i=w(i.astype(np.uint16)))
h=json.dumps(H).encode();h+=b' '*(-len(h)%4);open('../site/props.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+bytes(buf),9));print(len(buf))
