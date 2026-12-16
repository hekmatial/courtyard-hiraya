import math,json,os,subprocess
P={'nc_21246854':(35.2661861762176,140.053433470912,'山滝野'),
'nc_74672796':(35.2753912450489,139.996567401018,'大野台'),
'nc_20662605':(35.2620869852771,139.885271571536,'佐貫畑'),
'nc_21440127':(35.2980950875941,139.845322049778,'篠部'),
'nc_21380418':(35.3140285162105,139.817409588481,'富津'),
'nc_78539995':(35.3210559536892,139.859847716634,'下飯野'),
'nc_21375037':(35.2736591497224,140.065586341861,'平山'),
'nc_77909675':(35.3058211232634,140.07231305472,'青柳')}
L=['01_flood_l2_shinsuishin_data','01_flood_l1_shinsuishin_newlegend_data','01_flood_l2_kaokutoukai_hanran_data','01_flood_l2_kaokutoukai_kagan_data','02_naisui_data','03_hightide_l2_shinsuishin_data','04_tsunami_newlegend_data','05_dosekiryukeikaikuiki','05_kyukeishakeikaikuiki','05_jisuberikeikaikuiki']
z=16;R=3
def tile(lat,lon):
    n=2**z; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; return x,y
urls=[]
for id,(la,lo,nm) in P.items():
    x,y=tile(la,lo); tx,ty=int(x),int(y)
    for dx in range(-R,R+1):
        for dy in range(-R,R+1):
            for l in L+['std']:
                base='https://cyberjapandata.gsi.go.jp/xyz/std' if l=='std' else f'https://disaportaldata.gsi.go.jp/raster/{l}'
                f=f'tiles/{l}_{z}_{tx+dx}_{ty+dy}.png'
                if not os.path.exists(f): urls.append(f'{base}/{z}/{tx+dx}/{ty+dy}.png {f}')
open('urls.txt','w').write('\n'.join(sorted(set(urls))))
print(len(set(urls)))
