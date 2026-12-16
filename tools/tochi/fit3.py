import math,json,random,sys
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
from shapely import affinity
exec(open('fit.py').read().split('BW,BD=')[0])
L['nc_22314860']=(241.30,0,[(400,168),(778,207),(858,318),(380,657)],[3])
BW,BD,SB=13.65,10.92,0.5
def poly_m(area,b,px):
    P=Polygon([(x,-y) for x,y in px]); s=math.sqrt(P.area/area)
    P=affinity.scale(P,1/s,1/s,origin=(0,0)); P=affinity.rotate(P,b,origin=(0,0)); return P
def rect(cx,cy,w,d,ang):
    return affinity.rotate(box(cx-w/2,cy-d/2,cx+w/2,cy+d/2),ang,origin=(cx,cy))
def park(rem,P,c,roads,ang,pw,pd):
    # parking rect touching a road edge: slide along each road edge, offsets 0..3m inward, aligned to edge or building
    for i in roads:
        (x1,y1),(x2,y2)=c[i],c[i+1]; Lg=math.hypot(x2-x1,y2-y1)
        ux,uy=(x2-x1)/Lg,(y2-y1)/Lg; nx,ny=-uy,ux
        m=((x1+x2)/2+nx*0.3,(y1+y2)/2+ny*0.3)
        if not P.contains(Point(m)): nx,ny=-nx,-ny
        edang=math.degrees(math.atan2(uy,ux))
        for a2 in (edang,ang,ang+90):
            for (w,d) in ((pw,pd),(pd,pw)):
                t=-2
                while t<=Lg+2:
                    for off in (0,0.5,1.0,2.0,3.0):
                        cx=x1+ux*t+nx*(off+d/2+0.01); cy=y1+uy*t+ny*(off+d/2+0.01)
                        Q=rect(cx,cy,w,d,a2)
                        if Q.distance(LineString([c[i],c[i+1]]))<=0.35+1e-6 and rem.contains(Q): return Q
                    t+=0.4
    return None
out={}; geo={}
only=sys.argv[1:] 
for id,(area,b,px,roads) in L.items():
    if only and id not in only: continue
    P=poly_m(area,b,px); Pe=P.buffer(1e-6); c=list(P.exterior.coords)
    minx,miny,maxx,maxy=P.bounds
    res={}; best=None
    for ang in sorted(range(-45,46,5),key=lambda a:(abs(a),a)):
        cands=[]
        x=minx
        while x<=maxx:
            y=miny
            while y<=maxy:
                if Pe.contains(rect(x,y,BW+2*SB,BD+2*SB,ang)): cands.append((x,y))
                y+=0.25
            x+=0.25
        if not cands: continue
        lvl='building'; lay=(cands[len(cands)//2],None)
        random.seed(1)
        sample=cands if len(cands)<=40 else random.sample(cands,40)
        for (bx,by) in sample:
            rem=P.difference(rect(bx,by,BW,BD,ang).buffer(0.5,join_style=2)).buffer(1e-6)
            Q=park(rem,P,c,roads,ang,6.0,6.2)
            if Q: lvl='full'; lay=((bx,by),Q); break
            if lvl=='building':
                Q=park(rem,P,c,roads,ang,5.0,5.0)
                if Q: lvl='min'; lay=((bx,by),Q)
        res[ang]=lvl
        rank={'full':3,'min':2,'building':1}
        if best is None or rank[lvl]>rank[best[1]]:
            best=(ang,lvl,lay)
    out[id]=res
    if best:
        ang,lvl,((bx,by),Q)=best
        geo[id]=dict(ang=ang,lvl=lvl,lot=[list(p) for p in c],roads=roads,
            house=[list(p) for p in rect(bx,by,BW,BD,ang).exterior.coords],
            park=[list(p) for p in Q.exterior.coords] if Q else None)
    else: geo[id]=dict(ang=None,lvl=None,lot=[list(p) for p in c],roads=roads)
    print(id,res,flush=True)
json.dump(dict(fit=out,geo=geo),open('fit3.json' if not only else 'fit3_part.json','w'))
