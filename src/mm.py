from PIL import Image
W=Image.new('RGB',(1688,1560))
for i in range(8):W.paste(Image.open(f'c{i}.png').convert('RGB').resize((844,390)),((i%2)*844,(i//2)*390))
W.save('m.png')
