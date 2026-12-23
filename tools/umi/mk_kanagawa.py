"""「海が見える神奈川県の家」（umi/kanagawa.html）を kanagawa.json から作る。見た目と表の部品は mk_umi.py（千葉）の前半をそのまま使う。
  python3 tools/umi/mk_kanagawa.py                        → 公開用（写真なし。SUUMOへのボタン）
  python3 tools/umi/mk_kanagawa.py --photos DIR OUT.html  → 手元用（公開しない）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "mk_umi.py"), encoding="utf-8").read().split("\nCITY = [")[0]
def sw(a, b):
    global src
    assert a in src, a
    src = src.replace(a, b)
sw('"umi.json"), encoding="utf-8"))["items"]', '"kanagawa.json"), encoding="utf-8"))["items"]\nfor _x in I: _x.setdefault("ken10", ""); _x.setdefault("near", None); _x.setdefault("hazard", "・".join((_x["dis"]["dosha"][1], _x["dis"]["mizu"][1])) + "。30年以内に震度6弱以上の揺れにあう確率は" + _x["dis"]["yure"][1])')
sw('x["built"][:7] in ("2026-08", "2026-09")', 'x["new"]')
sw('f"完成"' if 'f"完成"' in src else '("完成", ', '("海までの距離", f\'直線で約{round(x["sea"], -1):,}m（地図の印から）\'), ("完成", ')
sw('f\'。近くの地震（元禄地震と同じ型）では、近くの海岸「{x["near"][0]}」に第一波が約{x["near"][1]:.0f}分で来る計算\' if x["near"] and (x["elev"] or 0) < 50 else ""', 'f\'。近くの相模トラフの地震では、いちばん高い波が約{x["kt"]}分で来る計算\'')
sw('（場所が不明の家も含む）', '')
sw('<td>{e(x["view"])}</td><td class="n">{diff(x)}</td>', '<td>{e(x["view"])}</td><td class="n">約{round(x["sea"], -1):,}m</td><td class="n">{diff(x)}</td>')
exec(src)
CITY = []
for x in I:
    if x["city"] not in [c[0] for c in CITY]: CITY.append([x["city"], f'{x["nankai_max"]}m', f'約{x["nankai_1m"]}分', f'{x["kmax"]:g}m', f'約{x["kt"]}分'])
CITY.sort(key=lambda c: -float(c[3][:-1]))
EXCL = [["横浜市磯子区中原4", "2,880万円・3,480万円", "見えるのは工場地帯の向こう。3,480万円の家は、海の写真をAIで加工したと書いている"],
 ["横浜市金沢区六浦東3・長浜1", "2,740万円・3,480万円", "広告には東京湾が見えるとあるが、写真に海がはっきり写っていない。長浜は海まで約1.8km"],
 ["鎌倉市腰越5", "3,580万円", "借地で、残りは8年5か月（別の会社の広告では11年）。海は「天気が良い日は少し見える」程度"],
 ["鎌倉市笛田6", "3,999万円", "海が見えるとは書かれておらず、写真の眺めも山と街だけ"],
 ["茅ヶ崎市中海岸3", "3,980万円", "「海が見えるルーフバルコニー」とあるが、写真に海が写っていない。津波で5〜10m浸水する区域のすぐそば"],
 ["三浦市天神町", "1,880万円", "「オーシャンビュー」の印はあるが、写真の眺めは富士山で、海が写っていない"],
 ["横須賀市湘南鷹取6", "3,580万円", "「海を望む」とあるが、写真に海が写っていない"],
 ["横須賀市富士見町2・二葉1", "1,950万円・780万円", "広告に海の眺めの言葉や印はあるが、写真で海が確かめられない"],
 ["横須賀市久里浜8（新築）", "3,380万円から", "海まで徒歩1〜2分だが、完成前で眺めの写真がない。標高約4mで、津波で3〜5m浸水する区域の中"],
 ["横須賀市西浦賀2（新築）", "2,990万円", "海は「少し」とあるだけ。急な斜面の特別警戒区域にかかる"],
 ["横須賀市武3・望洋台", "980万円・3,290万円", "海は見えるとあるが、海まで約1.9kmと約2.3km"],
 ["湯河原町宮下", "1,800万円", "海は見えるとあるが、海まで約2km。ほかに分担金などが最大380万円かかる"],
 ["小田原市城山2", "1,980万円", "「海と山を望む」とあるが、海まで約1.7km。写真にも海が写っていない"],
 ["小田原市城山4・平塚市日向岡1", "3,880万円・2,699万円", "「オーシャンビュー」の印だけで、海の写真も説明もない"],
 ["真鶴町真鶴", "3,380万円", "海が見えるのは駅からの道で、家からの写真に海はない"]]
# 外した家の広告：（表示名。1軒だけなら空）, SUUMOの種類, 地区, 物件番号
XURL = {'横浜市磯子区中原4': [('2,880万円', 'chukoikkodate', 'yokohamashiisogo', '22173193'), ('3,480万円', 'chukoikkodate', 'yokohamashiisogo', '22027342')],
 '横浜市金沢区六浦東3・長浜1': [('六浦東3', 'chukoikkodate', 'yokohamashikanazawa', '20018169'), ('長浜1', 'chukoikkodate', 'yokohamashikanazawa', '22416970')],
 '鎌倉市腰越5': [('残り8年5か月の広告', 'chukoikkodate', 'kamakura', '21944294'), ('残り11年の広告', 'chukoikkodate', 'kamakura', '21996715')],
 '鎌倉市笛田6': [('', 'chukoikkodate', 'kamakura', '76761542')],
 '茅ヶ崎市中海岸3': [('', 'chukoikkodate', 'chigasaki', '20683879')],
 '三浦市天神町': [('', 'chukoikkodate', 'miura', '20189980')],
 '横須賀市湘南鷹取6': [('', 'chukoikkodate', 'yokosuka', '21928081')],
 '横須賀市富士見町2・二葉1': [('富士見町2', 'chukoikkodate', 'yokosuka', '21872268'), ('二葉1', 'chukoikkodate', 'yokosuka', '21284126')],
 '横須賀市久里浜8（新築）': [('', 'ikkodate', 'yokosuka', '21708924')],
 '横須賀市西浦賀2（新築）': [('', 'ikkodate', 'yokosuka', '20156211')],
 '横須賀市武3・望洋台': [('武3', 'chukoikkodate', 'yokosuka', '21232760'), ('望洋台', 'chukoikkodate', 'yokosuka', '22145741')],
 '湯河原町宮下': [('', 'chukoikkodate', 'ashigarashimogun', '21030895')],
 '小田原市城山2': [('', 'chukoikkodate', 'odawara', '21408538')],
 '小田原市城山4・平塚市日向岡1': [('城山4', 'chukoikkodate', 'odawara', '22432536'), ('日向岡1', 'chukoikkodate', 'hiratsuka', '22416466')],
 '真鶴町真鶴': [('', 'chukoikkodate', 'ashigarashimogun', '21063632')]}
def excl():
    a = lambda t, kind, sc, nc: f'<a href="https://suumo.jp/{kind}/kanagawa/sc_{sc}/nc_{nc}/" target="_blank" rel="noopener">{e(t) or "SUUMOで見る"}</a>'
    row = lambda r: f'<tr><td>{e(r[0])}</td><td>{"<br>".join(e(p) for p in r[1].split("・"))}</td><td style="white-space:nowrap">{"<br>".join(a(*u) for u in XURL[r[0]])}</td><td>{e(r[2])}</td></tr>'
    return '<div class="scroll"><table class="cmp"><tr><th>物件</th><th style="min-width:116px">価格</th><th>SUUMOの広告</th><th>外した理由</th></tr>' + "".join(map(row, EXCL)) + "</table></div>"
al = lambda k, t="": f'<a href="#n{k}">{e(t or re.sub(r"（[^）]*円）", "", by[k]["name"]))}</a>'
g = [sum(x["grp"] == k for x in I) for k in range(5)]; photo_n = sum(x["view_photo"] for x in I); N = len(I)
sh = [x for x in I if x["dis"]["dosha"][0] <= 3]; hayama, koajiro, top = by["21870372"], by["22104208"], I[0]
near = [x for x in I if x["sea"] <= 130]; inn = [x for x in near if x["other_v"] == 3]; assert len(near) - len(inn) == 1 and all(x["other_v"] >= 2 for x in near)
assert all(x["card"] for x in (hayama, koajiro, top))
li = lambda a: "・".join(lk(x) for x in a)
out = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>海が見える神奈川県の家（4,000万円以下）と津波</title><style>{CSS}</style></head><body>
<header><p class="note"><a href="../index.html">← トップに戻る</a></p><nav class="tabs"><a href="../hikaku.html">吉永が見た目でピックアップした家<span>木更津・袖ケ浦・富津の中古7件</span></a><a href="../shisan/">Claude Codeがリサーチした家<span>千葉県全体から選んだ20件（価格帯ごとに10件）</span></a><a class="on" aria-current="page" href="./">海が見える家と津波<span>4,000万円以下の千葉25軒・神奈川43軒</span></a></nav><nav class="band" aria-label="県"><a href="./">千葉県（25軒）</a><a class="on" aria-current="page" href="kanagawa.html">神奈川県（43軒）</a></nav>
<h1>海が見える神奈川県の家（4,000万円以下）<br>津波と災害の安全順</h1><p>SUUMOに2026年12月23日時点で載っている4,000万円以下の一戸建てから、海が見えて、海まで1.5km以内の{N}軒を選びました。津波や土砂災害の危険を1軒ずつ調べて、安全な順に並べています。判定は、国と県の公表資料からの見立て（仮説）です。</p></header><main>
<div class="ans"><p><b>{N}軒のうち{g[1]}軒は、神奈川県の最大の想定でも津波の区域の外です。</b>神奈川の海沿いは海の近くまで高台が迫っているので、高台から海を見下ろす家が多くあります。</p>
<p>そのかわり、<b>気をつけるのは土砂災害です</b>。{len(sh)}軒は、がけ崩れなどの区域の中にあります。</p>
<p>災害の安全の1位は{lk(top)}（{man(top["price"])}・標高約{top["elev"]}m）です。広さと値段も合わせて見ると、先に問い合わせたいのは次の2軒です。</p>
<ul><li>{lk(hayama)}（{man(hayama["price"])}）：約62坪の土地に4LDK。2026年9月に水回りと内装を直していて、相場より約4割安い計算。ただし海は遠くにわずかで、安い理由の確認が必要。</li><li>{lk(koajiro)}（{man(koajiro["price"])}）：標高約85mの高台で、2001年築。車を3台止められる。海は遠くに見える。</li></ul>
<p>海まで約130m以内の{len(near)}軒のうち{len(inn)}軒は津波の区域の中で、残りの1軒も区域のすぐ外です。海のすぐ前と津波の安全は、両立しませんでした。</p></div>
<h2 id="rank">災害の安全で並べた{N}軒の順位</h2><p>まず津波で4つの組に分け、同じ組の中を、津波以外の災害と建物の点（50点満点）で並べました。値段・広さ・眺めは順位に入れていません。</p>
<div class="scroll"><table class="main rank"><tr><th>順位</th><th>物件</th><th>価格</th><th>土砂災害<br>（20点）</th><th>高潮・洪水<br>（10点）</th><th>強い揺れ<br>（10点）</th><th>建物の強さ<br>（10点）</th><th>合計</th></tr>{rk}</table></div>
<p class="note">「強い揺れ」の％は、30年以内に震度6弱以上の揺れにあう確率です。距離はどれも地図の印から測ったので、数十mから、町の中心に印がある家では数百mの誤差があります。浸水する想定の家は、津波が深いほど点を引きました（5〜10mで10点、3〜5mで6点、0.5〜3mで3点）。</p>
<h2>南海トラフの津波の集計</h2><div class="tally">
<div><span class="v v0">◎ 届かない</span><b>{n[0]}軒</b><small>県の最大の想定でも、津波の区域から140m以上離れている</small></div><div><span class="v v1">○ 届かない見込み</span><b>{n[1]}軒</b><small>標高が市町の最大の高さより2m以上高い</small></div>
<div><span class="v v2">△ 境目・要確認</span><b>{n[2]}軒</b><small>標高に余裕がない、または正確な場所が分からない</small></div><div><span class="v v3">× 届くおそれ</span><b>{n[3]}軒</b><small>標高が市町の最大の高さより低い、海のすぐそばの土地</small></div></div>
<h2>南海トラフ以外の津波</h2><p><b>神奈川県の海沿いでは、南海トラフより相模トラフの地震のほうがずっと危険です。</b>南海トラフの津波は最大4〜9mで、来るまで30分前後あります。相模トラフの最大の想定では10〜25mになり、早い所では2〜3分でいちばん高い波が来ます。千年に一度か、それより少ない規模の想定です。</p><div class="tally">
<div><span class="v v0">外</span><b>{m[0]}軒</b><small>区域から140m以上離れている</small></div><div><span class="v v2">すぐ外・要確認</span><b>{m[1]}軒</b><small>区域のすぐ近く</small></div><div><span class="v v2">境目</span><b>{m[2]}軒</b><small>地図の印が区域の端にかかるか、30m以内</small></div><div><span class="v v3">区域の中</span><b>{m[3]}軒</b><small>浸水する想定になっている</small></div></div>
<p>区域の中の{m[3]}軒は、{li([x for x in I if x["other_v"] == 3])}です。</p>
<h2>土砂災害の区域の中にある家</h2><p>次の{len(sh)}軒は、土砂災害の警戒区域か、急傾斜地崩壊危険区域の中です。{li(sh)}。</p><p>がけの上でも下でも、大雨や地震で崩れるおそれがあります。特別警戒区域では、建て替えのときに壁を強くするなどの決まりがあり、費用が増えます。</p>
<h2>家の標高と、津波の高さ</h2><div class="fig"><p class="key"><span><i style="background:#cfe0f5;border-radius:3px"></i>市町の海岸での最大の高さ（南海トラフ）</span><span><i style="background:#1f7a4d"></i>届かない・届かない見込み</span><span><i style="background:#c77700"></i>境目・要確認</span><span><i style="background:#c0392b"></i>届くおそれ</span></p>{chart()}<p class="note">丸が家の標高です。丸が水色の棒より右にあるほど余裕があります。津波は陸をかけ上がるので、棒の先より少し高い所まで届くことがあります。</p></div>
<h2>津波の判定のくわしい一覧</h2><div class="scroll"><table class="main"><tr><th>判定</th><th>物件</th><th>価格</th><th>築年</th><th>標高</th><th>市町の<br>最大の高さ</th><th>判定の理由</th><th>南海トラフ以外の<br>津波の区域</th><th>海の見え方</th><th>海まで<br>（直線）</th><th>相場との差</th></tr>{rows}</table></div>
<p class="note">海が写真で確かめられたのは{photo_n}軒で、残りの{N-photo_n}軒は広告の文だけです。「相場との差」は眺めの価値を入れない計算で、誤差が大きく（横須賀・三浦・大磯・小田原で15〜20%、葉山・逗子で20%強）、参考程度の数字です。「—」は、湯河原・真鶴（誤差が約40%）と、条件が特殊で比べられない家です。</p>
<h2>上位10軒のくわしい内容</h2><p>安全の順です。上位でも、そのまま住めるとは限りません。「気になる点」を必ず見てください。</p>{cards}
<h2>市町ごとの津波の想定</h2><style>.ct td:first-child{{white-space:nowrap}}</style><div class="ct">{tbl(["市町", "南海トラフの最大の高さ", "高さ1mの津波が来るまで（南海トラフ）", "県の最大の想定での高さ", "いちばん高い波が来るまで（県の想定）"], CITY)}</div>
<p class="note">高さは海岸での値で、がけの所も含みます。時間は、その市町でいちばん早い所の値です。横須賀市の県の想定は相模湾側の値で、東京湾側は9.2mです。</p>
<h2>候補から外した主な家</h2><p>広告に「海が見える」とあっても、載っている写真で海が確かめられない家などは外しました。気になる家は、窓からの写真を頼むのが早道です。</p>{excl()}
<h2>調べ方</h2><ul><li><b>家の探し方</b>：川崎から湯河原までの海沿いの18市区町で、中古と新築の一覧（約7,400件）から4,000万円以下の2,458件を取り出した。横須賀・三浦・葉山・逗子・鎌倉・大磯・二宮・小田原・真鶴・湯河原と横浜の3区を中心に、約1,240件の広告の本文を読んだ。残りは一覧の宣伝文と、「海が見える」「オーシャンビュー」などの検索で確かめた。同じ家の重複を除き、写真を見て{N}軒にした。</li>
<li><b>南海トラフの判定</b>：国（内閣府）が2025年3月に公表した、全11ケースでの市町の最大の高さと、家の標高を比べた。千葉のページとちがい、国の浸水図との重ね合わせはしていない。</li>
<li><b>県の想定</b>：神奈川県が2015年に公表した津波浸水想定の区域を、重ねるハザードマップで調べた。相模トラフの最大クラス、元禄型、慶長型など5つの地震の、いちばん悪い場合を重ねたもの。</li><li><b>土砂災害</b>：重ねるハザードマップの土石流・急な斜面・地すべりの警戒区域までの距離。100m前後以上20点、30〜100m14点、30m未満8点、区域の中3点、特別警戒区域にかかるか、すぐそば0点。広告に「急傾斜地崩壊危険区域」などとある家は、広告を優先した。</li><li><b>高潮・洪水</b>：想定される最大の浸水区域までの距離。100m前後以上10点、30〜100m7点、30m未満3点、中0点。</li><li><b>強い揺れ</b>：防災科学技術研究所のJ-SHIS（2024年版）。35%未満10点、50%未満7点、70%未満4点、それ以上2点。砂地は液状化を考えて2点引いた。</li><li><b>建物の強さ</b>：2000年6月の基準の後10点、1981年6月の基準の後6点、それより前2点。</li><li><b>相場との差</b>：同じ18市区町の一覧から、広さ・築年・駅までの時間・町で値段を計算する式を作り、海が見える家を除いて当てはめた。</li><li><b>標高</b>：国土地理院の標高データ。</li></ul>
<h2>この資料の限界</h2><ul><li>SUUMOの地図の印は、町の中心に置かれていることが多い。「推定」と書いた標高は、坂の多い町では実際の敷地と10m以上ちがうことがある。番地が分かる家は{sum(x["elev_sure"] for x in I)}軒だけ。</li>
<li>点の付け方はこちらで決めた目安で、公式の評価ではない。1〜2点の差に意味はない。</li><li>各市町のハザードマップに家を1軒ずつ重ねる確認は、まだしていない。</li><li>家が無事でも、海沿いの道が浸水したり、がけ崩れで道がふさがったりして孤立することがある。</li><li>買う前に、正確な住所で市役所・町役場のハザードマップを確かめてほしい。この資料は、問い合わせる順番を決めるためのもの。</li></ul>
<h2>出典</h2><ul><li>物件の情報：SUUMO（2026年12月23日に確認）</li><li><a href="https://www.bousai.go.jp/jishin/nankai/kento_wg/index.html">内閣府「南海トラフ巨大地震モデル・被害想定手法検討会」</a>（<a href="https://www.bousai.go.jp/jishin/nankai/kento_wg/pdf/ichiran.pdf">市町村別一覧表</a>）</li><li><a href="https://www.pref.kanagawa.jp/docs/f4i/cnt/f532320/index.html">神奈川県「津波浸水想定」</a>（<a href="https://www.pref.kanagawa.jp/uploaded/attachment/774580.pdf">解説</a>、2015年）、<a href="https://www.pref.kanagawa.jp/docs/f4i/tsunami/kuiki.html">津波災害警戒区域の指定</a></li><li><a href="https://disaportal.gsi.go.jp/">重ねるハザードマップ</a>・<a href="https://maps.gsi.go.jp/">地理院地図</a>（国土地理院）</li><li><a href="https://www.j-shis.bosai.go.jp/">J-SHIS 地震ハザードステーション</a>（防災科学技術研究所）</li></ul>
<p class="note">{"手元用のページです。写真はSUUMOの広告のものなので、公開しないでください。" if PH else "広告の写真は他の会社の著作物なので転載せず、SUUMOへのリンクにしています。"}</p></main></body></html>"""
dst = sys.argv[3] if PH else os.path.join(PUB, "umi", "kanagawa.html")
os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True); open(dst, "w", encoding="utf-8").write(out); print(dst)
