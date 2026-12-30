import json,struct,numpy as np,zipfile,io
from PIL import Image
b=open('hero.glb','rb').read();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);B=b[20+n+8:]
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype(T[a['componentType']]);c=C[a['type']];st=v.get('byteStride',t.itemsize*c);o=v.get('byteOffset',0)+a.get('byteOffset',0)
    raw=np.frombuffer(B,np.uint8);idx=o+np.arange(a['count'])[:,None]*st+np.arange(t.itemsize*c)[None]
    x=raw[idx].copy().view(t).reshape(a['count'],c)
    if a.get('normalized'): x=np.maximum(x/float(np.iinfo(t).max),-1)
    return x
p=j['meshes'][0]['primitives'][0];A=p['attributes'];P=acc(A['POSITION']).astype(float);N=acc(A['NORMAL']).astype(float);U=acc(A['TEXCOORD_0']).astype(float);I=acc(p['indices']).reshape(-1,3)
rot=lambda v:np.c_[-v[:,2],v[:,1],v[:,0]]
P=rot(P);N=rot(N);P[:,1]-=P[:,1].min();P*=1.9
print('box',P.min(0),P.max(0),'uv',U.min(0),U.max(0))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.ravel();print('welded',len(P),'->',len(u))
t=j.get('materials')[0]['pbrMetallicRoughness']['baseColorTexture'].get('extensions');print('uvxf',t)
o=['mtllib hero.mtl','o Hero']+['v %.5f %.5f %.5f'%tuple(v) for v in u]+['vt %.6f %.6f'%(a,1-c) for a,c in U]+['vn %.4f %.4f %.4f'%tuple(v) for v in N]+['usemtl hero','s 1']
o+=['f '+' '.join('%d/%d/%d'%(inv[k]+1,k+1,k+1) for k in f) for f in I if len({inv[k] for k in f})==3]
im=j['images'][j['textures'][0]['source']];v=j['bufferViews'][im['bufferView']];d=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];print(Image.open(io.BytesIO(d)).size)
mtl='newmtl hero\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nd 1\nillum 1\nmap_Kd hero_color.jpg\n'
with zipfile.ZipFile('hero_mixamo.zip','w',zipfile.ZIP_DEFLATED) as z: z.writestr('hero.obj','\n'.join(o)+'\n');z.writestr('hero.mtl',mtl);z.writestr('hero_color.jpg',d)
open('hero.obj','w').write('\n'.join(o)+'\n');open('hero.mtl','w').write(mtl);open('hero_color.jpg','wb').write(d)
