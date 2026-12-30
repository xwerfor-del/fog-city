import pickle,json,numpy as np,gzip,glob,os,sys
from PIL import Image,ImageFilter
ZN=sys.argv[1];D=pickle.load(open(f'{ZN}.pkl','rb'));os.makedirs('site/t',exist_ok=True);S=D['S'];LMAX=1.6
enc=lambda a:np.sqrt(np.clip(a/LMAX,0,1))
a=np.load(f'lm_{ZN}.npy').reshape(S,S,3)[::-1]
im=Image.fromarray((enc(a)*255+.5).astype(np.uint8));im=im.filter(ImageFilter.GaussianBlur(.7));im.save('site/t/lm_'+ZN+'.webp',quality=93,method=6)
G=[]
for m in sorted({c['m'] for c in D['charts']}):
    c=[c for c in D['charts'] if c['m']==m];o=np.cumsum([0]+[len(q['p']) for q in c]);G.append((m,'lm',*[np.concatenate([q[k] for q in c]) for k in('p','n','uv','lm')],np.concatenate([q['i']+b for q,b in zip(c,o)])))
for m,g in D['vc'].items():
    col=D['vcol'].get(m);col=np.zeros((len(g['p']),3)) if col is None else col
    if m=='skyline':col=np.zeros((len(g['p']),3))
    if m=='neon':col=None;q=np.repeat(np.array([(a/8,b) for a,b in D['signs']]),4,0);G.append((m,'vc',g['p'],g['n'],g['uv'],np.c_[q,np.zeros(len(q))],g['i']));continue
    # weld + bleed black interior verts is unnecessary: detail meshes are open
    G.append((m,'vc',g['p'],g['n'],g['uv'],enc(col),g['i']))
buf=bytearray();H=[]
def w(x):
    while len(buf)%4:buf.append(0)
    o=len(buf);buf.extend(x.tobytes());return o
for m,k,p,n,uv,x,i in G:
    mn=p.min(0);sz=np.maximum(p.max(0)-mn,1e-6);q=np.c_[np.round((p-mn)/sz*65535),np.zeros(len(p))].astype(np.uint16);n8=np.c_[np.round(n*127),np.zeros(len(p))].astype(np.int8)
    uv=uv-np.floor(uv.min(0));x=np.round(x*65535).astype(np.uint16) if k=='lm' else np.c_[np.round(x*255),np.zeros(len(p))].astype(np.uint8)
    H.append(dict(m=m,k=k,n=len(p),c=len(i),min=mn.tolist(),size=sz.tolist(),p=w(q),nr=w(n8),uv=w(uv.astype(np.float32 if k=='lm' or uv.max()>3 else np.float16)),f=int(k=='lm' or uv.max()>3),x=w(x),i=w(i.astype(np.uint32))))
h=json.dumps(dict(meshes=H,lights=D['LG'],col=D['COL'],walls=D['walls'],fog=D['fog'],lmax=LMAX)).encode();h+=b' '*(-len(h)%4)
open('site/'+ZN+'.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+bytes(buf),9));print('world',os.path.getsize('site/'+ZN+'.bin')//1024,'KB lm',os.path.getsize('site/t/lm_'+ZN+'.webp')//1024,'tris',sum(q['c'] for q in H)//3)
if 1:
    src={}
    for m,t in dict(pave='concrete_pavement',sett='cobblestone_pavement',stone='sandstone_blocks_08',granite='granite_tile',ground='cobblestone_square',brickA='red_bricks_04',brickB='brick_wall_10',brickC='worn_brick_wall',plasterD='damaged_plaster',plasterE='rough_plaster_brick_04',floor='old_wood_floor',roomwall='peeling_painted_wall').items():
        b=glob.glob(f'raw/textures-*/{t}/1k/{t}_diff_1k.jpg')[0];src[m]=(b,b.replace('_diff_','_nor_gl_'),b.replace('_diff_','_arm_'),1024)
    for f in glob.glob('raw/models-*/*/1k/*.gltf'):
        j=json.load(open(f));T=lambda x:os.path.join(os.path.dirname(f),j['images'][j['textures'][x['index']]['source']]['uri']) if x else None
        for q in j['materials']:
            r=q.get('pbrMetallicRoughness',{});src.setdefault(q['name'],(T(r.get('baseColorTexture')),T(q.get('normalTexture')),T(r.get('metallicRoughnessTexture')),1024 if 'apartments_facade_objects' in q['name'] else 512))
    tot=0
    for g in H:
        m=g['m']
        if m not in src or not all(src[m][:3]):print('no tex',m);continue
        if os.path.exists(f'site/t/{m}_d.webp') and 'tex' not in sys.argv:continue
        d,nn,r,z=src[m];Image.open(d).convert('RGB').resize((z,z),1).save(f'site/t/{m}_d.webp',quality=78,method=6)
        N=np.array(Image.open(nn).convert('RGB').resize((z,z),1));N[...,2]=np.array(Image.open(r).convert('RGB').resize((z,z),1))[...,1];Image.fromarray(N).save(f'site/t/{m}_n.jpg',quality=80,subsampling=0);tot+=os.path.getsize(f'site/t/{m}_d.webp')+os.path.getsize(f'site/t/{m}_n.jpg')
    print('tex',tot//1024,'KB')

if not os.path.exists('site/t/signs.webp') or 'tex' in sys.argv:Image.open('signs.png').convert('RGB').save('site/t/signs.webp',quality=88,method=6)
