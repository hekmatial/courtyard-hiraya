import math
from shapely.geometry import Polygon,Point,box
def lotsvg(g,need=False,W=320,H=250):
    c=g['lot']; P=Polygon(c)
    allpts=list(c)
    req=None
    if need:
        cx,cy=P.centroid.x,P.centroid.y
        req=[(cx-7.325,cy-5.96),(cx+7.325,cy-5.96),(cx+7.325,cy+5.96),(cx-7.325,cy+5.96),(cx-7.325,cy-5.96)]
        allpts+=req
    xs=[p[0] for p in allpts]; ys=[p[1] for p in allpts]
    pad=34; sx=(W-2*pad)/(max(xs)-min(xs)); sy=(H-2*pad)/(max(ys)-min(ys)); k=min(sx,sy)
    ox=(W-k*(max(xs)-min(xs)))/2-k*min(xs); oy=(H+k*(max(ys)+min(ys)))/2
    T=lambda p:(round(ox+k*p[0],1),round(oy-k*p[1],1))
    pts=lambda L:' '.join(f'{T(p)[0]},{T(p)[1]}' for p in L)
    o=[f'<svg viewBox="0 0 {W} {H}" class="plan" role="img">']
    o.append(f'<polygon points="{pts(c)}" fill="#f3f1ea" stroke="#333" stroke-width="1.6"/>')
    for i in g['roads']:
        a,b=T(c[i]),T(c[i+1]); o.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#9a9a9a" stroke-width="7" stroke-linecap="butt" opacity=".75"/>')
    if g.get('house') and not need:
        o.append(f'<polygon points="{pts(g["house"])}" fill="#c8371e" fill-opacity=".78" stroke="#8a2312"/>')
        hc=Polygon(g['house']).centroid; t=T((hc.x,hc.y))
        o.append(f'<text x="{t[0]}" y="{t[1]+4}" text-anchor="middle" font-size="11" fill="#fff" font-weight="700">家＋中庭</text>')
    if g.get('park') and not need:
        o.append(f'<polygon points="{pts(g["park"])}" fill="#3d8b5a" fill-opacity=".8" stroke="#235c39"/>')
        pc=Polygon(g['park']).centroid; t=T((pc.x,pc.y))
        o.append(f'<text x="{t[0]}" y="{t[1]+4}" text-anchor="middle" font-size="10" fill="#fff" font-weight="700">駐車</text>')
    if req:
        o.append(f'<polygon points="{pts(req)}" fill="#c8371e" fill-opacity=".18" stroke="#c8371e" stroke-width="1.6" stroke-dasharray="5 3"/>')
        # mark overflow
        ov=Polygon(req).difference(P)
        if not ov.is_empty:
            geoms=getattr(ov,'geoms',[ov])
            for gm in geoms:
                if gm.area>0.3: o.append(f'<polygon points="{pts(list(gm.exterior.coords))}" fill="#c8371e" fill-opacity=".55"/>')
    # edge labels
    for i in range(len(c)-1):
        (x1,y1),(x2,y2)=c[i],c[i+1]; L=math.dist(c[i],c[i+1])
        if L<4.5: continue
        nx,ny=(y2-y1)/L,-(x2-x1)/L; m=((x1+x2)/2+nx*0.3,(y1+y2)/2+ny*0.3)
        if P.contains(Point(m)): nx,ny=-nx,-ny
        a=T(((x1+x2)/2,(y1+y2)/2)); off=13 if i in g['roads'] else 10
        lx,ly=a[0]+nx*off,a[1]-ny*off
        o.append(f'<text x="{round(lx,1)}" y="{round(ly+4,1)}" text-anchor="middle" font-size="10.5" fill="#333">{L:.1f}m</text>')
    # north arrow + scale
    o.append(f'<g transform="translate({W-18},22)"><path d="M0,-12 L5,6 L0,2 L-5,6 Z" fill="#222"/><text x="0" y="18" text-anchor="middle" font-size="9">北</text></g>')
    o.append(f'<g transform="translate(10,{H-10})"><line x1="0" y1="0" x2="{round(5*k,1)}" y2="0" stroke="#222" stroke-width="2"/><text x="{round(5*k+4,1)}" y="4" font-size="9">5m</text></g>')
    o.append('</svg>'); return ''.join(o)
