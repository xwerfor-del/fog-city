import os,json,hashlib,re,shutil,io
from PIL import Image
shutil.rmtree('out',ignore_errors=True);os.makedirs('out/p');os.makedirs('nw',exist_ok=True)
def rd(f):
    if not f.endswith('_n.jpg'):return open('site/'+f,'rb').read()
    c='nw/'+f[2:-4]+'.webp'
    if not os.path.exists(c) or os.path.getmtime(c)<os.path.getmtime('site/'+f):Image.open('site/'+f).save(c,quality=84,method=6)
    a,b=open('site/'+f,'rb').read(),open(c,'rb').read();return b if len(b)<len(a) else a
os.makedirs('out',exist_ok=True)
sq=json.loads('0') if 0 else None
import gzip
def mats(z):
    b=gzip.decompress(open(f'site/{z}.bin','rb').read());n=int.from_bytes(b[:4],'little');return [m['m'] for m in json.loads(b[4:4+n])['meshes']]
AL={'plasterE_v':'plasterE','wood_v':'floor','roomwall_v':'roomwall','granite_v':'granite','stone_v':'stone','brickB_v':'brickB','c_stucco':'plasterD','c_grass':'ground'}
have=set();P=[];tot=0
for z,extra in(('square',['hero.glb','herolod.bin','t/signs.webp']+[f'{k}.glb' for k in 'crow coat fist wire step medal'.split()]+sorted('ui/'+f for f in os.listdir('site/ui'))),('tower',[]),('river',[]),('city',['city.json','props.bin']+[f'c{i}{j}.bin' for j in range(4) for i in range(4)]),('alley',[])):
    fs=([f'{z}.bin',f't/lm_{z}.webp'] if z!='city' else [])+extra
    for m in (mats(z) if z!='city' else sorted({m for i in range(4) for j in range(4) for m in mats(f'c{i}{j}')})):
        m=AL.get(m,m)
        for e in('_d.webp','_n.jpg'):
            f=f't/{m}{e}'
            if f not in have and os.path.exists('site/'+f) and 'flame' not in f:have.add(f);fs.append(f)
    ix={};d=b''
    for f in fs:b=rd(f);ix[f]=[len(d),len(b)];d+=b
    h=json.dumps(ix).encode();o=len(h).to_bytes(4,'little')+h+d;L=[]
    for k in range(0,len(o),700000):
        q=o[k:k+700000];nm=hashlib.md5(q).hexdigest()[:10]+'.bin';open('out/p/'+nm,'wb').write(q);L.append([nm,len(q)])
    P.append([z,L]);print(z,len(o)/1e6,'MB')
    if z=='square':tot=len(o)
m=open('city/main.js').read().replace('PACKLIST',json.dumps(P)).replace('TOTALBYTES',str(tot)).replace('//TOWN',open('city/town.js').read()).replace('//GAME',open('city/game.js').read().replace('//LOOK',open('city/look.js').read()))
def js(n,s):f=n+'-'+hashlib.md5(s.encode()).hexdigest()[:8]+'.js';open('out/'+f,'w').write(s);return f
for n in('glsl','store'):m=m.replace(f"'./{n}.js'","'./"+js(n,open(f'city/{n}.js').read())+"'")
h=open('city/index.html').read();assert 'src="main.js"' in h;open('out/index.html','w').write(h.replace('src="main.js"',f'src="{js("main",m)}"'));shutil.copy('site/rain.mp3','out/rain.mp3')
