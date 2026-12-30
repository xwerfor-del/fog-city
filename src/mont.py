import sys
from PIL import Image
n,c,p,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4];W=None
for i in range(n):
    a=Image.open(f'{p}{i}.png').convert('RGB')
    if W is None:w,h=a.size;W=Image.new('RGB',(w*c,h*((n+c-1)//c)))
    W.paste(a,((i%c)*w,(i//c)*h))
W.save(o)
