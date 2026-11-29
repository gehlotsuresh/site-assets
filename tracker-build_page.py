#!/usr/bin/env python3
"""Builds the Tracking AI Law page from final.json. Entries are written into the HTML so the page reads without scripts;
the script at the bottom only filters. Use --preview for the private preview (absolute home link, visible note slots)."""
import json, os, re, sys, collections
from html import escape as h
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, 'final.json')))
preview = '--preview' in sys.argv
home = 'https://sureshgehlot.com/' if preview else '/'
UPDATED = '29 November 2026'

GROUP = {'statute': 'Law', 'rule': 'Law', 'bill': 'Law', 'regulator': 'Government', 'policy': 'Government',
         'case': 'Courts', 'international': 'International', 'lab': 'Labs', 'statement': 'Labs',
         'incident': 'Labs', 'scholarship': 'Scholarship'}
KIND = {'statute': 'Statute', 'rule': 'Rules', 'bill': 'Bill', 'regulator': 'Regulator', 'policy': 'Policy',
        'case': 'Case', 'international': 'International', 'lab': 'Lab policy', 'statement': 'Statement',
        'incident': 'Incident', 'scholarship': 'Scholarship'}
M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def host(u):
    n = urlparse(u).netloc.lower()
    return n[4:] if n.startswith('www.') else n


def when(e):
    y, m, d = e['date'][:4], M[int(e['date'][5:7]) - 1], int(e['date'][8:10])
    p = e.get('date_precision', 'day')
    return y if p == 'year' else f'{m} {y}' if p == 'month' else f'{d} {m} {y}'


ABBR = re.compile(r"(?:\b(?:v|vs|No|Nos|Art|Arts|para|paras|Inc|Ltd|Co|Corp|Dr|Mr|Ms|Mrs|St|Jr|Sr|J|JJ|CJ|Reg|Sec|cl|Cal|Del|Cir|Fed|Rev|Pub|al|approx|est|Dist|Ch|Civ|Comm|Supp|App|Admin|Bros|Hon|Prof|Univ|Vol|pp|p|ed|eds|cf|viz)|\b[A-Za-z])\.$")


def first_sentence(t):
    t = t.strip()
    for m in re.finditer(r"(?<=[.?!])\s+(?=[A-Z\u201c\"'(])", t):
        head = t[:m.start()]
        if len(head) < 60 or ABBR.search(head):
            continue
        return head, t[m.end():]
    return t, ''


def link(u, text):
    return f'<a href="{h(u, quote=True)}" rel="noopener">{h(text)}</a>'


DOCS = json.load(open('/home/claude/docs/meta.json'))
ASSET = 'https://cdn.jsdelivr.net/gh/gehlotsuresh/site-assets@main/'
HOSTED = {k for k, v in DOCS.items() if os.path.exists(f'/home/claude/docs/out/tal-{k}.pdf')}


def docfig(e, pu):
    k = str(e['id'])
    if k not in DOCS:
        return ''
    d = DOCS[k]
    img = f'<img src="{ASSET}tal-{k}.jpg" width="{d["w"]}" height="{d["h"]}" loading="lazy" decoding="async" alt="First page of the document: {h(e["title"], quote=True)}">'
    if k in HOSTED:
        ctl = f'<button class="dv" type="button" data-pdf="{ASSET}tal-{k}.pdf" data-src="{h(pu, quote=True)}" data-t="{h(e["title"], quote=True)}">{img}</button>'
        cap = f'Tap to read \u00b7 {d["pages"]} {"page" if d["pages"] == 1 else "pages"}'
    else:
        ctl = f'<a class="dv" href="{h(pu, quote=True)}" rel="noopener">{img}</a>'
        cap = f'Tap to open at source \u00b7 {d["pages"]} {"page" if d["pages"] == 1 else "pages"}'
    return f'<figure class="doc">{ctl}<figcaption>{cap}</figcaption></figure>'


MONTHS = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER']


def daylabel(e):
    p = e.get('date_precision', 'day')
    if p == 'year':
        return e['date'][:4]
    if p == 'month':
        return M[int(e['date'][5:7]) - 1].upper()
    return f"{int(e['date'][8:10]):02d} {M[int(e['date'][5:7]) - 1].upper()}"


def entry(e, n):
    india = e.get('jurisdiction') == 'India'
    feat = bool(e.get('feature'))
    pu, su = e.get('primary_url', ''), e.get('secondary_url', '')
    url = pu or su
    cls = 'e' + (' in' if india else '') + (' f' if feat else '')
    o = [f'<article class="{cls}" id="e{n}" data-p="{"india" if india else "world"}" data-f="{1 if feat else 0}">']
    o.append(f'<time class="d" datetime="{e["date"]}" title="{when(e)}">{daylabel(e)}</time><div class="b">')
    o.append('<h3>' + (link(url, e['title']) if url else h(e['title'])) + '</h3>')
    kind, jur = KIND.get(e['type'], e['type']), e.get('jurisdiction', '')
    o.append(f'<p class="k">{h(kind if kind == jur else kind + " \u00b7 " + jur)}</p>')
    lead, rest = first_sentence(e.get('summary', ''))
    o.append(f'<p class="s">{h(lead)}</p>')
    o.append(docfig(e, pu))
    if e.get('note'):
        o.append(f'<p class="mine">{h(e["note"])}</p>')
    o.append('<details><summary>More</summary>')
    if rest:
        o.append(f'<p>{h(rest)}</p>')
    if e.get('why_it_matters'):
        o.append(f'<p><b>Why it matters. </b>{h(e["why_it_matters"])}</p>')
    if e.get('status_note'):
        o.append(f'<p><b>Status. </b>{h(e["status_note"])}</p>')
    if e.get('quote'):
        o.append(f'<p>&ldquo;{h(e["quote"])}&rdquo;</p>')
    if e.get('links_to'):
        o.append(f'<p><b>See also. </b>{h("; ".join(e["links_to"]))}</p>')
    s = '<p><b>Source. </b>'
    if pu:
        s += link(pu, host(pu))
    if su:
        s += (' &middot; coverage: ' if pu else 'coverage only: ') + link(su, host(su))
    o.append(s + '</p></details></div></article>')
    return ''.join(o)


# newest first, grouped by month
order = sorted(range(len(E)), key=lambda i: (E[i]['date'], E[i]['title']), reverse=True)
groups = collections.OrderedDict()
for i in order:
    groups.setdefault(E[i]['date'][:7], []).append(entry(E[i], i + 1))
body, seen_years = [], []
for ym, items in groups.items():
    y, m = ym[:4], int(ym[5:7])
    yid = ''
    if y not in seen_years:
        seen_years.append(y)
        yid = f' id="y{y}"'
    body.append(f'<section class="mo" data-y="{y}"{yid}><h2><span class="sq"></span>{MONTHS[m - 1]} {y}</h2><div class="tl">\n' + '\n'.join(items) + '\n</div></section>')
yearnav = ''.join(f'<a href="#y{y}" data-y="{y}">{y}</a>' for y in seen_years)

n, ni = len(E), sum(1 for e in E if e.get('jurisdiction') == 'India')
first, last = min(e['date'] for e in E)[:4], max(e['date'] for e in E)[:4]
ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Tracking AI Law",
                 "alternateName": "India AI Law Tracker",
                 "description": f"A dated timeline of AI law and regulation in India, with the rest of the world for context. {n} sourced entries from {first} to {last}: statutes, rules, court decisions, regulator actions, lab commitments and scholarship.",
                 "url": "https://sureshgehlot.com/india-ai-law-tracker/", "inLanguage": "en", "dateModified": "2026-11-29",
                 "about": ["Artificial intelligence law", "AI regulation in India", "AI governance"], "keywords": "AI law India, AI regulation India, India AI law tracker, AI regulatory tracker, AI law timeline",
                 "author": {"@type": "Person", "name": "Suresh Gehlot", "url": "https://sureshgehlot.com/", "jobTitle": "Lawyer"}}, ensure_ascii=False)

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tracking AI Law: India AI law and regulation tracker</title>
<meta name="description" content="A tracker of AI law and regulation in India, in date order, with the rest of the world for context. __N__ sourced entries from __FIRST__ to __LAST__: statutes, rules, court decisions, regulators, lab commitments and scholarship. By Suresh Gehlot.">
<meta name="author" content="Suresh Gehlot">
<link rel="canonical" href="https://sureshgehlot.com/india-ai-law-tracker/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Suresh Gehlot">
<meta property="og:title" content="Tracking AI Law">
<meta property="og:description" content="A tracker of AI law and regulation in India, in date order, with the rest of the world for context.">
<meta property="og:url" content="https://sureshgehlot.com/india-ai-law-tracker/">
<script type="application/ld+json">__LD__</script>
<script>try{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<style>
  /* A year rail on the left, one date line, newest month first. Serif for reading, mono for dates. India entries carry a filled dot. */
  :root {
    --paper:#ffffff; --ink:#161616; --muted:#72706b; --rule:#e4e2dc;
    --serif:"Source Serif 4", "Iowan Old Style", Charter, Georgia, serif;
    --mono:ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace;
    color-scheme:light;
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) { --paper:#121212; --ink:#e9e7e2; --muted:#96938b; --rule:#2b2b29; color-scheme:dark; }
  }
  :root[data-theme="dark"] { --paper:#121212; --ink:#e9e7e2; --muted:#96938b; --rule:#2b2b29; color-scheme:dark; }
  * { box-sizing:border-box; }
  html { -webkit-text-size-adjust:100%; scroll-behavior:smooth; }
  body { margin:0; background:var(--paper); color:var(--ink); font-family:var(--serif); font-size:1.125rem; line-height:1.6; font-optical-sizing:auto; -webkit-font-smoothing:antialiased; }
  a { color:var(--ink); text-decoration:underline; text-decoration-color:var(--rule); text-decoration-thickness:1px; text-underline-offset:0.22em; }
  a:hover { text-decoration-color:var(--ink); }
  a:focus-visible, button:focus-visible, summary:focus-visible { outline:2px solid var(--ink); outline-offset:3px; border-radius:2px; }
  .wrap { display:grid; grid-template-columns:7rem minmax(0, 48rem); column-gap:3rem; max-width:64rem; margin:0 auto; padding:2.5rem 1.5rem 6rem; }
  .top { grid-column:1 / -1; display:flex; flex-wrap:wrap; align-items:baseline; gap:0.4rem 1.2rem; margin:0 0 3rem; padding-right:2.5rem; }
  .top .home { font-size:0.95rem; color:var(--muted); }
  .top h1 { font-weight:600; font-size:1.15rem; line-height:1.3; margin:0; }
  .sub { flex-basis:100%; margin:0.5rem 0 0; font-size:0.95rem; font-style:italic; color:var(--muted); }
  .sub a { color:var(--muted); }
  .sub a:hover { color:var(--ink); }
  footer .sub { margin:0 0 0.9rem; }
  .pick { margin-left:auto; display:flex; gap:0.2rem; font-family:var(--mono); font-size:0.72rem; letter-spacing:0.12em; text-transform:uppercase; }
  .pick button { font:inherit; letter-spacing:inherit; text-transform:inherit; color:var(--muted); background:none; border:0; border-bottom:1px solid transparent; padding:0.2rem 0.4rem; cursor:pointer; }
  .pick button:hover { color:var(--ink); }
  .pick button[aria-pressed="true"] { color:var(--ink); border-bottom-color:var(--ink); }
  .rail { position:sticky; top:5rem; align-self:start; display:flex; flex-direction:column; gap:0.85rem; font-family:var(--mono); font-size:0.78rem; letter-spacing:0.14em; }
  .rail a { color:var(--muted); text-decoration:none; display:flex; align-items:center; gap:0.6rem; }
  .rail a::before { content:""; width:0.9rem; height:1px; background:var(--rule); transition:width .2s; }
  .rail a:hover, .rail a.on { color:var(--ink); }
  .rail a.on::before { width:1.6rem; background:var(--ink); }
  .mo { scroll-margin-top:1.5rem; }
  .mo[hidden], .e[hidden] { display:none; }
  .mo h2 { display:flex; align-items:center; gap:0.9rem; font-family:var(--mono); font-weight:400; font-size:0.86rem; letter-spacing:0.28em; margin:0; padding:0 0 1.1rem; }
  .mo + .mo h2 { padding-top:2.2rem; }
  .mo h2 .sq { width:0.7rem; height:0.7rem; background:var(--ink); flex:none; margin-left:0.02rem; }
  .tl { border-left:1px solid var(--rule); margin-left:0.35rem; padding-bottom:0.6rem; }
  .e { position:relative; display:grid; grid-template-columns:5.2rem minmax(0,1fr); column-gap:1.4rem; padding:1.1rem 0 1.3rem 1.5rem; scroll-margin-top:1rem; }
  .e::before { content:""; position:absolute; left:-0.34rem; top:1.5rem; width:0.6rem; height:0.6rem; border-radius:50%; background:var(--paper); border:1px solid var(--muted); }
  .e.in::before { background:var(--ink); border-color:var(--ink); }
  .e .d { font-family:var(--mono); font-size:0.74rem; letter-spacing:0.12em; color:var(--muted); padding-top:0.42rem; white-space:nowrap; }
  .e h3 { font-weight:600; font-size:1.22rem; line-height:1.3; margin:0 0 0.2rem; text-wrap:balance; }
  .e h3 a { text-decoration-color:transparent; }
  .e h3 a:hover { text-decoration-color:var(--ink); }
  .e h3 a::after { content:" \2197"; font-size:0.7em; color:var(--muted); }
  .e .k { color:var(--muted); font-size:0.9rem; margin:0 0 0.5rem; }
  .e p { margin:0 0 0.4rem; }
  .e .s { font-size:1rem; line-height:1.55; max-width:38rem; }
  .e.f { padding-top:1.8rem; padding-bottom:2rem; }
  .e.f h3 { font-size:1.75rem; line-height:1.18; letter-spacing:-0.005em; }
  .e.f .s { font-size:1.08rem; }
  .e details { font-size:0.93rem; line-height:1.5; color:var(--muted); max-width:38rem; }
  .e summary { cursor:pointer; width:max-content; list-style:none; font-family:var(--mono); font-size:0.7rem; letter-spacing:0.12em; text-transform:uppercase; }
  .e summary::-webkit-details-marker { display:none; }
  .e summary::after { content:" +"; }
  .e details[open] summary::after { content:" \2212"; }
  .e details p { margin:0.45rem 0 0; overflow-wrap:anywhere; }
  .e details b { font-weight:400; font-style:italic; }
  .mine { margin:0.7rem 0 0.6rem; padding-left:0.9rem; border-left:2px solid var(--ink); max-width:38rem; }
  .doc { margin:1rem 0 0.9rem; max-width:24rem; }
  .doc .dv { display:block; width:100%; padding:0; margin:0; background:#fff; border:1px solid var(--rule); border-radius:3px; cursor:pointer; overflow:hidden; }
  .doc .dv:hover { border-color:var(--muted); }
  .doc img { display:block; width:100%; height:auto; aspect-ratio:auto; max-height:26rem; object-fit:cover; object-position:top; }
  .doc figcaption { font-family:var(--mono); font-size:0.68rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--muted); margin-top:0.5rem; line-height:1.5; }
  #rd { position:fixed; inset:0; z-index:20; background:var(--paper); display:flex; flex-direction:column; }
  #rd[hidden] { display:none; }
  #rd .bar { display:flex; align-items:center; gap:1rem; padding:0.7rem 1rem; border-bottom:1px solid var(--rule); font-family:var(--mono); font-size:0.72rem; letter-spacing:0.1em; text-transform:uppercase; color:var(--muted); }
  #rd .bar .ti { flex:1; min-width:0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-family:var(--serif); font-size:0.95rem; letter-spacing:0; text-transform:none; color:var(--ink); }
  #rd .bar a { color:var(--muted); white-space:nowrap; }
  #rd .bar button { font:inherit; letter-spacing:inherit; text-transform:inherit; color:var(--ink); background:none; border:1px solid var(--rule); border-radius:99px; padding:0.25rem 0.8rem; cursor:pointer; }
  #rd .pgs { flex:1; overflow-y:auto; -webkit-overflow-scrolling:touch; padding:1rem 0.5rem 3rem; background:var(--rule); }
  #rd .pg { display:block; width:min(100%, 52rem); margin:0 auto 0.8rem; background:#fff; }
  #rd .pg canvas { display:block; width:100%; height:auto; }
  #rd .msg { text-align:center; padding:3rem 1rem; color:var(--muted); font-family:var(--serif); }
  .empty { color:var(--muted); padding:2rem 0; }
  footer { margin-top:4rem; padding-top:1.1rem; border-top:1px solid var(--rule); font-size:0.9rem; color:var(--muted); }
  footer p { margin:0 0 0.5rem; max-width:36rem; }
  @media (max-width:52rem) {
    .wrap { grid-template-columns:minmax(0,1fr); padding-top:3.2rem; }
    .top { margin-bottom:1.6rem; padding-right:0; }
    .pick { margin-left:0; width:100%; }
    .rail { position:static; flex-direction:row; flex-wrap:wrap; gap:0.3rem 1rem; margin-bottom:2.2rem; }
    .rail a::before { display:none; }
    .e { grid-template-columns:1fr; padding-left:1.2rem; }
    .e .d { padding:0 0 0.2rem; }
    .e.f h3 { font-size:1.45rem; }
  }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior:auto; } .rail a::before { transition:none; } }
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="home" href="__HOME__">Suresh Gehlot</a>
    <h1>Tracking AI Law</h1>
    <div class="pick" role="group" aria-label="Show">
      <button type="button" data-v="all" aria-pressed="true">All</button>
      <button type="button" data-v="india" aria-pressed="false">India</button>
      <button type="button" data-v="f" aria-pressed="false">Landmarks</button>
    </div>
    <p class="sub"><a href="https://seriouslysuresh.substack.com/subscribe" rel="noopener">Regulatory updates, for as long as humans are still writing them.</a></p>
  </header>
  <nav class="rail" aria-label="Jump to year">__YEARNAV__</nav>
  <main>
__BODY__
    <p class="empty" id="empty" hidden>Nothing to show.</p>
    <footer>
      <p class="sub"><a href="https://seriouslysuresh.substack.com/subscribe" rel="noopener">Regulatory updates, for as long as humans are still writing them.</a></p>
      <p>Corrections: <a href="mailto:sg@sureshgehlot.com?subject=Tracking%20AI%20Law">sg@sureshgehlot.com</a></p>
    </footer>
  </main>
</div>
<div id="rd" hidden role="dialog" aria-modal="true" aria-label="Document reader">
  <div class="bar"><span class="ti" id="rdt"></span><a id="rds" href="#" rel="noopener">Source</a><button type="button" id="rdx">Close</button></div>
  <div class="pgs" id="rdp"></div>
</div>
<script>
(function () {
  var all = [].slice.call(document.querySelectorAll('.e')), mos = [].slice.call(document.querySelectorAll('.mo'));
  var btns = [].slice.call(document.querySelectorAll('.pick button')), links = [].slice.call(document.querySelectorAll('.rail a'));
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.dataset.v, shown = 0;
      btns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      all.forEach(function (a) { var ok = v === 'all' || (v === 'india' && a.dataset.p === 'india') || (v === 'f' && a.dataset.f === '1'); a.hidden = !ok; if (ok) shown++; });
      var years = {};
      mos.forEach(function (m) { var n = m.querySelector('.e:not([hidden])'); m.hidden = !n; if (n) years[m.dataset.y] = 1; });
      links.forEach(function (l) { l.hidden = !years[l.dataset.y]; });
      document.getElementById('empty').hidden = shown > 0;
    });
  });
  links.forEach(function (l) {
    l.addEventListener('click', function (ev) {
      var t = document.querySelector('.mo[data-y="' + l.dataset.y + '"]:not([hidden])');
      if (t) { ev.preventDefault(); t.scrollIntoView(); }
    });
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) links.forEach(function (l) { l.classList.toggle('on', l.dataset.y === en.target.dataset.y); }); });
    }, { rootMargin: '-15% 0px -75% 0px' });
    mos.forEach(function (m) { io.observe(m); });
  }
  // Document reader: loads the PDF library only when a page image is tapped, then draws pages as they scroll into view.
  var rd = document.getElementById('rd'), rdp = document.getElementById('rdp'), lib = null, job = 0, back = null;
  var CDN = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/';
  function getLib() {
    if (!lib) lib = new Promise(function (ok, no) {
      var s = document.createElement('script'); s.src = CDN + 'pdf.min.js';
      s.onload = function () { window.pdfjsLib.GlobalWorkerOptions.workerSrc = CDN + 'pdf.worker.min.js'; ok(window.pdfjsLib); };
      s.onerror = function () { lib = null; no(new Error('load')); };
      document.head.appendChild(s);
    });
    return lib;
  }
  function closeDoc() { job++; rd.hidden = true; rdp.textContent = ''; document.body.style.overflow = ''; if (back) back.focus(); }
  function fail(src) { rdp.textContent = ''; var m = document.createElement('p'); m.className = 'msg'; m.textContent = 'The document could not be shown here. Use the Source link above to open it.'; rdp.appendChild(m); }
  function openDoc(b) {
    var mine = ++job; back = b;
    document.getElementById('rdt').textContent = b.dataset.t; document.getElementById('rds').href = b.dataset.src;
    rdp.textContent = ''; var m = document.createElement('p'); m.className = 'msg'; m.textContent = 'Opening the document.'; rdp.appendChild(m);
    rd.hidden = false; document.body.style.overflow = 'hidden'; document.getElementById('rdx').focus();
    getLib().then(function (pdfjs) { return pdfjs.getDocument(b.dataset.pdf).promise; }).then(function (pdf) {
      if (mine !== job) return;
      rdp.textContent = '';
      return pdf.getPage(1).then(function (p1) {
        var v1 = p1.getViewport({ scale: 1 }), ratio = v1.height / v1.width, boxes = [];
        var io = new IntersectionObserver(function (es) {
          es.forEach(function (en) {
            if (!en.isIntersecting || en.target.dataset.done) return;
            en.target.dataset.done = '1';
            pdf.getPage(+en.target.dataset.n).then(function (pg) {
              if (mine !== job) return;
              var w = Math.min(en.target.clientWidth, 832), dpr = Math.min(window.devicePixelRatio || 1, 2);
              var vp = pg.getViewport({ scale: w * dpr / pg.getViewport({ scale: 1 }).width });
              var c = document.createElement('canvas'); c.width = vp.width; c.height = vp.height;
              en.target.style.aspectRatio = ''; en.target.appendChild(c);
              pg.render({ canvasContext: c.getContext('2d'), viewport: vp });
            });
          });
        }, { root: rdp, rootMargin: '600px 0px' });
        for (var i = 1; i <= pdf.numPages; i++) {
          var d = document.createElement('div'); d.className = 'pg'; d.dataset.n = i; d.style.aspectRatio = '1 / ' + ratio; rdp.appendChild(d); io.observe(d);
        }
      });
    }).catch(function () { if (mine === job) fail(); });
  }
  [].forEach.call(document.querySelectorAll('button.dv'), function (b) { b.addEventListener('click', function () { openDoc(b); }); });
  document.getElementById('rdx').addEventListener('click', closeDoc);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !rd.hidden) closeDoc(); });
})();
</script>
</body>
</html>
"""

page = (PAGE.replace('__BODY__', '\n'.join(body)).replace('__YEARNAV__', yearnav).replace('__N__', str(n))
        .replace('__NI__', str(ni)).replace('__FIRST__', first).replace('__LAST__', last).replace('__HOME__', home)
        .replace('__UPDATED__', UPDATED).replace('__LD__', ld))
dest = os.path.join(HERE, 'out', 'preview' if preview else 'site')
os.makedirs(dest, exist_ok=True)
open(os.path.join(dest, 'index.html'), 'w').write(page)
print('wrote', os.path.join(dest, 'index.html'), len(page), 'bytes;', n, 'entries;', sum(1 for e in E if e.get('feature')), 'landmarks')
