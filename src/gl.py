import json,numpy as np,os
T={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8};C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(path):
    j=json.load(open(path));b=[open(os.path.join(os.path.dirname(path),x['uri']),'rb').read() for x in j['buffers']]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype(T[a['componentType']]);n=C[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride') or t.itemsize*n
        return np.lib.stride_tricks.as_strided(np.frombuffer(b[v['buffer']],t,offset=o,count=((a['count']-1)*s)//t.itemsize+n),(a['count'],n),(s,t.itemsize)).copy()
    out={}
    def R(q):
        x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def rec(i,M):
        n=j['nodes'][i];L=np.eye(4);L[:3,:3]=R(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1]));L[:3,3]=n.get('translation',[0,0,0]);W=M@L
        if 'mesh' in n:
            pr=[]
            for p in j['meshes'][n['mesh']]['primitives']:
                A=p['attributes'];pr.append(dict(p=acc(A['POSITION']).astype(float),n=acc(A['NORMAL']).astype(float),uv=acc(A['TEXCOORD_0']).astype(float),i=acc(p['indices']).ravel().astype(np.int64),m=j['materials'][p['material']]['name']))
            out[n['name']]=dict(pr=pr,W=W)
        for c in n.get('children',[]):rec(c,W)
    for i in j['scenes'][0]['nodes']:rec(i,np.eye(4))
    return out
