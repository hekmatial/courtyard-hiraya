import math,os,subprocess,sys
from PIL import Image
def elev(la,lo,z=15,layer='dem5a_png'):
    n=2**z; x=(lo+180)/360*n; y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    tx,ty=int(x),int(y); f=f'tiles/{layer}_{z}_{tx}_{ty}.png'
    if not os.path.exists(f): subprocess.run(['curl','-s','-f','-m','20','-o',f,f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{tx}/{ty}.png'])
    if not os.path.exists(f): return None
    r,g,b=Image.open(f).convert('RGB').getpixel((int((x-tx)*256),int((y-ty)*256)))
    v=(r<<16)+(g<<8)+b
    if v==2**23: return None
    if v>2**23: v-=2**24
    return round(v*0.01,1)
def off(la,lo,dn,de):
    return la+dn/111320, lo+de/(111320*math.cos(math.radians(la)))
if __name__=='__main__':
    la,lo=float(sys.argv[1]),float(sys.argv[2]); R=int(sys.argv[3]); st=int(sys.argv[4])
    for dn in range(R,-R-1,-st):
        print(' '.join(f'{(elev(*off(la,lo,dn,de)) or 0):6.1f}' for de in range(-R,R+1,st)))
