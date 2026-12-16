import json,re,html
from svg import lotsvg
GEO=json.load(open('fit3.json'))['geo']
D={d['id']:d for d in json.load(open('suumo/det.json'))}
E=lambda s: html.escape(str(s),quote=True)
def tsubo(a):
    m=re.findall(r'([\d.]+)m2',a); 
    return [round(float(x)/3.30579,1) for x in m]
def co(d):
    q=d.get('問い合わせ先','')
    m=re.match(r'(.*?)\s*TEL',q); name=(m.group(1) if m else q[:30]).strip()
    t=re.search(r'取引態様：\s*＜([^＞]+)＞',q)
    return name+(f'（{t.group(1)}）' if t else '')
def setsubi(d):
    s=d.get('その他概要・特記事項','')
    m=re.search(r'設備：([^、]*(?:、[^、担]*)*)',s)
    return m.group(1).strip() if m else '記載なし'
# id, rank, area label, note(s)
C=[
('nc_21246854','◎','君津市 山滝野（平山駅 徒歩24分）','家を<b>真南に向けたまま</b>、家と駐車場（6×6.2m）が入る。家のまわりは最低0.5mに加えて<b>さらに数m余る</b>','北33.9m・西24.8m・南19.9m・東18.5mの台形（区画図の記載）。道路は西側','約151坪で、候補の中で一番余裕がある。区画図の誤差があっても問題にならない広さ。道路が西なので、玄関と駐車場は西側に回す。宅地・更地で公営水道あり。道路の幅と種類の記載がないので確認する。都市計画区域外。'),
('nc_20662605','○','富津市 佐貫（佐貫町駅 車1.7km）','家を<b>南西へ5〜10°</b>振ると、家と駐車場（6×6.2m）が入り、家のまわりに<b>さらに約0.75mの余裕</b>がある','約24×13〜16mの平行四辺形。道路は東側に15m','約103坪・200万円。地目が<b>畑</b>なので農地転用の許可が要る（農用地区域だと転用できない）。都市計画区域外。'),
('nc_78539995','△','富津市 下飯野・区画2（青堀駅 車2.1km）','家は真南向きで入るが、駐車場は最小（5×5m）。家を南東へ10°振れば6×6.2mも取れるが、そのときの余裕は<b>ほぼゼロ</b>','<b>旗竿地</b>。奥の本体が約15.6×14.6〜19.0m、道路までの通路（竿）が幅3.5m×長さ約19m','約133坪の分譲地（480万円の区画）だが、面積の約15%が通路。竿の部分に縦に車を並べることはできる。<b>市街化調整区域</b>なので、分譲として建築の許可が取れているかを確認。7.5m舗装の県道。'),
('nc_77909675','△','君津市 青柳（久留里駅 徒歩9分）','家は真南向きで入るが、<b>駐車場は1台分（2.5×5m）しか取れない</b>','北9m＋8m・東16.2mの台形（南と西が長い）。道路は北と東（東は8.5m幅）','約87坪でぎりぎり。2台分の駐車場と将来のガレージは取れない。地目に<b>畑</b>が含まれるので、畑の部分は農地転用の許可が要る。'),
]
X=[
('nc_22237346','富津市 佐貫（佐貫町駅 車1.3km）','<b>古家あり</b>。さらに北7.5m・東4mの角地だが、北の間口が約13.9mで、家に必要な14.65m（家13.65m＋両側0.5m）に対して、一番広いところでも<b>約15cm足りない</b>。まさに「ぴったり以下」。道路側の余白を詰めれば入る計算にはなるが、区画図の誤差より小さい差なので、測量図で間口14.7m以上と確かめられない限り候補にしない。',True),
('nc_79171846','富津市 亀田（佐貫町駅 徒歩12分）','敷地自体が45°振れた約18×11〜15mの土地。家を<b>約40°振って中庭を南西に向けたときだけ</b>、家と駐車場が<b>余裕ゼロでぴったり</b>入る。真南向きでは入らない。区画図の誤差で入らなくなるうえ、中庭の向きも設計の前提から外れるので候補から外した。図はそのぴったりの配置。',False),
('nc_22190712','君津市 根本（君津駅 車9.3km）','<b>古家あり</b>。さらに約88坪あるが、南に向かって三角形に細くなる形。奥行き11.92mを取ると、幅は最大でも約12.3mしかなく、家（14.65m）がどの向きでも入らない。',True),
('nc_22296625','君津市 宮下（君津駅 車6.1km）','北18m・西6mの角地だが、くさび形。奥行き11.92mを取ると、幅は最大でも約9.6m。',True),
('nc_78962663','君津市 久留里市場（久留里駅 徒歩9分）','約96坪あるが、凹凸の多い形。奥行き11.92mを取ると、幅は最大でも約8.8m。',True),
]
HZ={
'nc_21246854':('<b>区域の外</b>。土砂災害警戒区域は最寄りの急傾斜地まで約330m・土石流まで約400m。東の小櫃川の谷に洪水の浸水想定（想定最大・0.5m未満）があり、区域の端まで約45mだが、敷地は川より約8〜10m高い段丘の上（標高約48m）。津波・高潮は対象外。',
  '山滝野の中での被害報告は見つからなかった。ただし9月の台風25号で、<b>同じ松丘地区の広岡（松丘スポーツ広場）に土砂が流れ込み</b>、近くの久留里線（上総松丘〜上総亀山）は盛土が崩れて<b>鉄道での復旧が断念</b>された（平山駅を通る区間。もともと2027年3月に廃止予定）。'),
'nc_20662605':('<b>区域の外</b>（区画図の地番615と周りの道から、佐貫の中心の交差点の北側と推定）。南を流れる染川沿いに洪水の浸水想定（想定最大）があり約120m、周りの斜面に急傾斜地の警戒区域が点在（最寄り約130m）。標高約20m。津波・高潮は1.6km以上離れている。',
  '佐貫での被害報告は見つからなかった（富津市で報告された被害は志駒・金谷・湊川（花輪）など市の南部）。'),
'nc_21440127':('<b>区域の外</b>。標高約9m。海側に津波の浸水想定（約290m先）と高潮の浸水想定（約510m先）。洪水・土砂災害の区域は1km以上離れている。位置はSUUMOの地図（付近住所）によるもので、紹介文に「海岸まで徒歩5分」とあるため、<b>海側に寄った位置なら津波の浸水想定（0.3m未満）の端にかかる可能性</b>がある（基準では0.5m未満は「注意」）。地番で正確な位置を確認する。',
  '篠部での被害報告は見つからなかった。'),
'nc_78539995':('<b>区域の外</b>。標高約9mの平地で、半径600m以内に洪水・土砂災害・津波・高潮の区域がない。',
  '下飯野での被害報告は見つからなかった。'),
'nc_77909675':('<b>区域の外</b>（国道410号の西側の角地と推定・標高約40m）。東の山すそに急傾斜地の警戒区域（約160〜200m）、西に洪水の浸水想定（想定最大・約300m）、家屋倒壊等氾濫想定区域は約550m。',
  '青柳の中での被害報告は見つからなかった。ただし9月の台風25号で、<b>小櫃川が久留里（雨城橋）で氾濫危険水位</b>を超えて川沿いに泥が流れ込み、同じ久留里地区で上総小学校のグラウンドへの土砂流入、旧久留里中学校の法面崩落、久留里城址のがけ崩れがあった。'),
}
D_OUT=[
('nc_21440127','富津市 篠部','<b>古い家がある</b>（土地状況「古家有り」）。解体に木造で約100〜200万円かかるので外した。（形の判定では○、ハザードマップでも区域の外だった）'),
('nc_74672796','君津市 大野台','<b>実際に被害が出た地区</b>。2026年9月の台風25号で、県道 久留里鹿野山湊線が<b>「君津市大野台」で路肩崩落</b>し全面通行止めになった（千葉県災害対策本部の資料）。同じ大野台の中で土砂の被害が出ているので外した。敷地のまわり約90mにも急傾斜地の警戒区域がある。（形の判定では◎だった）'),
('nc_21375037','君津市 平山','<b>ハザードマップで危険な区域の中</b>。SUUMOの地図の位置が<b>土石流の土砂災害警戒区域</b>の中で、集落のほぼ全体が区域に入っている。<b>古家もある</b>。さらに9月の台風25号で、同じ松丘地区で土砂の流入や孤立があり、平山駅を通る久留里線（久留里〜上総亀山）は盛土が崩れて鉄道での復旧が断念された。'),
('nc_21380418','富津市 富津','<b>ハザードマップで危険な区域の中</b>。<b>高潮の浸水想定区域</b>の中で、想定最大の深さは<b>0.5〜1m（一部1〜3m）</b>。平屋が中心のこの家では床上浸水になる深さ。津波の浸水想定区域も約30m先。8月と9月の大雨では、近くの富津公園でプールの機械室が水没した。'),
]
small=['nc_77604043','nc_78869256','nc_20883787','nc_20793963','nc_76783924','nc_20662334','nc_77971525','nc_22314860','nc_20887061','nc_75756470','nc_78710944','nc_78710945']
smallnote={'nc_77604043':'建築条件付き（指定の会社で建てる）','nc_20793963':'農地転用が必要','nc_22314860':'古家あり・三角形の土地で家が入らない・商業地域','nc_20883787':'セットバック要','nc_77971525':'水は井戸'}
no=[('nc_78311965','市街化調整区域で「基本的に建築不可」・水道の引き込み不可と明記'),]
yama=['nc_20736128','nc_78710959','nc_78710934','nc_21639468','nc_78710936','nc_78710937','nc_21614338','nc_78835672','nc_21614339','nc_78710939','nc_78710940','nc_21614340','nc_78710941','nc_78835671','nc_78832708','nc_78710946']
used=set([c[0] for c in C]+[x[0] for x in X]+[x[0] for x in D_OUT]+small+[n[0] for n in no]+yama)
assert used==set(D), set(D)^used
def road(d):
    r=d.get('私道負担・道路','') or ''
    if r=='無' or r=='': return '記載なし'
    if r.startswith('無、'): return r[2:]+'（私道負担なし）'
    m=re.match(r'^([\d.]+)m2、(.*)$',r)
    if m: return m.group(2)+f'（私道負担 {m.group(1)}㎡）'
    return r
def card(id,rank,area,fit,shape,note):
    d=D[id]; a=d.get('土地面積',''); ts=tsubo(a)
    tsu='〜'.join(f'{t}坪' for t in ts)
    rows=[('価格',d.get('価格','').replace('(土地のみの価格です)','')),('広さ',f"{re.sub(r'（[^）]*坪）','',a)}（約{tsu}）"),('道路',road(d)),('地目',d.get('地目','')),('用途地域',d.get('用途地域','')),('建ぺい率・容積率',d.get('建ぺい率・容積率','') if d.get('建ぺい率・容積率','-')!='-' else '記載なし'),('今の状態',d.get('土地状況','')),('設備',setsubi(d)),('交通',d.get('交通','')),('所在地',re.sub(r'(千葉県君津市青柳){2}','千葉県君津市青柳',d.get('所在地',''))),('売主・仲介',co(d)),('掲載日',d.get('情報提供日',''))]
    if d.get('諸費用','-') not in ('-',''): rows.insert(2,('諸費用',d['諸費用']))
    dl=''.join(f'<tr><th>{E(k)}</th><td>{E(v)}</td></tr>' for k,v in rows)
    return f'''<div class="lot"><div class="lothead"><span class="rk">{rank}</span><div><h3>{E(area)}</h3><p class="price">{E(d.get('価格','').replace('(土地のみの価格です)','').strip())}<span>・約{tsu}</span></p></div></div>
<div class="fit"><div class="fitfig">{lotsvg(GEO[id])}</div><div class="fittxt"><p class="verdict">{fit}</p><p class="shape"><b>形と寸法</b>：{shape}</p></div></div>
<p>{note}</p>
<div class="hz"><p><b>ハザードマップ</b>：{HZ[id][0]}</p><p><b>2026年の大雨の被害</b>：{HZ[id][1]}</p></div>
<table class="kv">{dl}</table>
<p class="btns"><a class="btn sub" href="{E(d['url'])}">SUUMOで見る（{E(d['title'])}）</a></p></div>'''
def xcard(id,area,why,need=True):
    d=D[id]; ts=tsubo(d.get('土地面積',''))
    return f'''<div class="lot x"><div class="lothead"><span class="rk">✕</span><div><h3>{E(area)}</h3><p class="price">{E(d.get('価格','').strip())}<span>・約{'〜'.join(f'{t}坪' for t in ts)}</span></p></div></div>
<div class="fit"><div class="fitfig">{lotsvg(GEO[id],need=need)}</div><div class="fittxt"><p class="verdict">{'家が入らない' if need else 'ぴったりすぎて候補外'}</p><p>{why}</p>{'<p class="note">点線＝家に必要な広さ（14.65×11.92m）を真南向きで置いた例。濃い赤が敷地からはみ出す部分。</p>' if need else ''}</div></div>
<p class="btns"><a class="btn sub" href="{E(d['url'])}">SUUMOで見る</a></p></div>'''
def row(id,extra=''):
    d=D[id]; a=d.get('土地面積',''); ts=tsubo(a)
    return f'''<tr><td class="n">{E(d.get('価格','').replace('(土地のみの価格です)','').strip())}</td><td>{E(re.sub(r'\[.*?\]','',d.get('所在地','')).replace('千葉県',''))}</td><td class="n">{'〜'.join(f'{t}坪' for t in ts)}</td><td>{E(d.get('地目',''))}・{E(road(d) if road(d)!='記載なし' else '道路の記載なし')}{('・'+E(extra)) if extra else ''}</td><td><a href="{E(d['url'])}">SUUMO</a></td></tr>'''
cards='\n'.join(card(*c) for c in C)
xcards='\n'.join(xcard(*x) for x in X)
def dcard(id,area,why):
    d=D[id]; ts=tsubo(d.get('土地面積',''))
    return f'''<div class="lot x"><div class="lothead"><span class="rk">✕</span><div><h3>{E(area)}</h3><p class="price">{E(d.get('価格','').strip())}<span>・約{'〜'.join(f'{t}坪' for t in ts)}</span></p></div></div><p>{why}</p><p class="btns"><a class="btn sub" href="{E(d['url'])}">SUUMOで見る</a></p></div>'''
dcards='\n'.join(dcard(*x) for x in D_OUT)
srows='\n'.join(row(i,smallnote.get(i,'')) for i in sorted(small,key=lambda i:float(re.findall(r'\d+',D[i]['価格'])[0])))
yrows='\n'.join(row(i) for i in sorted(yama,key=lambda i:float(re.findall(r'\d+',D[i]['価格'])[0])))
nrows='\n'.join(row(i,n) for i,n in no)
head=open('/home/user/courtyard-hiraya/index.html',encoding='utf-8').read()
css=re.search(r'<style>(.*?)</style>',head,re.S).group(1)
page=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>土地の候補（500万円以内・君津〜南房総）</title>
<style>{css}
.lot{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:16px 0}}
.lothead{{display:flex;gap:14px;align-items:flex-start}} .lothead h3{{margin:0;font-size:17px}}
.rk{{flex:none;width:40px;height:40px;border-radius:50%;background:var(--acc);color:#fff;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:700}}
.price{{margin:2px 0 0;font-size:20px;font-weight:700}} .price span{{font-size:14px;color:var(--sub);font-weight:400}}
.lot table.kv{{margin-top:8px}} .lot .btns{{margin:12px 0 0}} .lot .btn{{padding:9px 14px;font-size:14px}}
.scrollx{{overflow-x:auto}} table.list{{width:100%;min-width:640px;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:14px}}
table.list th,table.list td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}} table.list th{{background:#f4f4f2}} table.list .n{{white-space:nowrap}}
.fit{{display:flex;gap:16px;align-items:flex-start;margin:12px 0 4px;flex-wrap:wrap}} .fitfig{{flex:0 0 320px;max-width:100%}} .fitfig svg{{width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:8px}}
.fittxt{{flex:1 1 240px}} .verdict{{margin:0 0 8px;font-weight:700;font-size:15.5px}} .shape{{margin:0;font-size:14px}}
.hz{{background:#f6f3ec;border-left:4px solid #c9a227;padding:8px 12px;margin:10px 0;font-size:14.5px}} .hz p{{margin:4px 0}}
.lot.x .rk{{background:#888}} .lot.x .verdict{{color:#a33}}
.legend{{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--sub)}} .legend i{{display:inline-block;width:14px;height:10px;margin-right:4px;vertical-align:-1px}}
</style></head><body>
<header><p class="lead"><a href="./">← 中庭のある家（計画案）に戻る</a></p>
<h1>土地の候補（500万円以内・君津〜南房総）</h1>
<p class="lead">SUUMOに2026年12月16日時点で出ている、君津市・富津市・南房総市・鋸南町の500万円以内の土地42件を、<b>この家と駐車場が実際に入るかどうか</b>で分けました。<b>古い家が建っている土地は解体費がかかるので外しています。</b>面積だけでなく、各土地の区画図から敷地の形と寸法を読み取って家を置いて確かめ、さらに<b>ハザードマップと、2026年の大雨で実際に被害が出た場所</b>も確かめています。</p>
<div class="facts">
<div class="fact"><b>42件</b><span>500万円以内（君津17・富津22・南房総2・鋸南1）</span></div>
<div class="fact"><b>4件</b><span>候補（古家なし・形と寸法・災害リスクで確認済み）</span></div>
<div class="fact"><b>4件</b><span>家は入るが古家や災害リスクで外した</span></div>
<div class="fact"><b>0件</b><span>南房総市・鋸南町で使える土地</span></div>
</div></header>
<main>
<section class=brief>
<h2 id="kijun">選定の基準（土地を探すときは毎回この順でふるいにかける）</h2>
<ol>
<li><b>予算と場所</b>：土地の価格が500万円以内。君津市・富津市・南房総市・鋸南町。建築条件付き・建築不可・山林や原野は外す。<b>古い家が建っている土地（「古家有り」・上物あり・解体前提）も外す</b>（解体に木造で約100〜200万円、アスベスト調査や残置物の処分も加わるため）。市街化調整区域は建てられる許可が取れるかを確認する。</li>
<li><b>家と駐車場が入る形か</b>：家＋中庭＋塀（13.65×10.92m）のまわりに最低0.5mを足した<b>14.65×11.92mの長方形</b>がまるごと入り、さらに道路に面して<b>6.0×6.2mの駐車場</b>（だめなら最低5×5m）が取れること。家の向きは真南から45°まで振って試し、15〜20°以内が望ましい。家のまわりに<b>さらに0.5m以上の余裕</b>がある土地を本命にし、余裕0.25m以下は「ぴったり」として△、余裕ゼロは外す。形は区画図から写し取って登記面積で縮尺を合わせる。最後は測量図で確かめる。</li>
<li><b>ハザードマップ</b>（国土地理院 ハザードマップポータル）：次のどれかに<b>敷地が入っていたら外す</b>。
 <ul><li>土砂災害警戒区域・特別警戒区域（土石流・急傾斜地・地すべり）</li>
 <li>洪水の浸水想定（想定最大）が0.5m以上、または家屋倒壊等氾濫想定区域</li>
 <li>津波・高潮の浸水想定が0.5m以上</li></ul>
 区域まで100m以内のもの、0.5m未満の浸水想定は、外さずに「注意」として書く。</li>
<li><b>直近の大雨で実際に被害が出た場所</b>：2026年は6月の台風7・8号、8月の「令和8年8月千葉豪雨」、9月の台風25号で君津・富津に被害が出た。<b>同じ大字（町名）の中で浸水・土砂崩れ・道路の崩落が報告されていたら外す</b>。隣の大字や同じ地区の被害は「注意」として書く。調べる先は、千葉県災害対策本部の資料・市の被害概要・報道。</li>
<li><b>位置の精度</b>：SUUMOの地図は「付近住所」の位置なので、区画図の地番・周りの道・航空写真から位置を絞り込む。絞り込めないときはそう書く。</li>
</ol>
<h2>家が入るかの確かめ方</h2>
<ul>
<li><b>家に必要な形</b>：家＋中庭＋塀で <b>東西13.65m×南北10.92m</b>（図面A-01）。その周りに、隣の土地との間を<b>最低0.5m</b>（民法234条）空けるので、<b>14.65m×11.92mの長方形</b>が敷地にまるごと入ることが条件です。面積が足りていても、形が細い・三角・凹凸があると入りません。</li>
<li><b>駐車場</b>：道路に面したところに <b>6.0×6.2m</b>（2台・後から2台用ガレージを建てられる）が取れるかを見ました。取れなければ最小の5×5m、それも無理なら1台分を確かめています。</li>
<li><b>家の向き</b>：この家は中庭を南に向ける設計です。真南（0°）から東西に5°ずつ、45°まで振って試しました。<b>15〜20°くらいまでの振れなら設計はほぼそのまま</b>、それ以上振ると中庭の日当たりが変わるので設計の調整が要ります。</li>
<li><b>寸法の出し方</b>：SUUMOの区画図から敷地の形を写し取り、登記の面積に合うよう縮尺を合わせ、図の方位で北を上にしています。区画図に寸法が書いてある土地は、その寸法と数%以内で合うことを確かめました。</li>
<li><b>余裕</b>：区画図は数十cmずれることがあるので、最低の0.5mに加えて家のまわりに<b>さらに何m余るか</b>も計算しました。余裕が0.5m以上なら区画図の誤差を吸収できます。<b>余裕が0.25m以下は「ぴったり」</b>とみなし、測量図で確かめるまで本命にしません。余裕ゼロの土地は候補から外しました。なお、道路に面した側は民法の0.5mの決まりはかかりませんが、工事・雨どい・塀のために道路側も0.5m空けて計算しています（安全側）。</li>
<li>理想の長方形でも、家と駐車場が入るには<b>約235〜250㎡以上</b>が要ります。実際は形のロスがあるので、<b>約290㎡（88坪）以上</b>がひとつの目安です。</li>
<li><b>注意</b>：区画図は概略です。申し込む前に<b>測量図（できれば確定測量図）</b>と、境界杭・擁壁・高低差を現地で確認し、工務店に配置を描いてもらってください。</li>
</ul>
<p class="legend"><span><i style="background:#c8371e;opacity:.8"></i>家＋中庭（13.65×10.92m）</span><span><i style="background:#3d8b5a"></i>駐車場</span><span><i style="background:#9a9a9a"></i>道路に面した辺</span><span>寸法は区画図から読み取った概算</span></p>

<h2>見方と、買う前に確認すること</h2>
<ul>
<li>◎＝家をほぼ真南（15°以内）に向けて、家と駐車場（6×6.2m）が<b>余裕をもって</b>入り、大きな確認事項がない。○＝余裕をもって入るが、農地転用・市街化調整区域など確認が要る。△＝入るが、<b>余裕が0.25m以下でぴったりに近い</b>・家の向きを大きく振る・駐車場が足りない、のどれか。✕＝家が入らない、または余裕ゼロ。</li>
<li><b>価格のほかにかかるお金</b>：仲介手数料（800万円以下の土地は最大33万円（税込））、農地転用の申請（数十万円）、上下水道の引き込み、地盤改良、造成。</li>
<li><b>光回線が引けるか</b>（この家では必須）、<b>土砂災害・浸水のハザードマップ</b>（2028年以降に入居する新築は、土砂災害特別警戒区域などにあると住宅ローン減税の対象外）、<b>道路</b>（市街化区域・第一種住居地域などの都市計画区域の中は、建築基準法の道路に2m以上接していることが必要）を、申し込む前に確認します。</li>
<li>「都市計画区域外」の土地は、用途地域や建ぺい率の決まりが基本的にありません。木造2階建てなので建築確認は必要です。</li>
<li><b>南房総市・鋸南町は、SUUMOでは使える土地がありませんでした</b>（3件とも山林）。南房総市の住宅取得奨励金を使うなら、地元の不動産会社や市の空き家バンクも探します。</li>
<li>掲載内容は変わります。最新の状態はSUUMOの各ページで確認してください。</li>
</ul>

<h2>候補（4件）</h2>
{cards}

<h2>家は入るが、古家や災害リスクで外した土地（4件）</h2>
<p class=note>古い家がある土地は解体費がかかるので外しました。ほかの3件はハザードマップと、2026年の大雨の被害を確かめて外しました。</p>
{dcards}

<h2>面積はあるが、形が合わない・ぴったりすぎる土地（5件）</h2>
<p class=note>以前「◎」にしていた佐貫（490万円）と根本（440万円）も、形を確かめると家が入りませんでした。亀田（200万円）は入るものの余裕がゼロなので外しています。</p>
{xcards}

<h2>広さが足りない土地（12件・約73坪以下）</h2>
<p class=note>どれも約243㎡以下で、家と駐車場が入る最低の広さ（約235〜250㎡・理想の長方形の場合）に届かないか、ぎりぎりで形のロスを吸収できません。</p>
<div class=scrollx><table class=list><tr><th>価格</th><th>所在地</th><th>広さ</th><th>地目・道路など</th><th></th></tr>
{srows}
</table></div>

<h2>そもそも住宅に向かない土地（17件）</h2>
<h3>建てられない（1件）</h3>
<div class=scrollx><table class=list><tr><th>価格</th><th>所在地</th><th>広さ</th><th>地目・道路など</th><th></th></tr>
{nrows}
</table></div>
<h3>山林・原野などの大きな土地（16件）</h3>
<p class=note>ほとんどが道路の記載がないか、0.9〜2.3m幅の道にしか接していません。伐採・造成・道路づくりに大きな費用がかかり、住宅ローンの担保としても評価されにくいので、今回の家には向きません。</p>
<div class=scrollx><table class=list><tr><th>価格</th><th>所在地</th><th>広さ</th><th>地目・道路など</th><th></th></tr>
{yrows}
</table></div>

<h2>出典</h2>
<ul class=note>
<li><a href="https://suumo.jp/tochi/chiba/sc_kimitsu/">SUUMO 君津市の土地</a> ／ <a href="https://suumo.jp/tochi/chiba/sc_futtsu/">富津市の土地</a> ／ <a href="https://suumo.jp/tochi/chiba/sc_minamiboso/">南房総市の土地</a> ／ <a href="https://suumo.jp/tochi/chiba/sc_awagun/">安房郡（鋸南町）の土地</a>（2026年12月16日に確認）</li>
<li>ハザードマップ：<a href="https://disaportal.gsi.go.jp/">国土地理院 重ねるハザードマップ</a>（洪水・土砂災害・津波・高潮）、標高は<a href="https://maps.gsi.go.jp/">地理院地図</a>の数値標高モデル。2026年12月16日に確認。</li>
<li>2026年の大雨の被害：<a href="https://www.pref.chiba.lg.jp/bousai/bousai/documents/2026092806.pdf">千葉県災害対策本部会議資料（台風25号・9月28日）</a>、<a href="https://www.pref.chiba.lg.jp/bousai/bousai/documents/202608257.pdf">同（令和8年8月千葉豪雨・8月25日）</a>、<a href="https://www.city.kimitsu.lg.jp/uploaded/attachment/62523.pdf">君津市 台風第25号による被害等の概要（9月29日）</a>、<a href="https://www.city.futtsu.lg.jp/0000008685.html">富津市 県道上畑湊線通行止め</a>、<a href="https://www.chibanippo.co.jp/articles/1669530">千葉日報（9月22日）</a>、<a href="https://www.chibanippo.co.jp/articles/1707335">千葉日報（12月16日）</a>、<a href="https://news.mynavi.jp/article/20261023-5180113/">マイナビニュース（久留里線）</a>。</li>
<li>坪数は ㎡÷3.306 で計算。価格・面積・道路などはSUUMOの物件概要の記載どおりです。</li>
</ul>
</section>
</main></body></html>'''
open('/home/user/courtyard-hiraya/tochi.html','w',encoding='utf-8').write(page)
print(len(C),len(small),len(no),len(yama))
