import math,json
from shapely.geometry import Polygon,box,LineString
from shapely import affinity
# id: (area m2, north bearing deg clockwise from image-up, polygon px, road edge indices)
L={
'nc_22237346':(349.44,0,[(415,280),(672,280),(742,690),(493,745),(437,585),(430,548)],[0,1]),
'nc_22190712':(290.90,0,[(483,258),(520,225),(680,225),(767,250),(745,587),(700,612),(600,692),(575,688)],[0,1,2,7]),
'nc_79171846':(302.19,45,[(518,433),(540,413),(745,400),(735,580),(513,592),(487,560)],[0,1,3,4,5]),
'nc_78962663':(318.96,45,[(502,242),(760,220),(770,312),(748,352),(650,365),(677,436),(718,446),(706,518),(694,537),(653,556),(463,562),(525,420),(491,410)],[8,9]),
'nc_77909675':(287.93,0,[(348,278),(540,325),(710,340),(790,688),(213,685)],[0,1,2]),
'nc_21375037':(505.78,45,[(488,228),(685,247),(690,553),(640,563),(590,577),(540,598),(470,645)],[2,3,4,5]),
'nc_21246854':(500.00,0,[(272,218),(352,250),(553,298),(942,315),(830,667),(433,680)],[5]),
'nc_74672796':(416.50,-25,[(268,312),(935,278),(910,812),(250,812)],[0]),
'nc_21380418':(328.13,17,[(353,304),(676,295),(673,373),(772,371),(760,608),(540,597),(537,637),(328,630)],[0,3]),
'nc_78539995':(438.15,70,[(610,100),(823,133),(848,407),(612,407),(612,668),(562,668),(562,300)],[4]),
'nc_21440127':(320.66,-20,[(315,290),(912,290),(912,680),(315,680)],[3]),
'nc_20662605':(340.00,0,[(512,403),(650,432),(625,505),(487,493)],[1]),
'nc_22296625':(262.37,14,[(475,237),(870,237),(745,328),(700,335),(655,342),(592,443),(470,470),(452,510),(468,718),(428,752)],[0,9]),
}
BW,BD=13.65,10.92; SB=0.5
def poly_m(area,b,px):
    P=Polygon([(x,-y) for x,y in px]); s=math.sqrt(P.area/area)
    P=affinity.scale(P,1/s,1/s,origin=(0,0)); P=affinity.rotate(P,b,origin=(0,0))
    return P,s
def rect(cx,cy,w,d,ang):
    r=box(cx-w/2,cy-d/2,cx+w/2,cy+d/2); return affinity.rotate(r,ang,origin=(cx,cy))
res={}
for id,(area,b,px,roads) in L.items():
    P,s=poly_m(area,b,px); Pe=P.buffer(1e-6)
    coords=list(P.exterior.coords)
    edges=[LineString([coords[i],coords[i+1]]) for i in roads]
    minx,miny,maxx,maxy=P.bounds
    best={}
    for ang in [0,5,-5,10,-10,15,-15,20,-20,25,-25,30,-30,35,-35,40,-40,45,-45]:
        found=None
        step=0.3
        cx=minx
        cands=[]
        while cx<=maxx:
            cy=miny
            while cy<=maxy:
                R=rect(cx,cy,BW+2*SB,BD+2*SB,ang)
                if Pe.contains(R): cands.append((cx,cy))
                cy+=step
            cx+=step
        if not cands: continue
        lvl='building'
        for cx,cy in cands[::3]:
            core=rect(cx,cy,BW,BD,ang).buffer(0.5)
            rem=P.difference(core)
            for (pw,pd,name) in [(6.0,6.2,'full'),(5.0,5.0,'min')]:
                if lvl=='full' or (lvl=='min' and name=='min'): continue
                ok=False
                for e in edges:
                    (x1,y1),(x2,y2)=e.coords; L_=e.length
                    if L_<pw: continue
                    ux,uy=(x2-x1)/L_,(y2-y1)/L_
                    nx,ny=-uy,ux
                    # inward normal
                    mx,my=(x1+x2)/2,(y1+y2)/2
                    if not P.contains(Polygon([(mx+nx*0.2-0.01,my+ny*0.2),(mx+nx*0.2+0.01,my+ny*0.2),(mx+nx*0.2,my+ny*0.2+0.01)]).centroid): nx,ny=-nx,-ny
                    t=0
                    while t+pw<=L_+1e-9:
                        a=(x1+ux*t,y1+uy*t); bb=(x1+ux*(t+pw),y1+uy*(t+pw))
                        Q=Polygon([a,bb,(bb[0]+nx*pd,bb[1]+ny*pd),(a[0]+nx*pd,a[1]+ny*pd)])
                        if rem.buffer(1e-6).contains(Q): ok=True;break
                        t+=0.25
                    if ok:break
                if ok: lvl=name if lvl=='building' else ('full' if name=='full' else lvl)
            if lvl=='full': break
        best[ang]=lvl
    res[id]=dict(scale=round(s,2),bounds=[round(v,1) for v in (maxx-minx,maxy-miny)],fits=best)
    print(id,res[id])
json.dump(res,open('fit.json','w'),ensure_ascii=False)
