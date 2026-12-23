"""「Claude Codeがリサーチした家」の2ページを shisan.json から作る。
  a = shisan/index.html（4,000万円以下。総合点の順）　b = shisan/4000.html（4,000万〜5,000万円。コスパの順）
  python3 tools/shisan/mk_shisan.py                             → 公開用の2ページ（写真なし。SUUMOへのボタン）
  python3 tools/shisan/mk_shisan.py --photos DIR OUT.html [a|b] → 手元用（DIR の写真を埋め込む。公開しない）
"""
import base64, html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.dirname(os.path.dirname(HERE))
PH = sys.argv[2] if len(sys.argv) > 3 and sys.argv[1] == "--photos" else None
G = os.environ.get("SHISAN_G") or (sys.argv[4] if len(sys.argv) > 4 else "a")
if not PH and "SHISAN_G" not in os.environ:   # 公開用は2ページとも作る
    import subprocess
    for g in "ab": subprocess.run([sys.executable, os.path.abspath(__file__)], env={**os.environ, "SHISAN_G": g}, check=True)
    sys.exit()
D = json.load(open(os.path.join(HERE, "shisan.json"), encoding="utf-8"))["groups"][G]; e = html.escape; I = D["items"]; A = G == "a"
T = 3.305785; r10 = lambda v: f"{round(v / 10) * 10:,}"; pc = lambda v: f"{v * 100:.0f}%"
ul = lambda a: "<ul>" + "".join(f"<li>{e(s)}</li>" for s in a) + "</ul>"
top = I[0]

def pic(x):
    if PH:
        out = ""
        for n in x["photo"]:
            b = base64.b64encode(open(os.path.join(PH, f'{x["nc"]}_{n}.jpg'), "rb").read()).decode()
            out += f'<img alt="{e(x["name"])}の写真" src="data:image/jpeg;base64,{b}">'
        return out
    return f'<a class="photo" href="{x["url"]}" target="_blank" rel="noopener"><b>{"間取り図" if x["nc"] == "22391126" else "写真"}を見る</b><span>SUUMOの広告が開きます</span></a>'

# 2軸の図（横＝コスパ、縦＝資産価値）
def chart():
    X = lambda v: 56 + (v - 30) / 70 * 560; Y = lambda v: 24 + (100 - v) / 80 * 350; s = ""
    for v in range(40, 101, 20): s += f'<line x1="{X(v):.0f}" x2="{X(v):.0f}" y1="24" y2="374" class="g"/><text x="{X(v):.0f}" y="392" text-anchor="middle">{v}</text>'
    for v in range(20, 101, 20): s += f'<line x1="56" x2="616" y1="{Y(v):.0f}" y2="{Y(v):.0f}" class="g"/><text x="48" y="{Y(v)+4:.0f}" text-anchor="end">{v}</text>'
    for o in D["others"]:
        if o["cp"] >= 30 and o["av"] >= 20: s += f'<circle cx="{X(o["cp"]):.1f}" cy="{Y(o["av"]):.1f}" r="5" class="o"><title>{e(o["name"])}（選外）コスパ{o["cp"]}・資産価値{o["av"]}</title></circle>'
    for i, x in reversed(list(enumerate(I, 1))):
        s += f'<a href="#n{x["nc"]}"><circle cx="{X(x["cp"]):.1f}" cy="{Y(x["av"]):.1f}" r="11" class="p"/><text x="{X(x["cp"]):.1f}" y="{Y(x["av"])+4:.1f}" text-anchor="middle" class="pn">{i}</text><title>{i}位 {e(x["name"])} コスパ{x["cp"]}・資産価値{x["av"]}</title></a>'
    return f'<svg viewBox="0 0 640 424" role="img" aria-label="コスパと資産価値の点数の図。数字は下の表と同じ">{s}<text x="336" y="414" text-anchor="middle">コスパの点（右ほど、相場より安い）</text><text x="56" y="14">資産価値の点（上ほど、値段が残りやすい）</text></svg>'

rows = "".join(f'<tr><td class="c">{i}</td><th><a href="#n{x["nc"]}">{e(x["name"])}</a><br><span class="note">{e(x["station"])}</span></th><td class="n">{e(x["price_text"]).replace("〜", "〜<br>")}</td><td class="n">{x["cp"] if A else f"<b>{x['cp']}</b>"}</td><td class="n">{x["av"]}</td><td class="n">{f"<b>{x['tot']}</b>" if A else x["tot"]}</td><td class="n"><b>−{pc(x["disc"])}</b></td><td class="n">{r10(x["land_val"])}万円</td><td class="n">{pc(x["lo"]/x["price"])}〜{pc(x["hi"]/x["price"])}</td><td>{"新築" if x["new"] else "築" + str(2026 - int(x["built"][:4])) + "年"}</td></tr>' for i, x in enumerate(I, 1))
cards = ""
for i, x in enumerate(I, 1):
    kv = [("価格", x["price_text"]), ("最寄り駅", x["station"]), ("土地・建物", f'{x["land"]}㎡（{x["land"]/T:.1f}坪）・{x["bldg"]}㎡（{x["bldg"]/T:.1f}坪）・{x["layout"]}'), ("完成", x["built"]), ("私道の負担・道路", x["road"].replace("m 2 ", "㎡").replace("m2", "㎡").replace("~", "〜")), ("用途地域・建ぺい/容積", x["zone"]),
          ("災害の想定区域", x["hazard"]), ("近くの地価の5年の伸び", f'{x["growth5"]*100:+.0f}%'), ("市の人口（2050年）", f'2020年の{x["pop"]}%'), ("状態", f'{x["status"]}（{x["last_seen"]}に確認）・SUUMOの物件番号 {x["nc"]}')]
    cards += (f'<section class="card" id="n{x["nc"]}"><h3><span class="rk">{i}位</span>{e(x["name"])}　{e(x["price_text"])}</h3><div class="two"><div class="pic">{pic(x)}</div><div><h4>外観の特徴</h4>{ul(x["look"])}</div></div>'
      f'<div class="split"><div><span>相場との差</span><b>−{pc(x["disc"])}（割安）</b><small>同じ条件の相場 約{r10(x["fair"])}万円{"（いちばん安い区画で比較）" if "〜" in x["price_text"] else ""}</small></div><div><span>土地の値段</span><b>約{r10(x["land_val"])}万円</b><small>坪 約{x["unit"]:.0f}万円で計算</small></div><div><span>10年後の見立て</span><b>{r10(x["lo"])}〜{r10(x["hi"])}万円</b><small>今の価格の{pc(x["lo"]/x["price"])}〜{pc(x["hi"]/x["price"])}</small></div></div>'
      f'<div class="two"><div><h4>良い点</h4>{ul(x["good"])}</div><div><h4>気になる点</h4>{ul(x["bad"])}</div></div><h4>買う前に聞くこと</h4>{ul(x["ask"])}<table class="kv">{"".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in kv)}</table></section>')
tbl = lambda h, rs: '<div class="scroll"><table class="cmp"><tr>' + "".join(f"<th>{e(c)}</th>" for c in h) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rs) + "</table></div>"
CSS = """:root{--ink:#1d1d1f;--sub:#6e6e73;--line:#e5e5ea;--pt:#1f5fbf}*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:var(--ink);background:#fafaf8;line-height:1.7}
header,main{max-width:1100px;margin:auto;padding:0 20px}header{padding-top:40px}main{padding-bottom:64px}h1{font-size:27px;line-height:1.4;margin:8px 0}h2{font-size:20px;margin:44px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}h3{font-size:18px;margin:0 0 12px}h4{font-size:14px;margin:12px 0 4px}
.note,small{color:var(--sub);font-size:12px}.ans,.card,.fig{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}.ans p{margin:6px 0}.card{margin:18px 0;scroll-margin-top:12px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#fff;font-size:14px;border:1px solid var(--line)}th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}tr:first-child>th,.kv th{background:#f4f4f2}.main{min-width:960px}.cmp{min-width:680px}.n{text-align:right;white-space:nowrap}.main tr:first-child th{white-space:nowrap}.c{text-align:center}.kv th{width:28%}.kv{margin-top:14px}.kv tr:first-child>td{background:#fff}
.fig svg{width:100%;max-width:760px;display:block;margin:auto}.fig text{font-size:12px;fill:var(--sub)}.fig .g{stroke:#ececef;stroke-width:1}.fig .o{fill:#b9b9bf;stroke:#fff;stroke-width:1.5}.fig .p{fill:var(--pt);stroke:#fff;stroke-width:2}.fig .pn{fill:#fff;font-weight:700}.fig a:hover .p{fill:#123f86}
.tabs{display:flex;gap:8px;margin:14px 0 22px}.tabs a{flex:1;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;line-height:1.5}.tabs a span{display:block;font-weight:400;font-size:12px;color:var(--sub)}.tabs a.on{background:#1d1d1f;color:#fff;border-color:#1d1d1f}.tabs a.on span{color:#d2d2d7}.band{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 8px}.band a{padding:7px 16px;border:1px solid var(--line);border-radius:20px;background:#fff;color:var(--ink);text-decoration:none;font-size:14px}.band a.on{background:var(--pt);border-color:var(--pt);color:#fff;font-weight:600}.two{display:grid;grid-template-columns:1fr 1fr;gap:20px}.pic img{width:100%;border-radius:8px;display:block;margin-bottom:6px}.photo{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:120px;height:100%;border-radius:8px;background:#1d1d1f;color:#fff;text-decoration:none}.photo b{font-size:17px}.photo span{font-size:12px;opacity:.8}
ul{margin:4px 0;padding-left:1.3em}.rk{background:#1d1d1f;color:#fff;border-radius:12px;padding:3px 10px;font-size:13px;margin-right:10px}.split{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:16px}.split div{background:#f4f4f2;border-radius:8px;padding:10px 12px}.split span,.split b,.split small{display:block}.split span{font-size:13px}.split b{font-size:19px}
@media(max-width:640px){.tabs{flex-direction:column}.two,.split{grid-template-columns:1fr}.card{padding:16px 14px}.fig{padding:12px 6px}.fig text{font-size:15px}.fig text.pn{font-size:13px}.kv td{overflow-wrap:anywhere}}"""
# ここから下は価格帯ごとの文章
if A:
    TITLE = "資産価値高めの千葉県の家"; BAND = "4,000万円以下"; NDET = 150
    LEAD = "SUUMOに2026年12月22日時点で載っている千葉県の一戸建て（4,000万円以下）を集め、「コスパ」と「資産価値」の2つの軸で10件に絞りました。金額の見立ては、広告の価格と地価から計算した仮説です。"
    ANS = f"""<p><b>いちばんのおすすめは、{e(top["name"])}（{top["price_text"]}）です。</b>資産価値の点が10件でいちばん高く、相場より約{pc(top["disc"])}安く出ています。築7年・駅から徒歩7分で、土地だけで価格の約{pc(top["land_val"]/top["price"])}にあたります。</p>
<p>ただし、広告に外観の写真も道路の情報もありません。<b>安い理由が分かるまでは仮の1位</b>と考え、まず問い合わせて確かめてください。</p>
<p>安さと土地の強さで選ぶなら2位の柏市日立台2丁目（2,280万円・築22年）、新築で選ぶなら3位の船橋市滝台1丁目（3,580万円）、新築で安いのは6位の柏市花野井（2,598万円）です。</p>
<p>10件のうち8件が松戸市・柏市・船橋市です。都心に近くて地価が上がっており、人口もあまり減らない見通しだからです。</p>
<p class="note">相場の計算は、2026年12月22日にやり直しました。はじめは4,000万円以下の家だけで計算していて、相場が低めに出ていました。9,000万円までの家を加えた結果、10件の顔ぶれと1・2位は同じで、割安の幅が大きくなり、3位から下の順番が変わっています。</p>"""
    EXCL = [
 ["市原市ちはら台南6丁目", "2,280万円", "広告には2019年築とあるが、面積が同じ別の広告4件では1989年築だった。誤記とみられ、築37年なら割安ではない（2,240万円の広告もある）"],
 ["松戸市下矢切", "3,500万円", "矢切駅から徒歩3分で土地311㎡と好条件だが、写真では敷地まで細い通路しかなく、車が入れそうにない。北側の道は建て替えに許可が関わる扱い"],
 ["袖ケ浦市奈良輪（新築の分譲）", "2,890万円〜", "駅に近く点数は上位。ただし、洪水・高潮・津波の浸水想定に入る区画や、市街化調整区域（建て替えや売却に制限がかかりやすい）の区画だった"],
 ["松戸市松戸新田", "2,180万円", "大手の住宅会社が2013年に建てた家だが、奥まった旗竿形の土地で外観の写真もない。土地を割り引くと、資産価値の点が低くなった"],
 ["柏市塚崎", "2,490万円", "2019年築・土地200㎡で状態も良いが、逆井駅まで徒歩24分。近くの地価が坪約21万円と低い"],
 ["八千代市大学町5丁目", "1,780万円", "相場より4割以上安いが、駅から遠く、近くに比べられる物件が少ない"],
 ["船橋市金杉5丁目", "1,650万円", "別に1,200万円の全面改修をする前提の価格"]]
    FLOW = [
 ["SUUMOの千葉県の中古・新築一戸建て（4,000万円以下）をすべて集めた", "9,284件"], ["同じ家の重複した広告を1つにまとめた", "4,914件"],
 ["築25年以内・建物75㎡以上・土地90㎡以上・近くに地価の調査地点がある", "2,807件"], ["点数の上位300件の物件概要を読み、借地・市街化調整区域・再建築不可・事故などを外した", "252件"],
 ["さらに上位150件の地図の位置を調べ、近くの地価で採点し直した", "150件"], ["上位70件を災害の地図で調べ、浸水0.5m以上・土砂災害・家屋倒壊の区域などを外した", "40件"],
 ["広告の本文を読み、道が狭い・危険な区域のすぐ近くなどを外した", "29件"], ["写真と区画図を見て、築年の誤記・車の入れない敷地・奥まった土地・駅から45分を超える家と、点数の低い家を外した（同じ分譲地は1件だけ選んだ）", "10件"]]
else:
    TITLE = "コスパの高い千葉県の家<br>（4,000万〜5,000万円）"; BAND = "4,000万円を超えて5,000万円まで"; NDET = 180
    LEAD = "SUUMOに2026年12月22日時点で載っている千葉県の一戸建てのうち、4,000万円を超えて5,000万円までの家から、コスパの高い順に10件を選びました。金額の見立ては、広告の価格と地価から計算した仮説です。"
    N = {x["nc"]: x for x in I}; el = lambda n: f'<a href="#n{n}">{e(N[n]["name"])}</a>'
    ANS = f"""<p><b>いちばんのおすすめは、{e(top["name"])}（{top["price_text"]}）です。</b>相場より約{pc(top["disc"])}安く、コスパの点が10件でいちばん高い家です。資産価値の点も2番目に高く、土地の形・道路・駐車場に目立った弱点が見当たりません。</p>
<p>ただし、完成から半年売れ残っています。その理由と値引きの余地を、まず聞いてください。</p>
<p>土地の強さで選ぶなら6位の{el("21927388")}（総武線の駅まで徒歩12分）です。旗竿形の土地と築16年が弱点です。価格を抑えるなら4位の{el("22249065")}（4,080万円・築6年）が候補です。</p>
<p>4,000万円以下の10件と比べると、割安の幅は小さめです（4,000万円以下は26〜34%、こちらは11〜22%）。下の順位ほど、相場との差が誤差の範囲（12%ほど）に近づきます。</p>"""
    EXCL = [
 ["市川市若宮2丁目（新築）", "4,498万円", "点数は1位だったが、前の道の幅が2.4mしかない。車の出入りと、建て替えのときに不利"],
 ["千葉市稲毛区小仲台9丁目（新築）", "4,180万円", "点数は2位だったが、写真では家の真横が高い斜面の壁になっている。安い理由とみられる"],
 ["鎌ケ谷市道野辺本町1丁目", "4,780万円", "駅から徒歩5分で2018年築だが、接する道が2本とも幅3.3〜3.4m"],
 ["松戸市新松戸6丁目ほか（新築が多数）", "4,190万円〜", "割安に見えるが、川があふれたときの想定の深さが5〜10m"],
 ["市川市国府台1丁目・3丁目の新築分譲", "4,230万円〜", "急な斜面の警戒区域まで50m以内"],
 ["柏市花野井（2023年築）", "4,180万円", "駅からバスで、道路に接する幅が2.2mの旗竿形の土地"],
 ["松戸市上本郷（2件）", "4,080万・4,290万円", "どの地点の地価を使うかで、相場との差が2〜7%から16〜21%まで変わる。安いと言い切れない"],
 ["船橋市高根台3丁目（新築）", "4,090万円", "広告の建物面積は110㎡だが、間取り図では91㎡。土地の面積を書き間違えたとみられ、直すと割安ではない"],
 ["千葉市中央区仁戸名町（新築）", "4,380万円", "建物の面積にガレージが入っている。分けて計算すると、ほぼ相場どおり"],
 ["船橋市西習志野1丁目（新築）", "4,780万円", "大雨で水があふれる想定（0.5m未満）まで約15m。完成時期の表記（2027年12月）も、完成した写真と合わない"],
 ["船橋市前原西7丁目（次点）", "4,280万円", "2022年築・駅から徒歩8分で、資産価値の点は80と高い。コスパの点が68で、10件にわずかに届かなかった"]]
    FLOW = [
 ["SUUMOの千葉県の中古・新築一戸建て（4,000万円を超えて5,000万円まで）を集めた", "2,710件"], ["同じ家の重複した広告を1つにまとめ、相場の計算に使えるものを残した", "1,248件"],
 ["築25年以内・建物75㎡以上・土地90㎡以上・近くに地価の調査地点がある", "1,016件"], ["コスパの上位300件の物件概要を読み、借地・市街化調整区域・再建築不可・事故などを外した", "267件"],
 ["さらに上位180件の地図の位置を調べ、近くの地価で採点し直した", "180件"], ["上位114件を災害の地図で調べ、浸水0.5m以上・土砂災害・家屋倒壊の区域などを外した", "65件"],
 ["道が4m未満・斜面の警戒区域まで50m以内の家と、点数の低い家を外した", "30件"], ["広告の本文・写真・区画図を見て、面積の誤記・斜面・狭い旗竿形などを外し、コスパの順に選んだ", "10件"]]
CUR = 'class="on" aria-current="page"'
out = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Claude Codeがピックアップした {TITLE.replace("<br>", "")}</title><style>{CSS}</style></head><body>
<header><p class="note"><a href="../index.html">← トップに戻る</a></p><nav class="tabs"><a href="../hikaku.html">吉永が見た目でピックアップした家<span>木更津・袖ケ浦・富津の中古7件</span></a><a class="on" aria-current="page" href="./">Claude Codeがリサーチした家<span>千葉県全体から選んだ20件（価格帯ごとに10件）</span></a><a href="../umi/">海が見える家と津波<span>4,000万円以下の千葉25軒・神奈川43軒</span></a></nav><nav class="band" aria-label="価格帯"><a {CUR if A else ""} href="./">4,000万円以下（10件）</a><a {"" if A else CUR} href="4000.html">4,000万〜5,000万円（10件）</a></nav><h1>Claude Codeがピックアップした<br>{TITLE}</h1><p>{LEAD}</p></header><main>
<div class="ans">{ANS}</div>
<h2>10件の位置づけ</h2><div class="fig">{chart()}<p class="note" style="text-align:center">青い番号が選んだ10件、灰色は最終選考で外した物件。番号を押すと内容に飛びます。</p></div>
<h2>10件の比較</h2><div class="scroll"><table class="main"><tr><th>順位</th><th>物件</th><th>価格</th><th>コスパ</th><th>資産価値</th><th>総合</th><th>相場との差</th><th>土地の値段</th><th>10年後に残る割合</th><th>築年</th></tr>{rows}</table></div>
<p class="note">点数は、この価格帯で詳しく調べた{NDET}件の中での位置です（100に近いほど上位）。もう一方の価格帯の点数とは比べられません。{"" if A else "順位はコスパの点で決めました。"}3〜4点の差は誤差の範囲です。「10年後に残る割合」は、低めと高めの見立てです。</p>
<h2>物件ごとの内容</h2>{cards}
<h2>点数が高かったのに外した物件</h2>{tbl(["物件", "価格", "外した理由"], EXCL)}
<h2>絞り込みの流れ</h2>{tbl(["段階", "残った数"], FLOW)}
<p class="note">一覧はすべて集めましたが、広告の中身まで読んだのは上位300件です。下位に埋もれた良い物件を見落としている可能性はあります。</p>
<h2>点数の付け方</h2><ul><li><b>コスパ</b>：場所・広さ・築年・駅からの時間が同じ家の売出価格（9,000万円までの約6,900件から計算）と比べて、どれだけ安いか。土地と建物の理論上の値段が、価格の何倍あるかも加えた。</li>
<li><b>資産価値</b>：10年後に残る値段の割合、地価の伸び、市の人口の見通し、駅からの時間。</li><li><b>総合</b>：2つの点のバランス（片方だけ高くても上がらない）。</li>
<li><b>土地の値段</b>：国の地価公示と県の基準地価のうち、近い地点の価格×面積。同じ町に地点があればその価格を使い、旗竿形など奥まった土地は2割引きにした。{"" if A else "使えない斜面とみられる部分は除き、ガレージの床面積は半分だけ数えた。"}</li>
<li><b>10年後の見立て</b>：今の売出価格が築年でどう下がるかを当てはめ、地価の伸び（過去5年の勢いを弱めたもの）を足した。高めの見立ては、相場より安い分が一部戻ると考えたもの。</li></ul>
<h2>この資料の限界</h2><ul><li>相場は成約価格ではなく売出価格から計算した。計算した相場と実際の価格には、ふつう12%ほどのずれがある。</li><li>安く出ている家には、広告に書かれていない理由があることが多い。点数は「問い合わせる順番」として使ってほしい。</li>
<li>災害の区域はSUUMOの地図の位置で調べた。実際の敷地とは数百mずれることがあるので、正確な住所で確かめてほしい。</li><li>仲介手数料・税金・修理費は入れていない。不動産会社の査定や鑑定ではない。</li></ul>
<h2>出典</h2><ul><li>物件の情報：SUUMO（2026年12月22日に確認）</li><li><a href="https://nlftp.mlit.go.jp/ksj/">国土数値情報</a>（地価公示・都道府県地価調査、2026年）</li><li><a href="https://www.ipss.go.jp/">国立社会保障・人口問題研究所</a>「日本の地域別将来推計人口（令和5年推計）」</li><li><a href="https://disaportal.gsi.go.jp/">重ねるハザードマップ</a>（国土地理院）</li></ul>
<p class="note">{"手元用のページです。写真はSUUMOの広告のものなので、公開しないでください。" if PH else "広告の写真は他の会社の著作物なので転載せず、SUUMOへのリンクにしています。"}</p></main></body></html>"""
dst = sys.argv[3] if PH else os.path.join(PUB, "shisan", "index.html" if A else "4000.html")
os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True); open(dst, "w", encoding="utf-8").write(out); print(dst)
