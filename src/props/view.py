import pickle,json,numpy as np
D=pickle.load(open('props.pkl','rb'));o={}
for n,g in D.items():o[n]=[dict(m=m,p=q['p'].round(3).ravel().tolist(),n=q['n'].round(2).ravel().tolist(),i=q['i'].ravel().tolist()) for m,q in g.items()]
json.dump(o,open('view.json','w'))
