"""「海が見える千葉県の家」（umi/index.html）を umi.json から作る。CSS は tools/shisan/mk_shisan.py のものを使う。
  python3 tools/umi/mk_umi.py                        → 公開用（写真なし。SUUMOへのボタン）
  python3 tools/umi/mk_umi.py --photos DIR OUT.html  → 手元用（DIR/<番号>/<番号>_0001.jpg を埋め込む。公開しない）
"""
import base64, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.dirname(os.path.dirname(HERE))
PH = sys.argv[2] if len(sys.argv) > 3 and sys.argv[1] == "--photos" else None
I = json.load(open(os.path.join(HERE, "umi.json"), encoding="utf-8"))["items"]; e = html.escape; T = 3.305785
CSS = re.search(r'CSS = """(.*?)"""', open(os.path.join(PUB, "tools", "shisan", "mk_shisan.py"), encoding="utf-8").read(), re.S)[1]
CSS += """
.v{display:inline-block;border-radius:6px;padding:2px 8px;font-size:12.5px;font-weight:600;white-space:nowrap}.v0,.v1{background:#e3f1e8;color:#14532d}.v2{background:#fdf0d5;color:#7a4300}.v3{background:#fbe3e0;color:#8f1d14}
.p0{color:#14532d}.p1{color:#7a4300}.p2{color:#8f1d14}.grp td{background:#eef2f7;font-weight:600}.rank tr>:last-child{text-align:right}.rank .grp td{text-align:left}.rank td small{color:var(--sub);white-space:nowrap}
.tally{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.tally div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}.tally b{display:block;font-size:26px;line-height:1.3}.tally small{display:block;line-height:1.6}
.main{min-width:1000px}.main td,.main th{font-size:13.5px}.fig svg{max-width:640px}.fig svg text{font-size:10.5px!important}.fig .bar{fill:#cfe0f5}.fig .d0,.fig .d1{fill:#1f7a4d}.fig .d2{fill:#c77700}.fig .d3{fill:#c0392b}.fig .nm{fill:var(--ink)}.fig .dot{stroke:#fff;stroke-width:1.5}.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;color:var(--sub);margin:0 0 8px}.key i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.fit{margin-top:16px}.fit .cmp{min-width:0}.fit td:nth-child(2){min-width:5.5em}
@media(max-width:640px){.tally{grid-template-columns:1fr 1fr}}"""
V = ["◎ 届かない", "○ 届かない見込み", "△ 境目・要確認", "× 届くおそれ"]
W = ["外", "すぐ外・要確認", "境目", "区域の中"]; wtag = lambda x: f'<span class="v v{(0, 2, 2, 3)[x["other_v"]]}">{W[x["other_v"]]}</span>'; m = [sum(x["other_v"] == k for x in I) for k in range(4)]
n = [sum(x["verdict"] == k for x in I) for k in range(4)]
man = lambda v: f"{v:,}万円"; tag = lambda x: f'<span class="v v{x["verdict"]}">{V[x["verdict"]]}</span>'
ul = lambda a: "<ul>" + "".join(f"<li>{e(s)}</li>" for s in a) + "</ul>"
el = lambda x: "不明" if x["elev"] is None else f'約{x["elev"]:g}m' + ("" if x["elev_sure"] else "（推定）")
diff = lambda x: "—" if x["diff"] is None else ("ほぼ同じ" if abs(x["diff"]) < .12 else f'{"+" if x["diff"] > 0 else "−"}{abs(x["diff"])*100:.0f}%')
age = lambda x: "新築" if x["built"][:7] in ("2026-08", "2026-09") else f'築{2026 - int(x["built"][:4])}年'
P = [x for x in I if x["card"]]; by = {x["nc"]: x for x in I}
lk = lambda x: f'<a href="#n{x["nc"]}">{e(x["name"])}</a>' if x["card"] else f'<a href="{x["url"]}" target="_blank" rel="noopener">{e(x["name"])}</a>'

def pic(x):
    if PH:
        out = ""
        for k in x["photo"]:
            b = base64.b64encode(open(os.path.join(PH, x["nc"], f'{x["nc"]}_{k}.jpg'), "rb").read()).decode()
            out += f'<img alt="{e(x["name"])}の写真" src="data:image/jpeg;base64,{b}">'
        return out
    return f'<a class="photo" href="{x["url"]}" target="_blank" rel="noopener"><b>写真を見る</b><span>SUUMOの広告が開きます</span></a>'

def chart():   # 横棒＝市町の津波の最大の高さ、丸＝家の標高
    X = lambda v: 168 + min(v, 25) / 25 * 236; h = 21; s = ""; H = 34 + len(I) * h
    for v in range(0, 26, 5): s += f'<line x1="{X(v):.0f}" x2="{X(v):.0f}" y1="26" y2="{H}" class="g"/><text x="{X(v):.0f}" y="18" text-anchor="middle">{v}m</text>'
    for i, x in enumerate(I):
        y = 34 + i * h + h / 2
        s += f'<text x="161" y="{y+4:.0f}" text-anchor="end" class="nm">{e(x["name"])}</text><rect x="{X(0):.0f}" y="{y-6:.0f}" width="{X(x["nankai_max"])-X(0):.1f}" height="12" rx="3" class="bar"><title>{e(x["city"])}の南海トラフの津波の最大の高さ {x["nankai_max"]}m</title></rect>'
        if x["elev"] is None: s += f'<text x="{X(x["nankai_max"])+8:.0f}" y="{y+4:.0f}">家の標高は不明</text>'
        else:
            over = x["elev"] > 25
            s += f'<circle cx="{X(x["elev"]):.1f}" cy="{y:.1f}" r="5.5" class="dot d{x["verdict"]}"><title>{e(x["name"])} 標高{el(x)}　{V[x["verdict"]]}</title></circle>'
            if over: s += f'<text x="{X(25)-12:.0f}" y="{y+4:.0f}" text-anchor="end">{x["elev"]:g}m（図の外）</text>'
    return f'<svg viewBox="0 0 420 {H+6}" role="img" aria-label="家の標高と、市町ごとの南海トラフの津波の最大の高さの図。数字は下の表と同じ">{s}</svg>'

GN = ["", "どの想定でも区域の外", "区域のすぐ外か境目", "近くの大津波では浸水（場所が不明の家も含む）", "南海トラフでも届くおそれ"]
sc = lambda t, m: f'<td><b class="p{0 if t[0] >= m * .7 else 1 if t[0] >= m * .3 else 2}">{t[0]}</b><br>{e(t[1])}</td>'
rk = ""
for g in (1, 2, 3, 4):
    rk += f'<tr class="grp"><td colspan="8">津波：{GN[g]}（{sum(x["grp"] == g for x in I)}軒）</td></tr>'
    rk += "".join(f'<tr><td class="n"><b>{x["rank"]}</b></td><th>{lk(x)}{"<br><b>吉永のピックアップ</b>" if x.get("pick") else ""}</th><td class="n">{man(x["price"])}</td>{sc(x["dis"]["dosha"], 20)}{sc(x["dis"]["mizu"], 10)}{sc(x["dis"]["yure"], 10)}{sc(x["dis"]["tate"], 10)}<td class="n"><b>{x["pts"]}</b>{f"<br><small>津波の深さ −{x['dis']['pen']}</small>" if x["dis"]["pen"] else ""}</td></tr>' for x in I if x["grp"] == g)
rows = "".join(f'<tr><td>{tag(x)}</td><th>{lk(x)}{"<br><b>吉永のピックアップ</b>" if x.get("pick") else ""}<br><span class="note">{e(x["station"]) if x["station"] != "-" else "駅の記載なし"}</span></th><td class="n">{man(x["price"])}</td><td class="n">{age(x)}</td><td class="n">{el(x).replace("（推定）", "<br>（推定）")}</td><td class="n">{x["nankai_max"]}m</td><td>{e(x["why"])}</td><td>{wtag(x)}<br>県の最大の想定：{e(x["ken"])}{"<br>" + e(x["ken10"]) if x["ken10"] else ""}</td><td>{e(x["view"])}</td><td class="n">{diff(x)}</td></tr>' for x in I)
cards = ""
for x in P:
    kv = [("価格", man(x["price"])), ("最寄り駅", x["station"]), ("土地・建物", f'{x["land"]:g}㎡（{x["land"]/T:.1f}坪）・{x["bldg"]:g}㎡（{x["bldg"]/T:.1f}坪）・{x["layout"]}'), ("完成", f'{x["built"][:4]}年{int(x["built"][5:7])}月（{age(x)}）'), ("判定の理由", x["why"]), ("県の最大の想定", x["ken"]), *([("大津波警報10mの想定", x["ken10"])] if x["ken10"] else []), ("津波以外の災害", x["hazard"]),
          ("津波が来るまでの時間", f'{x["city"]}では、早い所で地震の約{x["nankai_1m"]}分後に高さ1mの津波（南海トラフの場合）' + (f'。近くの地震（元禄地震と同じ型）では、近くの海岸「{x["near"][0]}」に第一波が約{x["near"][1]:.0f}分で来る計算' if x["near"] and (x["elev"] or 0) < 50 else "")), ("掲載の確認", f'2026年12月23日に掲載中・SUUMOの物件番号 {x["nc"]}')]
    cards += (f'<section class="card" id="n{x["nc"]}"><h3><span class="rk">{x["rank"]}位</span>{e(re.sub(r"（[0-9,]+万円）", "", x["name"]))}　<span style="white-space:nowrap">{man(x["price"])}</span></h3><div class="two"><div class="pic">{pic(x)}</div><div><p style="margin:0 0 6px;line-height:2.1">南海トラフ {tag(x)}<br>それ以外の津波 {wtag(x)}{"<br><b>吉永が見た目でピックアップした家</b>" if x.get("pick") else ""}</p><h4>海の見え方</h4><p style="margin:4px 0">{e(x["view"])}</p><h4>良い点</h4>{ul(x["good"])}</div></div>'
      f'<div class="split"><div><span>家の標高</span><b>{el(x)}</b><small>{"広告の地図の位置で測った値" if x["elev_sure"] else "場所を写真や町の位置から推定した値"}</small></div><div><span>南海トラフの最大の高さ</span><b>{x["nankai_max"]}m</b><small>{e(x["city"])}の海岸でいちばん高い所</small></div><div><span>相場との差</span><b>{diff(x) if x["diff"] is not None else "比べられない"}</b><small>{f"計算した相場 約{round(x['fair']/10)*10:,}万円（眺めは入れていない）" if x["fair"] else "条件の近い家が少ない"}</small></div></div>'
      f'<div class="two"><div><h4>気になる点</h4>{ul(x["bad"])}</div><div><h4>買う前に聞くこと</h4>{ul(x["ask"])}</div></div><table class="kv">{"".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in kv)}</table></section>')
tbl = lambda h, rs: '<div class="scroll"><table class="cmp"><tr>' + "".join(f"<th>{e(c)}</th>" for c in h) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rs) + "</table></div>"
CITY = [["館山市", "11m", "約30分", "17.0m"], ["南房総市", "9m", "約32分", "25.2m"], ["鴨川市", "8m", "約40分", "17.1m"], ["一宮町", "7m", "約70分", "10.2m"], ["勝浦市", "6m", "約41分", "16.4m"], ["富津市", "5m", "約35分", "6.9m"], ["山武市", "5m", "約81分", "7.7m"], ["旭市", "5m", "約80分", "16.9m"]]
KANAYA = [["南海トラフの津波", "△ 境目", "国の浸水図の外（約90m）。市の海岸での最大の高さは5mで、敷地との差は約1.6m"],
 ["大津波警報10mの津波", "× 区域の中", "市の津波ハザードマップで浸水区域の中。すぐ前の海岸（芝崎）の高さは7.6mの想定で、敷地より約1m高い"],
 ["県の最大の想定の津波", "△ すぐ外", "区域まで約40m。県が2018年に公表した、相模トラフなどを含む想定"],
 ["元禄地震（1703年）と同じ型の津波", "○ 届かない見込み", "芝崎の海岸で高さ3.4m。ただし第一波は約7分、いちばん高い波は約25分で来る計算"],
 ["高潮", "△ 区域の外だが近い", "想定区域まで約50m。2017年10月の台風21号では、金谷地区などで床上浸水が3棟あった"],
 ["土砂災害", "△ 区域の外だが近い", "土石流と急な斜面の警戒区域まで、それぞれ約90m"],
 ["道路の寸断", "△ 実績あり", "2026年9月の台風25号で、金谷から南の国道127号の斜面が崩れた。通行止めは11月27日まで約2か月続いた"]]
EXCL = [["南房総市千倉町瀬戸", "680万円", "海が見える平屋だが、人に貸している家で、すぐには住めない"],
 ["勝浦市守谷（新築）", "3,790万円", "海まで徒歩3分だが、海が見えるとは書かれていない"],
 ["鋸南町保田", "1,580万円", "海まで徒歩1分だが、写真のバルコニーから見えるのは住宅地"],
 ["大網白里市北今泉", "2,990万円", "「海を望む」とあるが、写真に海が写っていない。海から約600m離れた低い土地"],
 ["木更津市千束台1丁目", "3,790万円", "「東京湾を見下ろす丘陵地」は町の説明で、家から海が見えるとは書かれていない。津波の区域からは約1km離れている（中古7件のページに掲載中の家）"],
 ["富津市金谷（3,500万円・1989年築）", "3,500万円", "眺望良好とあるが山の眺め。写真ではアパートの造り"]]
a, b = by["22213600"], by["22462961"]; al = lambda x: f'<a href="#n{x["nc"]}">{e(x["name"])}</a>'
photo_n = sum(x["view_photo"] for x in I)
out = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>海が見える千葉県の家（4,000万円以下）と南海トラフの津波</title><style>{CSS}</style></head><body>
<header><p class="note"><a href="../index.html">← トップに戻る</a></p><nav class="tabs"><a href="../hikaku.html">吉永が見た目でピックアップした家<span>木更津・袖ケ浦・富津の中古7件</span></a><a href="../shisan/">Claude Codeがリサーチした家<span>千葉県全体から選んだ20件（価格帯ごとに10件）</span></a><a class="on" aria-current="page" href="./">海が見える家と津波<span>4,000万円以下の千葉25軒・神奈川43軒</span></a></nav><nav class="band" aria-label="県"><a class="on" aria-current="page" href="./">千葉県（25軒）</a><a href="kanagawa.html">神奈川県（43軒）</a></nav>
<h1>海が見える千葉県の家（4,000万円以下）<br>津波と災害の安全順</h1><p>SUUMOに2026年12月23日時点で載っている4,000万円以下の一戸建てから、広告に「海が見える」とある25軒を選び、津波や土砂災害の危険を1軒ずつ調べて、安全な順に並べました。判定は、国と県の公表資料からの見立て（仮説）です。</p></header><main>
<div class="ans"><p><b>25軒のうち{n[0]+n[1]}軒は、南海トラフの津波が届かない見込みです。</b>{n[3]}軒は届くおそれがあり、残りの{n[2]}軒は境目か、場所の確認が必要です。</p>
<p>津波と、土砂・高潮・洪水・揺れをまとめて見た安全の1位は{lk(b)}（{man(b["price"])}・標高約90m）です。ただし<b>建築確認の申請どおりに建てていないため、ローンが使えません</b>。</p>
<p>ローンを使って普通に住む家として現実的なのは、4位の{lk(a)}（{man(a["price"])}・新築）です。ただし<b>津波の区域の境目</b>なので、敷地の正確な標高の確認が前提です。</p>
<p>安心して勧められる家は1軒もありませんでした。津波が届かない高台の家は、土砂災害や建物に問題があります。</p></div>
<h2 id="rank">災害の安全で並べた25軒の順位</h2><p>まず津波で4つの組に分け、同じ組の中を、津波以外の災害と建物の点（50点満点）で並べました。値段・広さ・眺めは順位に入れていません。</p>
<div class="scroll"><table class="main rank"><tr><th>順位</th><th>物件</th><th>価格</th><th>土砂災害<br>（20点）</th><th>高潮・洪水<br>（10点）</th><th>強い揺れ<br>（10点）</th><th>建物の強さ<br>（10点）</th><th>合計</th></tr>{rk}</table></div>
<p class="note">「強い揺れ」の％は、30年以内に震度6弱以上の揺れにあう確率です。距離はどれも地図の印から測ったので、数十mの誤差があります。浸水する想定の家は、津波が深いほど点を引きました（5〜10mで10点、3〜5mで6点、それ以下と場所が不明の家は3点。0.3m未満は引かない）。</p>
<h2>南海トラフの津波の集計</h2><div class="tally">
<div><span class="v v0">◎ 届かない</span><b>{n[0]}軒</b><small>県の最大の想定でも、津波の区域の外</small></div><div><span class="v v1">○ 届かない見込み</span><b>{n[1]}軒</b><small>国の浸水図の外で、標高も市の最大の高さより2m以上高い</small></div>
<div><span class="v v2">△ 境目・要確認</span><b>{n[2]}軒</b><small>標高に余裕がない、または正確な場所が分からない</small></div><div><span class="v v3">× 届くおそれ</span><b>{n[3]}軒</b><small>国の浸水図の中か端、または海のすぐそばの低い土地</small></div></div>
<h2>南海トラフ以外の津波</h2><p><b>千葉県の海沿いでは、南海トラフより相模トラフなど近くの地震のほうが危険です。</b>津波が高く、数分で来る所があります。県の最大の想定（千年に一度か、それより少ない規模）と、気象庁が「大津波警報10m」を出したときの想定の、悪いほうで分けました。</p><div class="tally">
<div><span class="v v0">外</span><b>{m[0]}軒</b><small>標高80m以上の高台の家だけ</small></div><div><span class="v v2">すぐ外・要確認</span><b>{m[1]}軒</b><small>区域のすぐ近くか、正確な場所が分からない</small></div><div><span class="v v2">境目</span><b>{m[2]}軒</b><small>敷地が区域の端にかかるかもしれない</small></div><div><span class="v v3">区域の中</span><b>{m[3]}軒</b><small>浸水する想定になっている</small></div></div>
<p>南海トラフでは「届かない見込み」の10軒のうち、{sum(x["verdict"]<2 and x["other_v"]==3 for x in I)}軒（{"・".join(lk(x) for x in I if x["verdict"]<2 and x["other_v"]==3)}）は、こちらでは区域の中です。どの津波でも区域の外なのは、{"・".join(lk(x) for x in I if x["other_v"]==0)}の{m[0]}軒だけです。</p>
<h2 id="kanaya">吉永がピックアップした富津市金谷の家は？</h2><div class="ans"><p><b>津波には弱い場所です。南海トラフでは境目ですが、「大津波警報10m」が出るような津波では浸水する区域に入っています。</b></p><p>場所は国道127号の山側で、海岸まで約50m、標高は約6.6mです。広告の地図の印は、航空写真でも同じ形の2棟に重なりました。</p></div>
<div class="fit">{tbl(["災害", "見立て", "根拠"], KANAYA)}</div>
<p>逃げる時間も短い場所です。金谷で津波のときに使える市の指定避難場所は、南へ直線で約1.6km離れた金谷城（標高64m）だけで、そこへ向かう国道も浸水する想定です。買うなら、近くの高台へ数分で上がれる道があるかを、先に現地で確かめてください。　<a href="#n22016602">この家のカードを見る</a></p>
<h2>家の標高と、津波の高さ</h2><div class="fig"><p class="key"><span><i style="background:#cfe0f5;border-radius:3px"></i>市町の海岸での最大の高さ（南海トラフ）</span><span><i style="background:#1f7a4d"></i>届かない・届かない見込み</span><span><i style="background:#c77700"></i>境目・要確認</span><span><i style="background:#c0392b"></i>届くおそれ</span></p>{chart()}<p class="note">丸が家の標高です。丸が水色の棒より右にあるほど余裕があります。津波は陸をかけ上がるので、棒の先より少し高い所まで届くことがあります。</p></div>
<h2>津波の判定のくわしい一覧</h2><div class="scroll"><table class="main"><tr><th>判定</th><th>物件</th><th>価格</th><th>築年</th><th>標高</th><th>市町の<br>最大の高さ</th><th>判定の理由</th><th>南海トラフ以外の<br>津波の区域</th><th>海の見え方</th><th>相場との差</th></tr>{rows}</table></div>
<p class="note">海が写真で確かめられたのは{photo_n}軒で、残りの{len(I)-photo_n}軒は広告の文だけです。「相場との差」は眺めの価値を入れない計算で、海沿いでは誤差が大きく（地域により12〜47%）、参考程度の数字です。「—」は、条件が特殊で比べられない家です。</p>
<h2>上位10軒のくわしい内容</h2><p>安全の順です。上位でも、そのまま住めるとは限りません。「気になる点」を必ず見てください。</p>{cards}
<h2>市町ごとの津波の想定</h2>{tbl(["市町", "南海トラフの最大の高さ", "高さ1mの津波が来るまで", "県の最大の想定での高さ"], CITY)}
<p class="note">高さは満潮のときの海岸での値です。時間は、その市町でいちばん早い所の値です。県の最大の想定では、地震の数分後から海面が動き始める所があります。</p>
<h2>候補から外した家</h2>{tbl(["物件", "価格", "外した理由"], EXCL)}
<h2>調べ方</h2><ul><li><b>家の探し方</b>：銚子から富津までの海沿いの18市町にある662件の広告を読み、県全体も「海が見える」「オーシャンビュー」などの言葉で検索した。宣伝文だけの広告・土地・同じ家の重複を除き、25軒にした。</li>
<li><b>南海トラフの判定</b>：国（内閣府）が2025年3月に公表した浸水図（基本の5ケース分）を、海岸線を合わせて地図に重ね、家の位置と比べた。さらに、家の標高と、全11ケースでの市町の最大の高さを比べた。</li>
<li><b>県の想定</b>：千葉県が2018年に公表した津波浸水想定の区域を、重ねるハザードマップで調べた。</li><li><b>大津波警報10mの想定</b>：県が2012年に公表した予測図。特定の地震ではなく、内房・外房の海岸に7〜10mの津波が来た場合の浸水を示す。富津市の4軒と鴨川市貝渚の3軒は、市のハザードマップに家の位置を重ねて確かめた。ほかの家は、県の最大の想定だけで分けた。</li><li><b>近くの地震で津波が来る時間</b>：県の元禄地震の計算で、家に近い海岸の代表点の値。</li><li><b>土砂災害</b>：重ねるハザードマップの土石流・急な斜面・地すべりの警戒区域までの距離。100m以上20点、30〜100m14点、30m未満8点、区域の中3点、特別警戒区域のすぐそば0点。</li><li><b>高潮・洪水</b>：想定される最大の浸水区域までの距離。100m以上10点、30〜100m7点、30m未満3点、中0点。</li><li><b>強い揺れ</b>：防災科学技術研究所のJ-SHIS（2024年版）。35%未満10点、50%未満7点、70%未満4点、それ以上2点。砂地は液状化を考えて2点引いた。</li><li><b>建物の強さ</b>：2000年6月の基準の後10点、1981年6月の基準の後6点、それより前2点。傾きや違反があれば下げた。</li><li><b>標高</b>：国土地理院の標高データ。</li></ul>
<h2>この資料の限界</h2><ul><li>SUUMOの地図の印は、町の中心に置かれていることが多い。「推定」と書いた標高は、実際の敷地と数mちがうことがある。</li>
<li>国の浸水図は30万分の1と粗く、重ねたときのずれは70m前後ある。最大の高さになるケースの一部は浸水図が公表されておらず、図では市町によって最大1mほど低い津波で見ている。</li>
<li>点の付け方はこちらで決めた目安で、公式の評価ではない。1〜2点の差に意味はない。</li><li>海底の地すべりや火山の噴火による津波は、国と県の想定に見当たらず、この判定に入っていない。</li><li>家が無事でも、海沿いの道が浸水して孤立することがある。逃げる道は、現地で歩いて確かめてほしい。</li><li>買う前に、正確な住所で市役所の津波ハザードマップを確かめてほしい。この資料は、問い合わせる順番を決めるためのもの。</li></ul>
<h2>出典</h2><ul><li>物件の情報：SUUMO（2026年12月23日に確認）</li><li><a href="https://www.bousai.go.jp/jishin/nankai/kento_wg/index.html">内閣府「南海トラフ巨大地震モデル・被害想定手法検討会」</a>（<a href="https://www.bousai.go.jp/jishin/nankai/kento_wg/pdf/ichiran.pdf">市町村別一覧表</a>、<a href="https://www.bousai.go.jp/jishin/nankai/kento_wg/pdf/shinsui_01.pdf">浸水図</a>）</li><li><a href="https://www.pref.chiba.lg.jp/kendosei/documents/tunami-kaisetusho.pdf">千葉県「津波浸水想定」解説</a>（2018年11月）、千葉県の津波浸水予測図（2012年。<a href="https://www.pref.chiba.lg.jp/bousai/jishin/tsunami/documents/gaiyo1-4.pdf">元禄地震</a>、<a href="https://www.pref.chiba.lg.jp/bousai/jishin/tsunami/documents/gaiyo1-5.pdf">大津波警報10m</a>）</li><li>富津市（<a href="https://www.city.futtsu.lg.jp/cmsfiles/contents/0000007/7069/P45-46.pdf">津波ハザードマップ・天羽地区</a>、<a href="https://www.city.futtsu.lg.jp/0000000554.html">指定緊急避難場所</a>、<a href="https://www.city.futtsu.lg.jp/cmsfiles/contents/0000008/8406/soan.pdf">国土強靱化地域計画の素案</a>）、<a href="https://www.city.kamogawa.lg.jp/site/bousai/262.html">鴨川市防災マップ</a>、<a href="https://www.ktr.mlit.go.jp/chiba/chiba00693.html">国道127号の通行止め解除（千葉国道事務所）</a></li><li><a href="https://disaportal.gsi.go.jp/">重ねるハザードマップ</a>・<a href="https://maps.gsi.go.jp/">地理院地図</a>（国土地理院）</li><li><a href="https://www.j-shis.bosai.go.jp/">J-SHIS 地震ハザードステーション</a>（防災科学技術研究所）、<a href="https://www.pref.chiba.lg.jp/bousai/bousai/documents/2026092806.pdf">千葉県災害対策本部会議の資料</a>（2026年9月28日）</li><li><a href="https://nlftp.mlit.go.jp/ksj/">国土数値情報</a>（地価公示・都道府県地価調査、2026年）</li></ul>
<p class="note">{"手元用のページです。写真はSUUMOの広告のものなので、公開しないでください。" if PH else "広告の写真は他の会社の著作物なので転載せず、SUUMOへのリンクにしています。"}</p></main></body></html>"""
dst = sys.argv[3] if PH else os.path.join(PUB, "umi", "index.html")
os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True); open(dst, "w", encoding="utf-8").write(out); print(dst)
