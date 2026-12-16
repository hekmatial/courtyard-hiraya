import math,json,os
from PIL import Image,ImageDraw
import numpy as np
exec(open('tiles.py').read().split('urls=[]')[0])
res={}
for id,(la,lo,nm) in P.items():
    x,y=tile(la,lo); tx,ty=int(x),int(y); N=2*R+1
    px=(x-(tx-R))*256; py=(y-(ty-R))*256
    mpp=156543.03*math.cos(math.radians(la))/2**z
    def mosaic(l):
        im=Image.new('RGBA',(N*256,N*256),(0,0,0,0)); has=False
        for dx in range(-R,R+1):
            for dy in range(-R,R+1):
                f=f'tiles/{l}_{z}_{tx+dx}_{ty+dy}.png'
                if os.path.exists(f):
                    try: im.paste(Image.open(f).convert('RGBA'),((dx+R)*256,(dy+R)*256)); has=True
                    except Exception: pass
        return im,has
    base,_=mosaic('std'); base=Image.blend(Image.new('RGBA',base.size,(255,255,255,255)),base,0.6)
    r={}
    for l in L:
        im,has=mosaic(l)
        if not has: continue
        a=np.array(im)[:,:,3]; ys,xs=np.nonzero(a>40)
        if len(xs)==0: continue
        d=np.sqrt((xs-px)**2+(ys-py)**2).min()*mpp
        r[l]=round(float(d))
        if d<700: base=Image.alpha_composite(base,im)
    d=ImageDraw.Draw(base)
    for rad,col in ((100,(0,0,255,255)),(300,(0,0,255,140))):
        rp=rad/mpp; d.ellipse((px-rp,py-rp,px+rp,py+rp),outline=col,width=3)
    d.ellipse((px-6,py-6,px+6,py+6),fill=(255,0,255,255))
    base.convert('RGB').save(f'map_{id}.jpg',quality=80)
    res[id]=r; print(nm,id,r)
json.dump(res,open('hazdist.json','w'),ensure_ascii=False)
