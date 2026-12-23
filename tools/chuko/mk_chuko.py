"""
中古住宅の調査ページ chuko.html を chuko.json から作る。
Run: python3 tools/chuko/mk_chuko.py   （public/ で実行。chuko.html を public/ 直下に書く）

探すたびに chuko.json の searches に1回分、listings に物件を足してから実行する。
物件の広告が消えても中身が分かるよう、listings の summary は自分の言葉で詳しめに書く（広告の文の丸写しと写真の転載はしない）。
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.dirname(os.path.dirname(HERE))
D = json.load(open(os.path.join(HERE, "chuko.json"), encoding="utf-8"))
e = html.escape

CSS = """
:root{--ink:#1d1d1f;--sub:#6e6e73;--line:#e5e5ea;--bg:#fafaf8;--acc:#2b2b2b}
*{box-sizing:border-box} body{margin:0;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}
header{padding:48px 24px 24px;max-width:1100px;margin:auto} h1{font-size:28px;margin:0 0 8px} .lead{color:var(--sub);margin:0}
main{max-width:1100px;margin:auto;padding:0 24px 64px} h2{font-size:19px;margin:40px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:24px 0 0}
.fact{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px} .fact b{display:block;font-size:20px} .fact span{color:var(--sub);font-size:13px}
.btns{display:flex;flex-wrap:wrap;gap:10px} .btn{display:inline-block;background:var(--acc);color:#fff;text-decoration:none;padding:12px 18px;border-radius:8px;font-weight:600}
.btn.sub{background:#fff;color:var(--ink);border:1px solid var(--line)}
.note{color:var(--sub);font-size:13px}
.box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 18px}
table.kv,table.cmp,table.rej{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:14px}
table.kv th,table.kv td,table.cmp th,table.cmp td,table.rej th,table.rej td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
table.kv th{width:24%;background:#f4f4f2;font-weight:600}
table.cmp th{background:#f4f4f2;font-weight:600} table.cmp td.m{text-align:center;font-size:17px;width:9em}
table.rej th{background:#f4f4f2;font-weight:600}
.scroll{overflow-x:auto}
.lot{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:16px 0}
.lothead{display:flex;gap:14px;align-items:flex-start} .lothead h3{margin:0;font-size:17px}
.rk{flex:none;padding:4px 10px;border-radius:14px;background:var(--acc);color:#fff;font-size:13px;font-weight:700;white-space:nowrap}
.rk.ref{background:#8a8a8e}
.price{margin:2px 0 0;font-size:20px;font-weight:700}
.headline{margin:10px 0;font-weight:600}
.lot ul{padding-left:1.4em;margin:6px 0} .lot li{margin:3px 0}
.gap{background:#f4f4f2;border-radius:8px;padding:10px 14px;margin:10px 0}
.status{color:var(--sub);font-size:13px;margin:2px 0 0}
@media(max-width:640px){table.kv,table.kv tbody,table.kv tr,table.kv th,table.kv td{display:block;width:auto} table.kv th{border-bottom:none;padding-bottom:2px} td{overflow-wrap:anywhere}}
"""


def kv(rows):
    return '<table class="kv">' + "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows) + "</table>"


def main():
    P, C, S, L, R = D["plan"], D["criteria"], D["searches"], D["listings"], D["rejected"]
    last = S[-1]
    live = [x for x in L if x["status"] == "掲載中"]
    ref = [x for x in L if x["status"] != "掲載中"]

    # この計画と候補の比べ表
    head = "<tr><th>この家の特徴</th>" + "".join(f"<th>{e(x['title'].split('（')[0])}<br><span class=note>{e(x['price'])}</span></th>" for x in L) + "</tr>"
    body = "".join("<tr><td>" + e(c["label"]) + "</td>" + "".join(f"<td class=m>{e(x['match'].get(c['key'], '−'))}</td>" for x in L) + "</tr>" for c in C)
    cmp = f'<div class="scroll"><table class="cmp">{head}{body}</table></div>'

    plan_rows = [("価格", P["price"]), ("建物", P["building"]), ("土地", P["land"]), ("形", P["shape"]),
                 ("中庭", P["court"]), ("中庭側の壁", P["glass"]), ("中庭の床", P["floor"]), ("キッチン", P["kitchen"])]

    lots = ""
    for x in L:
        cls = "rk" if x["status"] == "掲載中" else "rk ref"
        links = "".join(f'<a class="btn sub" href="{e(l["url"])}">{e(l["label"])}</a>' for l in x["links"])
        lots += (f'<div class="lot" id="{e(x["id"])}"><div class="lothead"><span class="{cls}">{e(x["rank"])}</span><div>'
                 f'<h3>{e(x["title"])}</h3><p class="price">{e(x["price"])}</p>'
                 f'<p class="status">状態：{e(x["status"])}（最初に見た日 {e(x["first_seen"])}・最後に確かめた日 {e(x["last_seen"])}）</p></div></div>'
                 f'<p class="headline">{e(x["headline"])}</p>'
                 f'<h4>どんな家か（広告が消えても分かるように要約）</h4><ul>' + "".join(f"<li>{e(s)}</li>" for s in x["summary"]) + "</ul>"
                 f'<div class="gap"><b>この計画との差</b>：{e(x["gap"])}</div>'
                 f'{kv(x["facts"])}<p class="btns" style="margin-top:12px">{links}</p></div>')

    rej = ('<div class="scroll"><table class="rej"><tr><th>物件</th><th>価格</th><th>建物・土地</th><th>外した理由</th></tr>'
           + "".join(f'<tr><td><a href="{e(r["url"])}">{e(r["title"])}</a></td><td>{e(r["price"])}</td><td>{e(r["spec"])}</td><td>{e(r["why"])}</td></tr>' for r in R)
           + "</table></div>")

    hist = ""
    for s in reversed(S):
        hist += (f'<div class="box" style="margin:12px 0"><p style="margin:0"><b>{e(s["date"])}</b>　{e(s["area"])}・{e(s["budget"])}・{e(s["type"])}</p><ul>'
                 + "".join(f'<li><b>{e(src["site"])}</b>（{e(src["how"])}）：{e(src["words"])}</li>' for src in s["sources"])
                 + f'</ul><p style="margin:0"><b>結果</b>：{e(s["result"])}</p></div>')

    out = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>中古住宅で探すと（千葉県・5,000万円以内）</title>
<meta name="robots" content="noindex">
<style>{CSS}</style></head><body>
<header><p class="lead"><a href="./">← 中庭のある家（計画案）に戻る</a></p>
<h1>中古住宅で探すと（千葉県・5,000万円以内）</h1>
<p class="lead">この計画と同じように、<b>タイルの中庭をL字の建物と塀で囲み、中庭側が床から天井までのガラス</b>になっている中古住宅が、千葉県で5,000万円以内で売りに出ていないかを探した記録です。実際に売りに出ている物件のデータを、「中古住宅だとこのくらい」の比較用に残しています。広告はいずれ消えるので、物件ごとに中身を要約してあります。</p>
<div class="facts">
<div class="fact"><b>0件</b><span>この計画と同じ造りの物件（{e(last["date"])}時点）</span></div>
<div class="fact"><b>{len(live)}件</b><span>近い物件（売り出し中）</span></div>
<div class="fact"><b>{len(ref)}件</b><span>参考（成約済み）</span></div>
<div class="fact"><b>{len(R)}件</b><span>見たが外した物件</span></div>
</div></header>
<main>
<p class="btns" style="margin-top:28px"><a class="btn" href="hikaku.html">吉永が見た目でピックアップした家（中古7件）</a> <a class="btn" href="shisan/">Claude Codeがリサーチした家（20件）</a> <a class="btn" href="umi/">海が見える家と津波（千葉25軒）</a> <a class="btn" href="umi/kanagawa.html">海が見える家と津波（神奈川43軒）</a></p>
<h2>結論（{e(last["date"])}時点）</h2>
<p>{e(last["result"])}</p>
<p>中古住宅で「中庭」とうたう物件のほとんどは、玄関脇の坪庭や家の中の光庭でした。<b>リビングの前の広い中庭を塀で囲み、中庭側を全面ガラスにした家</b>は、建築家に頼んだ注文住宅に多い造りで、中古で出ることがまれです。出てもR不動産のような専門サイトで売られ、すぐに売れてしまいます（我孫子市の例）。</p>

<h2>この計画と比べると</h2>
<p class="note">○＝同じ／△＝近いが違う／×＝違う／−＝広告や記事から分からない</p>
{cmp}
<h3 style="font-size:16px;margin:24px 0 8px">比べたこの計画の中身</h3>
{kv(plan_rows)}

<h2>近い物件</h2>
{lots}

<h2>見たが外した物件</h2>
<p class="note">「中庭」「パティオ」「コートヤード」と書かれていたが、写真・間取り図で見て違ったもの。</p>
{rej}

<h2>探し方（次に探すときも同じ方法で）</h2>
<ul>
<li>SUUMOとLIFULL HOME'Sで、千葉県・中古一戸建て・5,000万円以内に絞り、フリーワードで「中庭」「パティオ」「コートハウス」「コの字」「ロの字」などを入れる。</li>
<li>「L字」で探すと、ほとんど「L字キッチン」が出てくるので役に立たない。</li>
<li>アットホームにはキーワードで絞り込む機能がない（AIの並び替えだけ）。</li>
<li>建築家の家は、東京R不動産・房総R不動産と、物件ファン（「中庭」「スケスケ」のタグ）に出ることがある。</li>
<li>見つかった物件は、広告の文だけで決めずに、<b>写真と間取り図で</b>中庭の広さ・床・囲い方・ガラスを確かめる。</li>
<li>SUUMOとHOME'Sで「中庭」の条件を保存して新着の通知を受けると、出たときにすぐ分かる。</li>
</ul>

<h2>買う前に確かめること</h2>
<ul>
<li>ハザードマップ（土砂災害・浸水）。この調査では物件ごとのハザードマップはまだ確かめていない。</li>
<li>光回線が引けるか（この家では必須）。</li>
<li>中庭の排水（水勾配・排水溝）と、ガラスまわりの雨漏り。</li>
<li>リフォームで近づける場合は、塀・中庭のタイル・大きなサッシの見積もり（工務店に依頼）。</li>
<li>建物状況調査（インスペクション）と、2025年4月以降の増改築で建築確認が要るか。</li>
</ul>

<h2>調べた記録</h2>
{hist}
<p class="note" style="margin-top:32px">物件の情報は各サイトの広告から要約したものです。最新の状態・正確な内容は各サイトと不動産会社で確認してください。写真は転載していません。</p>
</main></body></html>
"""
    open(os.path.join(PUB, "chuko.html"), "w", encoding="utf-8").write(out)
    print(os.path.join(PUB, "chuko.html"))


if __name__ == "__main__":
    main()
