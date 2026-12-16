import math,os,sys,subprocess
from PIL import Image,ImageDraw
la,lo,z,R,layer,out=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
n=2**z; x=(lo+180)/360*n; y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n; tx,ty=int(x),int(y)
N=2*R+1; im=Image.new('RGB',(N*256,N*256),'white')
ext='jpg' if layer=='seamlessphoto' else 'png'
for dx in range(-R,R+1):
  for dy in range(-R,R+1):
    f=f'tiles/{layer}_{z}_{tx+dx}_{ty+dy}.{ext}'
    if not os.path.exists(f): subprocess.run(['curl','-s','-f','-m','20','-o',f,f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{tx+dx}/{ty+dy}.{ext}'])
    if os.path.exists(f): im.paste(Image.open(f).convert('RGB'),((dx+R)*256,(dy+R)*256))
px=(x-(tx-R))*256; py=(y-(ty-R))*256; d=ImageDraw.Draw(im); d.ellipse((px-7,py-7,px+7,py+7),outline=(255,0,255),width=3)
# grid every 100m
mpp=156543.03*math.cos(math.radians(la))/n
im.save(out); print('mpp',round(mpp,3),'size',im.size)
