import sys
from PIL import Image
f=sys.argv[2:];a=[Image.open(x) for x in f];w,h=a[0].size;c=2 if w>h else 4
o=Image.new('RGB',(w*c,h*((len(a)+c-1)//c)))
for i,x in enumerate(a):o.paste(x,(i%c*w,i//c*h))
o.save(sys.argv[1])
