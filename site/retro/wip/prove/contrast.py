import sys,json
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
boxes=json.loads(sys.argv[2])
def L(c):
  r=[]
  for v in c:
    v/=255; r.append(v/12.92 if v<=0.03928 else ((v+0.055)/1.055)**2.4)
  return 0.2126*r[0]+0.7152*r[1]+0.0722*r[2]
for name,(x0,y0,x1,y1) in boxes.items():
  vals=[]
  for y in range(int(y0),int(y1),2):
    for x in range(int(x0),int(x1),2):
      c=im.getpixel((x,y))
      if c[2]>140 and c[0]<150 and c[1]<160 and abs(c[0]-c[1])<60: vals.append((L(c),c))
  if not vals: print(name,'none'); continue
  vals.sort(); l,c=vals[int(0.98*(len(vals)-1))]
  print(name,c,'white %.2f'%(1.05/(l+0.05)),'fluo %.2f'%((L((0x6f,0xf6,0xff))+0.05)/(l+0.05)),'mute78 %.2f'%((L(tuple(int(0.78*255+0.22*v) for v in c))+0.05)/(l+0.05)))
