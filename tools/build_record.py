#!/usr/bin/env python3
"""Build record.html ("On the record") from record.json.
Entries keep their number for good (R1, R2 ...): add new ones at the end of
record.json with the next number, whatever their date. The page sorts by date.
Run from the repository root:  python3 tools/build_record.py"""
import html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
R = json.loads((ROOT / 'record.json').read_text(encoding='utf-8'))
esc = html.escape
KINDS = {
 'Slip': 'Said "Jews", then corrected it to "Israelis" or "Zionists".',
 'Swap': '"Zionist" used where the people meant are plainly Jews.',
 'Translation': 'The word for Jews became "Israelis" in translation.',
 "Israel shouldn't exist": 'Calls for Israel to be removed or destroyed.',
 'Said openly': 'No fig leaf at all.',
}
def entry(e):
    src = ''.join(f'<a href="{esc(s["u"])}" rel="noopener">{esc(s["t"])}</a>' for s in e['src'])
    return (f'<article class="e" id="{esc(e["id"])}" data-k="{esc(e["kind"])}" data-w="{esc(e["where"])}" data-y="{e["y"]}">'
            f'<div class="m"><a class="n" href="#{esc(e["id"])}">{esc(e["id"])}</a> · {esc(e["date"])} · {esc(e["where"])} · <span class="k">{esc(e["kind"])}</span></div>'
            f'<h3>{esc(e["who"])}</h3><p class="r">{esc(e["role"])}</p>'
            f'<blockquote>{esc(e["words"])}</blockquote>'
            f'<p><b>What happened next.</b> {esc(e["next"])}</p><div class="s">{src}</div></article>')
rows = sorted(R, key=lambda e: (e['y'], int(e['id'][1:])))
kinds = ''.join(f'<option>{esc(k)}</option>' for k in KINDS)
legend = ''.join(f'<li><b>{esc(k)}</b>: {esc(v)}</li>' for k, v in KINDS.items())
page = f'''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>On the record | Palestinitis</title>
<meta name="description" content="Public figures' own words about Jews, on the record and sourced. A companion to the Palestinitis books.">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📖</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Merriweather:ital,wght@0,300;0,400;0,700;1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#141414);--panel:light-dark(#f6f5f3,#1d1d1d);--ink:light-dark(#141414,#efece8);--muted:light-dark(#5f5a56,#a9a39d);--rule:light-dark(#e4e0db,#333);--red:light-dark(#a3121a,#e0565c)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Merriweather,Georgia,serif;-webkit-font-smoothing:antialiased}}
main{{max-width:760px;margin:0 auto;padding:32px 20px 80px}}a{{color:inherit}}
.top{{font:500 14px Inter,system-ui,sans-serif;display:flex;gap:18px;flex-wrap:wrap;margin-bottom:28px}}.top a{{text-decoration:none;color:var(--muted)}}
h1{{font-size:2.2em;line-height:1.2;margin:.2em 0 .3em}}.lede{{color:var(--muted)}}
.leg{{font-size:.9em;background:var(--panel);border-radius:10px;padding:14px 18px 14px 36px}}
.f{{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0;font:14px Inter,system-ui,sans-serif}}
.f select,.f input{{font:inherit;padding:8px 10px;border:1px solid var(--rule);border-radius:8px;background:var(--bg);color:var(--ink)}}.f input{{flex:1;min-width:160px}}
.e{{border-top:1px solid var(--rule);padding:22px 0}}.e:target{{background:var(--panel)}}
.m{{font:500 13px Inter,system-ui,sans-serif;color:var(--muted)}}.n{{color:var(--red);text-decoration:none;font-weight:600}}.k{{text-transform:uppercase;letter-spacing:.04em}}
h3{{margin:.3em 0 0;font-size:1.2em}}.r{{margin:0;color:var(--muted);font-size:.9em}}
blockquote{{margin:12px 0;padding-left:16px;border-left:3px solid var(--red)}}
.s{{display:flex;flex-wrap:wrap;gap:4px 14px;font:500 13px Inter,system-ui,sans-serif}}.s a{{color:var(--muted)}}
#cnt{{font:13px Inter,system-ui,sans-serif;color:var(--muted)}}
</style></head><body><main>
<nav class="top"><a href="./">Palestinitis</a><a href="https://palestinitis-book.github.io/palestinitis-2/">Palestinitis 2</a><a href="https://palestinitis-book.github.io/palestinitis-3/">Palestinitis 3</a></nav>
<p class="m">A companion to the Palestinitis books, by Herbert Paganini</p>
<h1>On the record</h1>
<p class="lede">People in public life say they have nothing against Jews, only against Israel. Sometimes their own words say otherwise. This is a running list of those words: quoted exactly, with the source, and with what happened next. Each entry keeps its number for good, so the books can refer to it.</p>
<p>It is a list of words, not of verdicts on people. Where someone corrected themselves, apologised, or was cleared, that is recorded too.</p>
<ul class="leg">{legend}</ul>
<div class="f"><select id="fk" aria-label="Kind"><option value="">All kinds</option>{kinds}</select>
<select id="fw" aria-label="Where"><option value="">UK and elsewhere</option><option>UK</option><option>Elsewhere</option></select>
<input id="fq" type="search" placeholder="Search names and words" aria-label="Search"></div>
<p id="cnt"></p>
{''.join(entry(e) for e in rows)}
<p class="m" style="margin-top:40px">© Herbert Paganini. Corrections welcome via the Contact page of <a href="./#contact">Palestinitis</a>.</p>
</main>
<script>
const es=[...document.querySelectorAll('.e')],fk=document.getElementById('fk'),fw=document.getElementById('fw'),fq=document.getElementById('fq'),c=document.getElementById('cnt');
function go(){{const k=fk.value,w=fw.value,q=fq.value.toLowerCase();let n=0;es.forEach(e=>{{const ok=(!k||e.dataset.k===k)&&(!w||e.dataset.w===w)&&(!q||e.textContent.toLowerCase().includes(q));e.hidden=!ok;n+=ok}});c.textContent=n+' of '+es.length+' entries'}}
[fk,fw,fq].forEach(x=>x.addEventListener('input',go));go();
</script>
<script data-goatcounter="https://palestinitis.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body></html>
'''
(ROOT / 'record.html').write_text(page, encoding='utf-8')
print(f'record.html: {len(R)} entries')
