# splits each district mesh into 18 m cells and orders triangles big-to-small, so the runtime can cull and thin distant detail
import gzip,json,sys,glob,os,numpy as np
Z=sys.argv[1:] or ['square','alley','river','tower']+sorted(os.path.basename(f)[:-4] for f in glob.glob('site/c[0-3][0-3].bin'))
def drop(d,h):
    o=bytearray();K=[]
    for m in h['meshes']:
        if m['m']=='covered_car':continue
        for k,s in(('p',m['n']*8),('nr',m['n']*4),('uv',m['n']*(8 if m['f'] else 4)),('x',m['n']*4),('i',m['c']*4)):
            while len(o)%4:o.append(0)
            a=m[k];m[k]=len(o);o+=d[a:a+s]
        K.append(m)
    h['meshes']=K;return o,h
for z in Z:
    C=26. if z[0]=='c' else 18.
    b=gzip.decompress(open(f'site/{z}.bin','rb').read());n=int.from_bytes(b[:4],'little');h=json.loads(b[4:4+n]);d=bytearray(b[4+n:]);tot=0
    d,h=drop(d,h)
    for m in h['meshes']:
        p=np.frombuffer(bytes(d[m['p']:m['p']+m['n']*8]),np.uint16).reshape(-1,4)[:,:3]/65535.*np.array(m['size'])+np.array(m['min'])
        i=np.frombuffer(bytes(d[m['i']:m['i']+m['c']*4]),np.uint32).reshape(-1,3).copy();t=p[i];c=t.mean(1)
        ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
        key=np.zeros(len(i),int) if len(i)<150 or m['m']=='skyline' else (np.floor(c[:,0]/C+50)*1000+np.floor(c[:,2]/C+50)).astype(int)
        out=[];ch=[];s=0
        for k in np.unique(key):
            q=np.where(key==k)[0];q=q[np.argsort(-ar[q],kind='stable')];cs=np.cumsum(ar[q]);a=cs/max(cs[-1],1e-9)
            mid=int(np.searchsorted(a,.985))+1;far=int(np.searchsorted(a,.93))+1;mid,far=(len(q),len(q)) if m['m'] in('neon','lampS') or m['m'][:2]=='f_' else (mid,far);v=t[q].reshape(-1,3);lo,hi=v.min(0),v.max(0);o=(lo+hi)/2
            ch.append([s,len(q)*3,min(mid,len(q))*3,min(far,len(q))*3,*[round(float(x),2) for x in o],round(float(np.linalg.norm(v-o,axis=1).max()),2),*[round(float(x),1) for x in(lo[0],hi[0],lo[2],hi[2],hi[1])]]);out.append(i[q]);s+=len(q)*3
        d[m['i']:m['i']+m['c']*4]=np.concatenate(out).astype(np.uint32).tobytes();m['ch']=ch;tot+=len(ch)
    j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f'site/{z}.bin','wb').write(gzip.compress(len(j).to_bytes(4,'little')+j+bytes(d),9))
    A=sum(c[1] for m in h['meshes'] for c in m['ch'])//3;M=sum(c[2] for m in h['meshes'] for c in m['ch'])//3;F=sum(c[3] for m in h['meshes'] for c in m['ch'])//3
    print(z,'chunks',tot,'tris',A,'mid',M,'far',F)
