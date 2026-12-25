#!/usr/bin/env python3
"""Writes index.html, games/*.html, 404.html and sitemap.xml from games.json.

python3 build.py        (from any folder; paths are taken from this file's place)

Stops with a message if a file the pages point at is missing. Removes pages in
games/ whose game is no longer in games.json. A game gets a "Code" link only
if its entry has a "repo" address.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = json.loads((ROOT / 'games.json').read_text(encoding='utf-8'))
SITE = 'https://kurbelgeist.github.io'
ITCH = 'https://kurbelgeist.itch.io'
YT = 'https://www.youtube.com/@kurbelgeist'
GH = 'https://github.com/kurbelgeist'
e = html.escape
KINDS = [('arcade', 'Arcade'), ('puzzle', 'Logic puzzles')]
PRICE = '<p class="price">Free, or pay what you want.</p>'


def check():
    """Every entry complete, every local file the pages use in place; else stop."""
    bad = []
    if not G:
        bad.append('games.json: no games')
    seen = set()
    for i, g in enumerate(G):
        who = g.get('slug') or g.get('name') or f'entry {i + 1}'
        for k in ('slug', 'name', 'kind', 'line', 'text', 'crank'):
            if not g.get(k):
                bad.append(f'games.json: {who}: "{k}" is missing or empty')
        if g.get('kind') and g['kind'] not in dict(KINDS):
            bad.append(f'games.json: {who}: kind "{g["kind"]}" is not one of {", ".join(dict(KINDS))}')
        if g.get('repo') and not g['repo'].startswith('https://'):
            bad.append(f'games.json: {who}: "repo" must be a full https:// address')
        s = g.get('slug')
        if not s:
            continue
        if s in seen:
            bad.append(f'games.json: slug "{s}" is used twice')
        seen.add(s)
        for what, f in (('cover', f'img/{s}.png'), ('poster', f'clip/{s}.png'), ('clip', f'clip/{s}.mp4')):
            if not (ROOT / f).is_file():
                bad.append(f'{g.get("name", s)}: {what} {f} is missing')
    for f in ('style.css', 'site.js', 'img/icon.png', 'img/ghost-s.png', 'img/share.png', 'img/key.png', 'img/fade.png',
              'fonts/Jersey10-Regular.woff2', 'fonts/Atkinson-Regular.woff2', 'fonts/Atkinson-Bold.woff2'):
        if not (ROOT / f).is_file():
            bad.append(f'{f} is missing')
    if bad:
        sys.exit('build.py: nothing written.\n  ' + '\n  '.join(bad))


def write(name, text):
    (ROOT / name).write_text(text, encoding='utf-8')


check()


def head(title, desc, root, img, path):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{img}">
<meta property="og:url" content="{SITE}/{path}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="{root}img/icon.png">
<link rel="preload" href="{root}fonts/Jersey10-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header class="top"><a class="mark" href="{root or './'}"><img src="{root}img/ghost-s.png" alt="" width="42" height="38">kurbelgeist</a>
<nav><a href="{root}index.html#games">Games</a><a href="{ITCH}">itch.io</a><a href="{YT}">YouTube</a><a href="{GH}">GitHub</a></nav></header>
'''


def foot(root):
    return f'''<footer class="dark"><div class="fade" aria-hidden="true"></div><div class="wrap foot">
<p class="big">kurbelgeist</p>
<p>German for the ghost in the crank.<br>Games by <a href="https://kaikunze.de">Kai Kunze</a>.</p>
<nav aria-label="Elsewhere"><a href="{ITCH}">Follow on itch.io</a><a href="{ITCH}">All games on itch.io</a><a href="{YT}">Videos on YouTube</a><a href="{GH}">Code on GitHub</a></nav>
<p class="small">Playdate is made by Panic. This is an independent site.</p>
</div></footer>
</body>
</html>
'''


def card(g):
    s = g['slug']
    return f'''<li data-kind="{g['kind']}"><a href="games/{s}.html"><img src="img/{s}.png" alt="" width="630" height="500" loading="lazy">
<h3>{e(g['name'])}</h3><p>{e(g['line'])}</p></a></li>'''


def shelf(kind, title):
    games = [g for g in G if g['kind'] == kind]
    if not games:
        return ''
    return f'''<div class="row"><h2>{title}</h2></div>
<ul class="grid">
{chr(10).join(card(g) for g in games)}
</ul>
'''


desc = f'{len(G)} black-and-white games for the Playdate handheld, each one built around its crank. Arcade games and logic puzzles.'
data = json.dumps([[g['slug'], g['name'], g['crank']] for g in G])
page = head('kurbelgeist: crank games for Playdate', desc, '', 'img/share.png', '')
page += f'''<main>
<section class="hero dark">
<canvas id="paths" aria-hidden="true"></canvas>
<div class="wrap">
<div class="say"><h1>The ghost in the&nbsp;crank</h1>
<p>{len(G)} black-and-white games for Playdate, the little yellow handheld with a crank. You pedal with it, beat wings with it, swing tents round trees with it.</p>
<p class="go"><a class="btn" href="{ITCH}">Get the games</a><a class="btn line" href="#games">Look around</a></p>
{PRICE}</div>
<div class="play">
<div class="console"><div class="lcd"><video id="screen" muted loop playsinline width="400" height="240" poster="clip/{G[0]['slug']}.png" aria-label="Short clip of the game"></video></div>
<div class="pad" aria-hidden="true"><i class="dpad"></i><i class="ab"></i><i class="ab"></i></div></div>
<div class="turn"><div class="crank" id="crank" role="slider" tabindex="0" aria-label="Crank: choose a game" aria-valuemin="1" aria-valuemax="{len(G)}" aria-valuenow="1" aria-valuetext="{e(G[0]['name'])}"><i id="arm"></i></div><b id="hint">Turn me</b></div>
<p class="now"><a id="name" href="games/{G[0]['slug']}.html">{e(G[0]['name'])}</a><span id="job">{e(G[0]['crank'])}</span></p>
</div>
</div>
</section>
<section class="wrap games" id="games">
{''.join(shelf(k, t) for k, t in KINDS)}</section>
<section class="dark key"><img src="img/key.png" alt="The ghost turns a big crank. Winding paths carry a helicopter, a knight on an eagle, a moon rover and other figures from the games." width="1600" height="534" loading="lazy"></section>
<section class="wrap how">
<h2>Onto your Playdate in three steps</h2>
<ol><li><b>Download</b> Get the game from its itch.io page. It comes as a .pdx.zip file; leave it zipped.</li>
<li><b>Sideload</b> Sign in at <a href="https://play.date/account/sideload/">play.date/account/sideload</a> and drop the file there.</li>
<li><b>Install</b> On the device, open Settings, then Games. Fold out the crank and play.</li></ol>
</section>
</main>
<script>const GAMES={data}</script>
<script src="site.js"></script>
'''
write('index.html', page + foot(''))

for i, g in enumerate(G):
    s = g['slug']
    p = head(f"{g['name']} for Playdate", g['line'], '../', f'img/{s}.png', f'games/{s}.html')
    vid = f'<a class="btn line" href="https://youtu.be/{g["youtube"]}">Watch the video</a>' if g.get('youtube') else ''
    n, b = G[(i + 1) % len(G)], G[i - 1]
    repo = g.get('repo')
    code = f'<dt>Code</dt><dd><a href="{e(repo)}">{e(repo.split("//", 1)[1])}</a></dd>' if repo else ''
    p += f'''<main class="one">
<section class="dark"><div class="wrap duo"><div class="console"><div class="lcd"><video autoplay muted loop playsinline width="400" height="240" poster="../clip/{s}.png" src="../clip/{s}.mp4" aria-label="Short clip of {e(g['name'])}"></video></div><div class="pad" aria-hidden="true"><i class="dpad"></i><i class="ab"></i><i class="ab"></i></div></div>
<div><h1>{e(g['name'])}</h1><p>{e(g['line'])}</p>
<p class="go"><a class="btn" href="{ITCH}/{s}">Get it on itch.io</a>{vid}</p>
{PRICE}</div></div><div class="fade up" aria-hidden="true"></div></section>
<section class="wrap duo text"><div><h2>How it plays</h2><p>{e(g['text'])}</p>
<dl><dt>The crank</dt><dd>{e(g['crank'])}</dd><dt>Kind</dt><dd>{'Arcade' if g['kind'] == 'arcade' else 'Logic puzzle'}</dd>{code}</dl></div>
<img src="../img/{s}.png" alt="Cover of {e(g['name'])}" width="630" height="500"></section>
<nav class="wrap next" aria-label="More games"><a href="{b['slug']}.html">← {e(b['name'])}</a><a href="../index.html#games">All games</a><a href="{n['slug']}.html">{e(n['name'])} →</a></nav>
</main>
<script>if(matchMedia('(prefers-reduced-motion:reduce)').matches)document.querySelector('video').pause()</script>
'''
    write(f'games/{s}.html', p + foot('../'))

lost = head('Not found: kurbelgeist', 'This page does not exist.', '/', 'img/share.png', '404.html').replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"')
lost += '''<main class="one"><section class="dark"><div class="wrap lost"><h1>Nobody here</h1><p>Not even the ghost. This page does not exist, or it has moved.</p>
<p class="go"><a class="btn" href="/index.html#games">See all games</a></p></div></section></main>
'''
write('404.html', lost + foot('/'))

urls = [''] + [f"games/{g['slug']}.html" for g in G]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')

keep = {g['slug'] + '.html' for g in G}
for f in sorted((ROOT / 'games').glob('*.html')):
    if f.name not in keep:
        f.unlink()
        print('removed stale page', f.relative_to(ROOT))
print(len(G), 'games')
