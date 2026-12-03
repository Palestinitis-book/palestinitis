#!/usr/bin/env python3
"""Build stand-alone pages for the Preface, each chapter and each case history,
plus sitemap.xml, from index.html. Also makes sure index.html carries the
link-preview tags and loads extras.css / extras.js.

Run from the repository root:  python3 tools/build_pages.py
A GitHub Action runs it on every push to main, so index.html stays the only
file anyone needs to edit.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://palestinitis-book.github.io/palestinitis/'
IMG = BASE + 'og.png'
SITE_DESC = "A father's account of being a British Jew in Britain since October 7th. Work in progress."

src = (ROOT / 'index.html').read_text(encoding='utf-8')

# ---------- 1. index.html: preview tags + extras (idempotent) ----------
HEAD = f'''<!-- extras:head -->
<link rel="canonical" href="{BASE}">
<meta property="og:site_name" content="Palestinitis">
<meta property="og:image" content="{IMG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Palestinitis, by Herbert Paganini">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Palestinitis">
<meta name="twitter:description" content="{SITE_DESC}">
<meta name="twitter:image" content="{IMG}">
<link rel="stylesheet" href="extras.css">
<!-- /extras:head -->'''
TAIL = '<!-- extras:js --><script src="extras.js"></script><!-- /extras:js -->'
new = re.sub(r'<!-- extras:head -->.*?<!-- /extras:head -->\n?', '', src, flags=re.S)
new = re.sub(r'<!-- extras:js -->.*?<!-- /extras:js -->\n?', '', new, flags=re.S)
new = new.replace('</head>', HEAD + '\n</head>', 1)
new = new.replace('</body>', TAIL + '\n</body>', 1)
if new != src:
    (ROOT / 'index.html').write_text(new, encoding='utf-8')
    src = new

# ---------- 2. pieces of the book ----------
def section(view):
    m = re.search(r'<section class="view" id="v-%s"[^>]*>' % re.escape(view), src)
    if not m:
        return None
    i, depth = m.end(), 1
    while depth:
        a, b = src.find('<section', i), src.find('</section>', i)
        if a != -1 and a < b:
            depth, i = depth + 1, a + 8
        else:
            depth, i = depth - 1, b + 10
    return src[m.end():i - 10]

css = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
nav = re.search(r'<nav aria-label="Book">.*?</nav>', src, re.S).group(0)
footer = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
refs = json.loads(re.search(r'id="refs-data">(.*?)</script>', src, re.S).group(1))
chron = json.loads(re.search(r'id="chron-data">(.*?)</script>', src, re.S).group(1))
chron_lite = {e['id']: {'d': e['d'], 'y': e['y']} for e in chron}
READ = json.loads(re.search(r'const READ=(\[.*?\]);', src).group(1))
STORIES = json.loads(re.search(r'const STORY_TITLES=(\{.*?\});', src).group(1))

def jsstr(s):
    return s.replace("\\'", "'").replace('\\"', '"')
chap = []  # (title, summary) in order
for t, d in re.findall(r"\[\s*'((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)','(?:Drafted|Partial|Outlined)'", src):
    chap.append((jsstr(t), jsstr(d)))

story_desc = {}
for slug, d in re.findall(r'<a href="#story-([\w-]+)"><span class="k">.*?</span><span class="nm">.*?</span><span class="d">(.*?)</span>', src, re.S):
    story_desc[slug] = html.unescape(re.sub('<[^>]+>', '', d))

pages = [('preface', 'Preface', 'Why a father writes down what happened to British Jews after October 7th, for his daughters, and how to read it.', 'page')]
for n in READ:
    t, d = chap[n - 1]
    pages.append((f'ch-{n}', f'Chapter {n}: {t}', d, 'chapter'))
for slug, t in STORIES.items():
    pages.append((f'story-{slug}', t, story_desc.get(slug, SITE_DESC), 'case history'))
FILES = {v for v, *_ in pages}

def relink(h):
    def fix(m):
        target = m.group(1)
        dt = m.group(2)
        if target == 'chronicle' and dt:
            return f'href="./#chronicle/{dt}"'
        if target in FILES:
            return f'href="{target}.html"'
        if target in ('home', ''):
            return 'href="./"'
        return f'href="./#{target}"'
    h = re.sub(r'href="#([\w-]*)"(?: data-target="([^"]*)")?', fix, h)
    h = re.sub(r' data-(?:part|target)="[^"]*"', '', h)
    return h

def esc(s):
    return html.escape(s, quote=True)

def short(s, n=200):
    s = ' '.join(s.split())
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'

REFJS = r'''
(function(){
var sec=document.querySelector('main section'),v=document.body.dataset.page;
var list=JSON.parse(document.getElementById('refs-data').textContent),CL=JSON.parse(document.getElementById('chron-lite').textContent);
var esc=function(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var host=function(u){try{return new URL(u).hostname.replace(/^www\./,'')}catch(e){return 'source'}};
if(list.length){
var tw=document.createTreeWalker(sec,NodeFilter.SHOW_TEXT,{acceptNode:function(t){return t.parentElement.closest('.pn,.wip,.refs,.share,.full,h2,h3')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}});
var nodes=[];while(tw.nextNode())nodes.push(tw.currentNode);
var found=list.map(function(r){for(var j=0;j<nodes.length;j++){var i=nodes[j].nodeValue.indexOf(r.a);if(i>=0)return{r:r,j:j,i:i+r.a.length}}return{r:r,j:1e9,i:0}});
found.slice().sort(function(x,y){return x.j-y.j||x.i-y.i}).forEach(function(f,k){f.k=k+1});
found.filter(function(f){return f.j<1e9}).sort(function(x,y){return y.j-x.j||y.i-x.i}).forEach(function(f){
var after=nodes[f.j].splitText(f.i),s=document.createElement('sup');s.className='ref';
s.innerHTML='<a href="#ref-'+f.k+'" id="cite-'+f.k+'" aria-label="Reference '+f.k+'">'+f.k+'</a>';after.parentNode.insertBefore(s,after)});
var items=found.slice().sort(function(x,y){return x.k-y.k}).map(function(f){var r=f.r;
var up=f.j<1e9?'<a class="up" href="#cite-'+f.k+'" aria-label="Back to text">↑</a>':'';
var links=r.u.map(function(u){return '<a href="'+esc(u)+'" rel="noopener">'+esc(host(u))+'</a>'}).concat(r.c.filter(function(id){return CL[id]}).map(function(id){return '<a href="./#chronicle/'+esc(id)+'">Chronicle: '+esc(CL[id].d)+' '+CL[id].y+'</a>'}));
return '<li id="ref-'+f.k+'">'+up+esc(r.n)+(links.length?'<div class="rl">'+links.join('')+'</div>':'')+'</li>'});
var box=document.createElement('section');box.className='refs';box.innerHTML='<h3>References</h3><ol>'+items.join('')+'</ol>';
var sh=sec.querySelector('.share');sec.insertBefore(box,sh||null);}
var root=document.documentElement,btn=document.getElementById('theme');
function isDark(){var t=root.dataset.theme;return t?t==='dark':matchMedia('(prefers-color-scheme: dark)').matches}
function label(){btn.textContent=isDark()?'Light mode':'Dark mode'}
try{var s=localStorage.getItem('pal-theme');if(s)root.dataset.theme=s}catch(e){}
label();btn.addEventListener('click',function(){root.dataset.theme=isDark()?'light':'dark';try{localStorage.setItem('pal-theme',root.dataset.theme)}catch(e){}label()});
})();
'''

def share_html(url, title, kind):
    from urllib.parse import quote
    t = title + ' | Palestinitis'
    q = lambda s: quote(s, safe='')
    return ('<div class="share"><span class="lbl">Share this %s:</span>' % kind +
            f'<a target="_blank" rel="noopener" href="https://x.com/intent/tweet?text={q(t)}&amp;url={q(url)}">X</a>'
            f'<a target="_blank" rel="noopener" href="https://wa.me/?text={q(t + " " + url)}">WhatsApp</a>'
            f'<a target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={q(url)}">Facebook</a>'
            f'<a target="_blank" rel="noopener" href="https://www.reddit.com/submit?url={q(url)}&amp;title={q(t)}">Reddit</a>'
            f'<button type="button" data-copy="{url}">Copy link</button></div>')

head_common = src[src.find('<meta charset'):src.find('<title>')]
fonts = '\n'.join(re.findall(r'<link[^>]*fonts\.g[^>]*>', src))

for view, title, desc, kind in pages:
    body = section(view)
    if body is None:
        continue
    url = f'{BASE}{view}.html'
    body = relink(body)
    pn_at = body.rfind('<div class="pn">')
    sh = share_html(url, re.sub(r'^Chapter \d+: ', '', title), kind)
    body = body[:pn_at] + sh + '\n      ' + body[pn_at:] if pn_at != -1 else body + sh
    first = body.find('</p>') + 4 if body.lstrip().startswith('<p class="wip"') else 0
    body = body[:first] + f'\n      <p class="full">Part of <a href="./">Palestinitis</a>, a book in progress by Herbert Paganini, free to read online.</p>' + body[first:]
    mynav = relink(nav).replace(f'href="{view}.html"', f'href="{view}.html" aria-current="true"')
    if view.startswith('story-'):
        mynav = mynav.replace('href="./#stories"', 'href="./#stories" aria-current="true"')
    pr = [r for r in refs if (view.startswith('ch-') and r.get('ch') == int(view[3:])) or (view.startswith('story-') and r.get('st') == view[6:])]
    d = esc(short(desc))
    page = f'''<!doctype html>
<html lang="en-GB">
<head>
{head_common}<title>{esc(title)} | Palestinitis</title>
<meta name="description" content="{d}">
<meta name="author" content="Herbert Paganini">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Palestinitis">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{IMG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{IMG}">
{fonts}
<style>{css}</style>
<link rel="stylesheet" href="extras.css">
</head>
<body data-page="{view}">
<!-- Generated by tools/build_pages.py from index.html. Edit index.html, not this file. -->
<header class="top">
  <a class="brand" href="./">Palestinitis</a>
  <button class="theme" id="theme" type="button">Dark mode</button>
</header>
<div class="wrap">
  {mynav}
  <main>
    <section class="view" id="v-{view}">{body}</section>
  </main>
  {footer}
</div>
<script type="application/json" id="refs-data">{json.dumps(pr, ensure_ascii=False).replace('</', '<\\/')}</script>
<script type="application/json" id="chron-lite">{json.dumps({k: chron_lite[k] for r in pr for k in r['c'] if k in chron_lite}, ensure_ascii=False)}</script>
<script>{REFJS}</script>
<script src="extras.js"></script>
</body>
</html>
'''
    (ROOT / f'{view}.html').write_text(page, encoding='utf-8')

urls = [BASE] + [f'{BASE}{v}.html' for v, *_ in pages if section(v) is not None]
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
print(f'built {len(urls) - 1} pages + sitemap.xml')
