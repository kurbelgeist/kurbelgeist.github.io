#!/usr/bin/env python3
"""Writes index.html, games/*.html and sitemap.xml from games.json.   python3 build.py"""
import html
import json

G = json.load(open('games.json'))
SITE = 'https://kurbelgeist.github.io'
ITCH = 'https://kurbelgeist.itch.io'
YT = 'https://www.youtube.com/@kurbelgeist'
GH = 'https://github.com/kurbelgeist'
e = html.escape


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
<nav aria-label="Elsewhere"><a href="{ITCH}">All games on itch.io</a><a href="{YT}">Videos on YouTube</a><a href="{GH}">Code on GitHub</a></nav>
<p class="small">Playdate is made by Panic. This is an independent site.</p>
</div></footer>
</body>
</html>
'''


def card(g):
    s = g['slug']
    return f'''<li data-kind="{g['kind']}"><a href="games/{s}.html"><img src="img/{s}.png" alt="" width="630" height="500" loading="lazy">
<h3>{e(g['name'])}</h3><p>{e(g['line'])}</p></a></li>'''


arcade = sum(g['kind'] == 'arcade' for g in G)
desc = f'{len(G)} black-and-white games for the Playdate handheld, each one built around its crank. Arcade games and logic puzzles.'
data = json.dumps([[g['slug'], g['name'], g['crank']] for g in G])
page = head('kurbelgeist: crank games for Playdate', desc, '', 'img/share.png', '')
page += f'''<main>
<section class="hero dark">
<canvas id="paths" aria-hidden="true"></canvas>
<div class="wrap">
<div class="say"><h1>The ghost in the&nbsp;crank</h1>
<p>{len(G)} black-and-white games for Playdate, the little yellow handheld with a crank. In every one of them, the crank does a different job.</p>
<p class="go"><a class="btn" href="{ITCH}">Get the games</a><a class="btn line" href="#games">Look around</a></p></div>
<div class="play">
<div class="console"><div class="lcd"><video id="screen" muted loop playsinline width="400" height="240" poster="clip/{G[0]['slug']}.png" aria-label="Short clip of the game"></video></div>
<div class="pad" aria-hidden="true"><i class="dpad"></i><i class="ab"></i><i class="ab"></i></div></div>
<div class="turn"><div class="crank" id="crank" role="slider" tabindex="0" aria-label="Crank: choose a game" aria-valuemin="1" aria-valuemax="{len(G)}" aria-valuenow="1" aria-valuetext="{e(G[0]['name'])}"><i id="arm"></i></div><b id="hint">Turn me</b></div>
<p class="now"><a id="name" href="games/{G[0]['slug']}.html">{e(G[0]['name'])}</a><span id="job">{e(G[0]['crank'])}</span></p>
</div>
</div>
</section>
<section class="wrap games" id="games">
<div class="row"><h2>Games</h2><div class="pick" role="group" aria-label="Show"><button aria-pressed="true" data-k="all">All {len(G)}</button><button aria-pressed="false" data-k="arcade">Arcade {arcade}</button><button aria-pressed="false" data-k="puzzle">Puzzles {len(G) - arcade}</button></div></div>
<ul class="grid" id="grid">
{chr(10).join(card(g) for g in G)}
</ul>
</section>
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
open('index.html', 'w').write(page + foot(''))

for i, g in enumerate(G):
    s = g['slug']
    p = head(f"{g['name']} for Playdate", g['line'], '../', f'img/{s}.png', f'games/{s}.html')
    vid = f'<a class="btn line" href="https://youtu.be/{g["youtube"]}">Watch the video</a>' if g.get('youtube') else ''
    n, b = G[(i + 1) % len(G)], G[i - 1]
    p += f'''<main class="one">
<section class="dark"><div class="wrap duo"><div class="console"><div class="lcd"><video autoplay muted loop playsinline width="400" height="240" poster="../clip/{s}.png" src="../clip/{s}.mp4" aria-label="Short clip of {e(g['name'])}"></video></div><div class="pad" aria-hidden="true"><i class="dpad"></i><i class="ab"></i><i class="ab"></i></div></div>
<div><h1>{e(g['name'])}</h1><p>{e(g['line'])}</p>
<p class="go"><a class="btn" href="{ITCH}/{s}">Get it on itch.io</a>{vid}</p></div></div><div class="fade up" aria-hidden="true"></div></section>
<section class="wrap duo text"><div><h2>How it plays</h2><p>{e(g['text'])}</p>
<dl><dt>The crank</dt><dd>{e(g['crank'])}</dd><dt>Kind</dt><dd>{'Arcade' if g['kind'] == 'arcade' else 'Logic puzzle'}</dd><dt>Code</dt><dd><a href="{GH}/{g['name']}">github.com/kurbelgeist/{g['name']}</a></dd></dl></div>
<img src="../img/{s}.png" alt="Cover of {e(g['name'])}" width="630" height="500"></section>
<nav class="wrap next" aria-label="More games"><a href="{b['slug']}.html">← {e(b['name'])}</a><a href="../index.html#games">All games</a><a href="{n['slug']}.html">{e(n['name'])} →</a></nav>
</main>
<script>if(matchMedia('(prefers-reduced-motion:reduce)').matches)document.querySelector('video').pause()</script>
'''
    open(f'games/{s}.html', 'w').write(p + foot('../'))

lost = head('Not found: kurbelgeist', 'This page does not exist.', '/', 'img/share.png', '404.html').replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"')
lost += '''<main class="one"><section class="dark"><div class="wrap lost"><h1>Nobody here</h1><p>Not even the ghost. This page does not exist, or it has moved.</p>
<p class="go"><a class="btn" href="/index.html#games">See all games</a></p></div></section></main>
'''
open('404.html', 'w').write(lost + foot('/'))

urls = [''] + [f"games/{g['slug']}.html" for g in G]
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
print(len(G), 'games')
