"""中古物件の「土地と建物の内訳・値下がり」比較ページを hikaku.json から作る。
  python3 tools/hikaku/mk_hikaku.py                       → 公開用 hikaku.html（外観は自作の略図）
  python3 tools/hikaku/mk_hikaku.py --photos DIR OUT.html → 手元用（DIR の写真を埋め込む。公開しない）
"""
import base64, html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.dirname(os.path.dirname(HERE))
D = json.load(open(os.path.join(HERE, "hikaku.json"), encoding="utf-8")); e = html.escape
M = D["model"]; Y, MO, _ = map(int, D["date"].split("-"))
PH = sys.argv[2] if len(sys.argv) > 3 and sys.argv[1] == "--photos" else None
SHOW = {"22016602": ["0002", "0019"], "22071849": ["0003", "0001"], "20744457": ["0001", "0020"],
        "22065355": ["0001"], "21822478": ["0001", "0003"], "21331117": ["0001"]}
T = 3.305785

def bval(x, add, cost):
    y, m = map(int, x["built"].split("-")); age = Y - y + (MO - m) / 12 + add
    k = max(M["residual"], 1 - (1 - M["residual"]) * age / M["life"])
    return ((x["bldg"] - x["garage"]) + x["garage"] * M["garage_rate"]) / T * cost * k

def calc(x):
    t = x["land"] / T; lo, mid, hi = (t * u for u in x["land_unit"]); g = 1 + x["land10"] / 100
    c = M["cost"]; f = [mid * g + bval(x, 10, c[1]), lo * g + bval(x, 10, c[0]), hi * g + bval(x, 10, c[2])]
    x.update(tsubo=t, L=mid, Llo=lo, Lhi=hi, B=x["price"] - mid, now=mid + bval(x, 0, c[1]), f=f,
             drop=x["price"] - f[0], rate=(x["price"] - f[0]) / x["price"], share=mid / x["price"])

r10 = lambda v: f"{round(v / 10) * 10:,}"
live = [x for x in D["items"] if x["status"] == "掲載中" or "price" in x]
for x in live: calc(x)
live.sort(key=lambda x: x["rate"])
gone = [x for x in D["items"] if "price" not in x]
url = lambda x: f'https://suumo.jp/chukoikkodate/chiba/sc_{x["city"]}/nc_{x["nc"]}/'

# 外観の略図（写真の特徴をもとに描いた自作の図。写真のトレースではない）
R = lambda x, y, w, h, c, s="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {s}/>'
G = lambda p, c: f'<polygon points="{p}" fill="{c}"/>'
W = "#cfe3ee"
ART = {
 "senzokudai2": R(90,50,75,110,"#33353a")+R(165,42,75,64,"#ece9e2")+R(160,38,85,8,"#26272b")+R(90,105,75,55,"#ddd3c6")+R(165,95,75,65,"#8d9299")+R(105,66,30,9,W)+R(182,62,20,12,W)+R(207,62,20,12,W)+R(104,120,8,24,W)+R(70,160,190,22,"#c9c9c6")+'<circle cx="60" cy="140" r="17" fill="#6d9a55"/><circle cx="262" cy="145" r="15" fill="#6d9a55"/>',
 "senzokudai1": G("75,48 245,42 245,160 75,160","#30333a")+R(98,72,24,9,W)+R(160,72,24,9,W)+R(189,72,14,9,W)+R(208,72,26,9,W)+R(165,118,62,24,"#1f2126")+R(170,124,52,16,W)+"".join(R(125,130+i*7,150,5,"#5a4a40") for i in range(5))+R(78,134,44,34,"#777b80")+R(60,166,220,6,"#b9b9b5"),
 "nozomino": G("85,28 240,72 240,160 85,160","#1f2838")+R(150,72,8,20,W)+R(162,74,8,20,W)+R(195,82,8,18,W)+R(207,84,8,18,W)+"".join(R(92+j*52,112,46,48,"#a9adb0")+"".join(R(92+j*52,118+i*8,46,1.5,"#8a8e92") for i in range(5)) for j in range(2))+R(200,118,16,42,"#8a5a36")+R(75,160,190,20,"#c9c9c6"),
 "kurawami": G("50,92 118,92 118,160 50,160","#2f3237")+R(92,94,26,66,"#6b5748")+G("118,92 190,72 190,160 118,160","#35383e")+G("190,72 232,42 285,66 285,160 190,160","#2a2d32")+R(182,104,14,56,"#b5673a")+R(240,92,24,52,W)+R(140,160,150,12,"#a9a59c")+'<circle cx="215" cy="135" r="19" fill="#5f8f4c"/><rect x="262" y="20" width="5" height="150" fill="#8b8b86"/><circle cx="264" cy="98" r="9" fill="#d8784a"/><circle cx="264" cy="98" r="6" fill="#dde8ee"/>',
 "okubo6": G("95,78 165,26 165,160 95,160","#50657a")+G("165,26 255,76 255,160 165,160","#34475c")+G("172,58 246,88 246,98 172,68",W)+R(118,78,9,20,W)+R(178,112,76,48,"#5b4231")+R(192,120,48,36,W)+R(100,112,40,6,"#22282f")+R(108,120,16,40,"#a8703f")+R(40,160,150,18,"#c9c9c6")+R(195,152,95,18,"#e8e8e4")+'<circle cx="272" cy="128" r="17" fill="#7ea35f"/>',
 "kanaya": G("95,55 185,30 185,150 95,150","#f3f1ec")+G("185,82 275,68 275,150 185,150","#e8e5de")+R(108,62,30,18,"#2b2d30")+R(146,56,34,32,"#2b2d30")+R(146,82,34,2,"#999")+R(140,104,40,46,"#26282b")+R(192,102,76,46,"#26282b")+"".join(R(192,108+i*8,76,1.5,"#4a4d52") for i in range(5))+R(20,150,290,34,"#86b05c")+R(20,128,60,22,"#5b87a8")+"".join(f'<path d="M285 152 q{dx} -26 {dx*1.7} -8" stroke="#3f7340" stroke-width="5" fill="none"/>' for dx in (-16,-7,7,14)),
}
def pic(x):
    if PH:
        out = ""
        for n in SHOW.get(x["nc"], []):
            b = base64.b64encode(open(os.path.join(PH, f'{x["nc"]}_{n}.jpg'), "rb").read()).decode()
            out += f'<img alt="{e(x["name"])}の写真" src="data:image/jpeg;base64,{b}">'
        return out
    return (f'<svg viewBox="0 0 320 190" role="img" aria-label="{e(x["name"])}の外観の略図"><rect width="320" height="190" fill="#e6eff4"/>'
            f'<rect y="160" width="320" height="30" fill="#d5d3cb"/>{ART[x["id"]]}</svg><p class="note">外観の略図（自作）</p>')

ul = lambda a: "<ul>" + "".join(f"<li>{e(s)}</li>" for s in a) + "</ul>"
bar = lambda x: (f'<div class="bar"><i class="l" style="width:{x["share"]*100:.1f}%"></i><i class="b" style="width:{100-x["share"]*100:.1f}%"></i></div>')
top, sec = live[0], live[1]

rows = "".join(f'<tr><td>{i}</td><th><a href="#{x["id"]}">{e(x["name"])}</a></th><td class="n">{x["price"]:,}</td><td class="n">{r10(x["L"])}</td><td class="n">{r10(x["B"])}</td>'
  f'<td class="w">{bar(x)}<span class="note">土地 {x["share"]*100:.0f}%</span></td><td class="n">{r10(x["f"][0])}<br><span class="note">{r10(x["f"][1])}〜{r10(x["f"][2])}</span></td><td class="n"><b>−{x["rate"]*100:.0f}%</b></td><td class="c">{x["loc"]}</td></tr>' for i, x in enumerate(live, 1))
rows += "".join(f'<tr><td>−</td><th><a href="#{x["id"]}">{e(x["name"])}</a></th><td colspan="7">公開終了のため、データ取得不可</td></tr>' for x in gone)

cards = ""
for i, x in enumerate(live, 1):
    kv = [("価格", f'{x["price"]:,}万円'), ("土地", f'{x["land"]}㎡（{x["tsubo"]:.1f}坪）'), ("建物", f'{x["bldg"]}㎡（{x["bldg"]/T:.1f}坪）・{x["layout"]}'), ("築年月", x["built"].replace("-", "年") .replace("年0", "年") + "月"),
          ("場所", x["full"] + "・" + x["access"]), ("用途地域・建ぺい/容積", x["zone"]), ("設備", x["infra"]), ("状態", f'{x["status"]}（{x["last_seen"]}に確認）')]
    cards += (f'<section class="card" id="{x["id"]}"><h3><span class="rk">{i}位</span>{e(x["full"])}　{x["price"]:,}万円</h3><div class="two"><div class="pic">{pic(x)}</div><div><h4>外観の特徴</h4>{ul(x["look"])}</div></div>'
      f'<div class="split"><div><span>土地</span><b>約{r10(x["L"])}万円</b><small>{r10(x["Llo"])}〜{r10(x["Lhi"])}万円</small></div><div><span>建物</span><b>約{r10(x["B"])}万円</b><small>{r10(x["price"]-x["Lhi"])}〜{r10(x["price"]-x["Llo"])}万円</small></div>'
      f'<div><span>10年後の見立て</span><b>約{r10(x["f"][0])}万円</b><small>今より約{r10(x["drop"])}万円下がる</small></div></div>{bar(x)}'
      f'<p><b>土地の根拠</b>：{e(x["basis"])}坪{x["land_unit"][1]}万円 × {x["tsubo"]:.1f}坪で計算。</p>'
      f'<div class="two"><div><h4>値下がりしにくい点</h4>{ul(x["good"])}</div><div><h4>値下がりしやすい点</h4>{ul(x["bad"])}</div></div><h4>買う前に聞くこと</h4>{ul(x["ask"])}'
      f'<table class="kv">{"".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in kv)}</table><p><a class="btn" href="{url(x)}">SUUMOの広告を見る</a></p></section>')
for x in gone:
    cards += f'<section class="card" id="{x["id"]}"><h3>{e(x["full"])}（物件番号 {x["nc"]}）</h3><p><b>公開終了のため、データ取得不可。</b>{e(x["last_seen"])}に開いたところ、広告はもう消えていました。同じ千束台1丁目では3,790万円の家が掲載中ですが、同じ建物かどうかは確かめられません。</p></section>'

tbl = lambda h, rs: '<div class="scroll"><table class="cmp"><tr>' + "".join(f"<th>{e(c)}</th>" for c in h) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rs) + "</table></div>"

# ---- 新築との費用比較（10年分） ----
S = D["shinchiku"]
def cost10(c):
    P = c["initial"] + c["extra"]; r = S["rate"] / 1200; n = S["years"] * 12; pay = P * r / (1 - (1 + r) ** -n)
    bal = P; intr = cred = 0
    for y in range(S["horizon"]):
        for _ in range(12): i = bal * r; intr += i; bal -= pay - i
        cred += min(bal, c["limit"]) * 0.007
    tax = 0
    for y in range(S["horizon"]):  # 固定資産税：評価は㎡あたり11万円×経年、税率1.4%。長期優良の新築は5年間半額（120㎡まで）。土地は年3万円
        t = c["m2"] * S["tax_unit"] * max(0.2, 0.8 - 0.03 * (c["age"] + y)) * 0.014
        if c["new"] and y < 5: t *= 1 - 0.5 * min(1, 120 / c["m2"])
        tax += t + 3
    if c.get("ref"): sell = next(x for x in live if x["id"] == c["ref"])["f"][0]
    else: sell = c["land"] * (1 + c["land10"] / 100) + c["tsubo"] * M["cost"][1] * (1 - (1 - M["residual"]) * S["horizon"] / M["life"])
    c.update(P=P, intr=intr, cred=cred, tax=tax, sell=sell, net=P + intr + tax + c["repair"] - cred - sell)
for c in S["cases"]: cost10(c)
CC = {c["id"]: c for c in S["cases"]}
def shin():
    cs = S["cases"]; row = lambda t, f, b=False: "<tr><th>" + t + "</th>" + "".join(f'<td class="n">{"<b>" if b else ""}{f(c)}{"</b>" if b else ""}</td>' for c in cs) + "</tr>"
    t = ('<div class="scroll"><table class="main"><tr><th>万円</th>' + "".join(f'<th>{"新築" if c["new"] else "中古"}<br>{e(c["short"])}</th>' for c in cs) + "</tr>"
      + row("最初にかかる総額", lambda c: r10(c["P"]), True) + row("＋ローンの利息（10年）", lambda c: r10(c["intr"])) + row("＋固定資産税（10年）", lambda c: r10(c["tax"]))
      + row("＋修理費（10年）", lambda c: r10(c["repair"])) + row("−住宅ローン減税（10年・上限）", lambda c: "−" + r10(c["cred"])) + row("−10年後に売れる金額", lambda c: "−" + r10(c["sell"]))
      + row("10年間の実質負担", lambda c: r10(c["net"]), True) + "</table></div>")
    A, B, C, Dd = CC["A"], CC["B"], CC["C"], CC["D"]
    return f"""<h2 id="shinchiku">備考：新築で建てる場合とどちらが得か</h2>
<div class="ans"><p><b>計画の家と比べると、中古のほうがはっきり安上がりです。中古と同じ広さの家を新築する場合は、最初の支払いは中古が安く、10年住むとほぼ同じです。</b></p>
<p><b>計画の家</b>（中庭・タイル・サウナつき）は、工務店さんの概算のままで約{r10(A["P"])}万円、2階のバルコニーをなくして約{r10(B["P"])}万円です。10年間の実質負担は、千束台2丁目の中古より約{r10(B["net"]-Dd["net"])}〜{r10(A["net"]-Dd["net"])}万円重くなります。中庭や広さなど、中古にはないものの値段でもあります。</p>
<p><b>千束台2丁目の中古と同じ広さの家</b>を千束台に新築すると、総額は約{r10(C["P"])}万円で、中古（諸費用込み約{r10(Dd["P"])}万円）より約{r10(C["P"]-Dd["P"])}万円高くなります。ただし新築は減税が大きく、修理費が少なく、10年後も高く売れるので、10年間の実質負担の差は約{r10(C["net"]-Dd["net"])}万円まで縮まります。建築費や金利の前提を少し変えると逆転する差です。</p></div>
<h3 style="margin-top:20px">10年住んで売った場合の比較</h3>{t}
<h3 style="margin-top:24px">使える補助金と税金の軽減</h3>
{tbl(["制度", "新築", "中古", "差"], [
 ["住宅ローン減税（2027年入居）", "長期優良住宅は借入4,500万円まで、0.7%を13年間", "省エネの証明がなければ2,000万円まで・10年間。長期優良・ZEH水準の証明があれば3,500万円まで・13年間", "新築が有利。上の表に計算済み"],
 ["国の新築補助金", "2026年の事業では、省エネ性能が最上位の家（GX志向型）が110万円。長期優良住宅の75万円は子育て・若い夫婦の世帯だけ", "対象外", "2027年分は未決定なので、表には入れていない"],
 ["木更津市の中古住宅の補助金", "対象外", "80万円＋加算で最大150万円。中学生以下の子がいるか、夫婦とも40歳未満で、原則3年以上市外に住んでいた世帯だけ。申請は2027年3月31日まで", "条件に合えば中古がさらに有利。表には入れていない"],
 ["固定資産税", "長期優良住宅は建物が5年間半額", "築3年を過ぎると半額の期間は終わり（長期優良なら5年まで）", "半額の期間は新築が有利だが、10年の合計はほぼ同じ。表に計算済み"],
 ["不動産取得税", "長期優良住宅は評価額から1,300万円を引ける", "1997年4月以降の家は1,200万円を引ける", "どちらもほぼ0円の見込み"],
 ["消費税", "建物に10%", "個人が売主ならかからない。会社が売主なら価格に含まれている", "広告の価格・概算とも税込で比較"]])}
<h3 style="margin-top:24px">この比較の前提</h3><ul>
<li>ローンは、総額を全部借りて金利{S["rate"]}%・{S["years"]}年と仮に置いた。減税は、納めている所得税・住民税が少ないと表の金額まで戻らない。</li>
<li>計画の家は土地1,300万円の仮置き。土地を500万円にすると総額は800万円下がるが、売れる金額も同じだけ下がるので、実質負担はほとんど変わらない。</li>
<li>工務店さんの概算には、上下水道の引き込み・浄化槽・深い基礎・土地の仲介手数料などが「別途」で入っていない。新築の総額はさらに増えることがある。</li>
<li>「バルコニーなし」の金額は、もらった価格表からこちらで計算したもので、工務店さんに確認中。</li>
<li>「中古と同じ広さを新築」は、土地1,210万円（55坪×22万円）に、同じ工務店さんの価格表から31.5坪の本体を約2,150万円と推定し、付帯工事・申請・照明・エアコン・外構・諸費用・消費税を足した。中古についているウッドデッキ・床暖房は入れていない。</li>
<li>中古の諸費用は登記・保険などで約65万円。千束台1丁目は仲介手数料の約132万円を足した。</li>
<li>修理費は、新築50万円、中古150万円（外壁の塗り直しなど）と仮に置いた。</li></ul>"""
CSS = """:root{--ink:#1d1d1f;--sub:#6e6e73;--line:#e5e5ea;--land:#2f7d5b;--bld:#d9a441}*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:var(--ink);background:#fafaf8;line-height:1.7}
header,main{max-width:1100px;margin:auto;padding:0 20px}header{padding-top:40px}main{padding-bottom:64px}h1{font-size:27px;line-height:1.4;margin:8px 0}h2{font-size:20px;margin:44px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}h3{font-size:18px;margin:0 0 12px}h4{font-size:14px;margin:12px 0 4px}
.note,small{color:var(--sub);font-size:12px}.ans,.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}.ans p{margin:6px 0}.card{margin:18px 0;scroll-margin-top:12px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#fff;font-size:14px;border:1px solid var(--line)}th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}tr:first-child>th,.kv th{background:#f4f4f2}.main{min-width:900px}.cmp{min-width:680px}.n{text-align:right;white-space:nowrap}.c{text-align:center}.w{width:150px}.kv th{width:28%}.kv{margin-top:14px}
.bar{display:flex;gap:2px;height:12px;border-radius:4px;overflow:hidden;margin:6px 0}.bar i{display:block}.l{background:var(--land)}.b{background:var(--bld)}.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin:0 5px 0 12px;vertical-align:-1px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px}.pic svg,.pic img{width:100%;border-radius:8px;display:block;margin-bottom:6px}.pic .note{margin:0}ul{margin:4px 0;padding-left:1.3em}.rk{background:#1d1d1f;color:#fff;border-radius:12px;padding:3px 10px;font-size:13px;margin-right:10px}
.split{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:16px}.split div{background:#f4f4f2;border-radius:8px;padding:10px 12px}.split span,.split b,.split small{display:block}.split span{font-size:13px}.split b{font-size:19px}
.btn{display:inline-block;background:#1d1d1f;color:#fff;text-decoration:none;padding:9px 16px;border-radius:8px;font-size:14px}@media(max-width:640px){.two,.split{grid-template-columns:1fr}.card{padding:16px 14px}.kv td{overflow-wrap:anywhere}}"""
out = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>中古7件の土地と建物の内訳・値下がりの比較</title><style>{CSS}</style></head><body>
<header><p class="note"><a href="chuko.html">← 中古住宅の記録に戻る</a></p><h1>中古7件の土地と建物の内訳・値下がりの比較</h1><p>木更津・袖ケ浦・富津の中古住宅7件（掲載中{len(live)}件・終了{len(gone)}件）を、{Y}年{MO}月22日のSUUMOの情報で比べました。広告に内訳は載っていないため、土地と建物の金額は周辺の地価から出した仮説です。</p></header><main>
<div class="ans"><p><b>いちばん値下がりしにくそうなのは、{e(top["name"])}（{top["price"]:,}万円）です。</b>10年後の見立ては約{r10(top["f"][0])}万円（−{top["rate"]*100:.0f}%）です。</p>
<p>2位の{e(sec["name"])}（−{sec["rate"]*100:.0f}%）とは僅差で、誤差の範囲です。土地の割合は{e(sec["name"])}のほうが高く（{sec["share"]*100:.0f}%と{top["share"]*100:.0f}%）、{e(top["name"])}は建物が広い分だけ上回ります。さらに、売主から直接買えるので仲介手数料もかかりません（この計算の外）。</p>
<p>場所で見ても千束台がいちばん強く、3位以下とは差があります。金谷は、住宅としては最も値下がりしやすい見立てです。</p>
<p>新築の計画の家と比べると、費用は中古のほうが安上がりです（<a href="#shinchiku">備考：新築で建てる場合とどちらが得か</a>）。</p></div>
<h2>7件の比較</h2><p class="note">単位は万円。10年後の値下がりが小さい順。10年後の欄の下段は、低めと高めの見立て。<span class="key"><i class="l"></i>土地<i class="b"></i>建物</span></p>
<div class="scroll"><table class="main"><tr><th>順位</th><th>物件</th><th>価格</th><th>土地</th><th>建物</th><th>内訳</th><th>10年後</th><th>値下がり</th><th>場所</th></tr>{rows}</table></div>
<p class="note">「建物」は、価格から土地を引いた残りです。眺め・設備・売主の上乗せ分も含みます。</p>
<h2>値下がりしにくい場所の順</h2>{tbl(["順", "場所", "基準地価（2026年）", "前年比", "市の人口（2020→2050年）", "見立て"], D["areas"])}
<h2>物件ごとの内容</h2>{cards}
{shin()}
<h2>災害リスク</h2>{tbl(["物件", "標高", "土砂災害の警戒区域", "浸水（洪水・高潮・津波）"], D["hazard"])}<p class="note">SUUMOの地図の位置で調べました。実際の敷地とは数百mずれることがあるので、買う前に正確な住所で確かめてください。</p>
<h2>計算のしかた</h2><ul><li><b>土地</b>：近くの基準地価・公示地価と、売地の売出価格から坪単価を決め、面積を掛けた。</li><li><b>今の建物</b>：価格 − 土地。</li>
<li><b>10年後の建物</b>：同じ家を今建てる費用を坪{M["cost"][1]}万円（低め{M["cost"][0]}・高め{M["cost"][2]}）と置き、{M["life"]}年で1割まで下がるとした。ガレージは半額で計算。</li>
<li><b>10年後の土地</b>：千束台は+10%、金谷は−15%、ほかは横ばいと置いた。</li><li><b>入れていないもの</b>：仲介手数料・税金・修理費・物価の上昇・宿としての収入。</li></ul>
<p>坪単価・建築費・10年後の土地の変化は、どれも仮の数字です。不動産会社の査定や鑑定ではないので、金額そのものより物件どうしの順番を見る資料として使ってください。</p>
<h2>出典</h2><ul>{"".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in D["sources"])}<li>物件の情報と周辺の売出価格：SUUMO（2026年12月22日に確認）</li></ul>
<p class="note">地価は民間の集計サイトの値で、国土交通省の原データとは照合していません。{"手元用のページです。写真はSUUMOの広告のものなので、公開しないでください。" if PH else "広告の写真は転載せず、外観の略図と特徴を載せています。"}</p></main></body></html>"""
dst = sys.argv[3] if PH else os.path.join(PUB, "hikaku.html")
open(dst, "w", encoding="utf-8").write(out); print(dst)
for x in live: print(x["name"], x["price"], "土地", round(x["L"]), "建物", round(x["B"]), "今の理論値", round(x["now"]), "10年後", [round(v) for v in x["f"]], f'{x["rate"]:.1%}', f'{x["share"]:.0%}')

for c in S["cases"]: print(c["id"], {k: round(c[k]) for k in ("P","intr","tax","repair","cred","sell","net")})
