#!/usr/bin/env python3
"""Showband Group — xəbər səhifələrinin generatoru.
news/posts.json -> xeberler/index.html, xeberler/<slug>/index.html, sitemap.xml, robots.txt, xeberler/rss.xml
İşə salma (sayt qovluğundan): python3 news/build_news.py
"""
import json, os, html, re, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'news', 'config.json'), encoding='utf-8'))
POSTS = json.load(open(os.path.join(ROOT, 'news', 'posts.json'), encoding='utf-8'))
POSTS.sort(key=lambda p: p['date'], reverse=True)
SITE = CFG['site_url'].rstrip('/')
E = lambda s: html.escape(str(s), quote=True)
AY = ['yanvar','fevral','mart','aprel','may','iyun','iyul','avqust','sentyabr','oktyabr','noyabr','dekabr']

AYL = {'az': AY, 'ru': ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'],
       'en': ['January','February','March','April','May','June','July','August','September','October','November','December']}

def fdate(d, lang='az'):
    d = dt.date.fromisoformat(d)
    return f'{d.day} {AYL[lang][d.month-1]} {d.year}' if lang != 'en' else f'{d.day} {AYL["en"][d.month-1]} {d.year}'

# Xəbərlərin RU / EN versiyası: posts.json-da p['i18n'][lang] = {title, description, lead, body, tags}
# (köhnələri əl ilə tərcümə olunub, yeniləri publish.py-də avtomatik). Tərcümə yoxdursa — AZ mətn göstərilir.
CATN = {'Konsert': ('Концерт', 'Concert'), 'Toy və nişan': ('Свадьбы', 'Weddings'), 'Yeni mahnı': ('Новая песня', 'New song'),
        'Şou-biznes': ('Шоу-бизнес', 'Showbiz'), 'Showband': ('Showband', 'Showband'), 'Avroviziya': ('Евровидение', 'Eurovision'),
        'Yeni klip': ('Новый клип', 'New video'), 'Artist': ('Артисты', 'Artists'), 'Festival': ('Фестиваль', 'Festival')}
NT = {
 'az': dict(home='Ana səhifə', news='Xəbərlər', read='dəq oxu', mn='dəq', views='baxış', src='Mənbə', badge='SHOWBAND GROUP · XƏBƏR',
            cta_h='Tədbiriniz üçün <em>canlı musiqi</em>?', cta_p='Toy, nişan, ad günü və korporativ tədbirlər — band, showman, DJ, səs-işıq bir komandada.',
            cta_b='Tarixi seç', more='Digər xəbərlər', wa='Salam! Tədbir üçün məlumat almaq istəyirəm.',
            l_title='Musiqi xəbərləri — yeni mahnılar, kliplər, artistlər | Showband Group',
            l_desc='Azərbaycan və dünya musiqisindən son xəbərlər: yeni mahnılar, kliplər, konsertlər və artistlər. Showband Group xəbər lenti.',
            l_k='Xəbər lenti', l_h='Musiqi <em>xəbərləri</em>', l_p='Yeni mahnılar, kliplər, konsertlər və artistlər haqqında ən son xəbərlər.',
            all='Hamısı', empty='Bu bölmədə hələ xəbər yoxdur.', l_name='Musiqi xəbərləri — Showband Group'),
 'ru': dict(home='Главная', news='Новости', read='мин чтения', mn='мин', views='просмотров', src='Источник', badge='SHOWBAND GROUP · НОВОСТИ',
            cta_h='Нужна <em>живая музыка</em> на мероприятие?', cta_p='Свадьбы, помолвки, дни рождения и корпоративы — бэнд, шоумен, DJ, звук и свет в одной команде.',
            cta_b='Выбрать дату', more='Другие новости', wa='Здравствуйте! Хочу узнать о мероприятии.',
            l_title='Новости музыки — новые песни, клипы, артисты | Showband Group',
            l_desc='Последние новости азербайджанской и мировой музыки: новые песни, клипы, концерты и артисты. Лента новостей Showband Group.',
            l_k='Лента новостей', l_h='Новости <em>музыки</em>', l_p='Самые свежие новости о новых песнях, клипах, концертах и артистах.',
            all='Все', empty='В этом разделе пока нет новостей.', l_name='Новости музыки — Showband Group'),
 'en': dict(home='Home', news='News', read='min read', mn='min', views='views', src='Source', badge='SHOWBAND GROUP · NEWS',
            cta_h='Need <em>live music</em> for your event?', cta_p='Weddings, engagements, birthdays and corporate events — band, showman, DJ, sound and light in one team.',
            cta_b='Pick a date', more='More news', wa='Hello! I would like to know more about an event.',
            l_title='Music news — new songs, videos, artists | Showband Group',
            l_desc='The latest news from Azerbaijani and world music: new songs, videos, concerts and artists. Showband Group news feed.',
            l_k='News feed', l_h='Music <em>news</em>', l_p='The latest news about new songs, music videos, concerts and artists.',
            all='All', empty='No news in this section yet.', l_name='Music news — Showband Group'),
}

def catname(c, lang):
    return c if lang == 'az' else CATN.get(c, (c, c))[0 if lang == 'ru' else 1]

def tp(p, lang):
    """Xəbərin həmin dildə versiyası."""
    if lang == 'az': return p
    q = dict(p, **(p.get('i18n') or {}).get(lang, {}))
    q['category'] = catname(p['category'], lang)
    return q

def mins(p):
    words = len((p['lead'] + ' ' + ' '.join(b.get('p', '') for b in p['body'])).split())
    return max(1, round(words / 180))

# hər kateqoriyaya öz rəngi
GR = ['linear-gradient(135deg,#e3122b,#4a0711)', 'linear-gradient(135deg,#2b3a8f,#0b0b1e)',
      'linear-gradient(135deg,#8a2be2,#26073f)', 'linear-gradient(135deg,#d9480f,#3b0d02)',
      'linear-gradient(135deg,#0f9d8a,#04231f)']
CATS = []
for p in POSTS:
    if p['category'] not in CATS: CATS.append(p['category'])
def cidx(cat): return sum(map(ord, cat)) % len(GR)  # sabit rəng: kateqoriya adından
def grad(cat): return GR[cidx(cat)]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;900&family=Montserrat:wght@400;500;600;700&display=swap">'
ICON = '<link rel="icon" type="image/png" sizes="192x192" href="/img/icon-192.png?v=3"><link rel="icon" type="image/png" sizes="96x96" href="/img/favicon-96.png?v=3"><link rel="icon" type="image/png" sizes="48x48" href="/img/favicon-48.png?v=2"><link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=2"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=3">'

def head(title, desc, url, rel, og_type='website', extra='', og_img='img/og.jpg'):
    return f'''<!doctype html>
<html lang="az">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
{GA}
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="az" href="{url}">
<meta http-equiv="content-language" content="az">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:site_name" content="{E(CFG['site_name'])}">
<meta property="og:locale" content="az_AZ">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Showband Group — Musiqi xəbərləri" href="{SITE}/xeberler/rss.xml">
{ICON}
{FONTS}
<link rel="stylesheet" href="{rel}xeberler/news.css">
{extra}
</head>
<body>
<div class="w">
 <header class="nav">
  <a class="logo" href="{rel}" aria-label="Showband Group"><img src="{rel}img/logo.png" alt="Showband Group" width="900" height="258"></a>
  <nav><a href="{rel}#xidmet">Xidmətlər</a><a href="{rel}#paket">Paketlər</a><a href="{rel}#video">Videolar</a><a href="{rel}#komanda">Komanda</a><a href="{rel}#rey">Rəylər</a><a class="on" href="{rel}xeberler/">Xəbərlər</a><a href="{rel}#elaqe">Əlaqə</a></nav>
  <div class="nr"><a class="btn sm" href="{rel}#bron">Tarix seç</a><button class="burger" id="burger" aria-label="Menyu" aria-expanded="false"><i></i><i></i><i></i></button></div>
 </header>
 <div class="mnav" id="mnav" hidden><a href="{rel}#xidmet">Xidmətlər</a><a href="{rel}#paket">Paketlər</a><a href="{rel}#video">Videolar</a><a href="{rel}#komanda">Komanda</a><a href="{rel}#rey">Rəylər</a><a href="{rel}xeberler/">Xəbərlər</a><a href="{rel}#elaqe">Əlaqə</a><a class="btn" href="{rel}#bron">Tarix seç</a></div>
 <script>(function(){{var b=document.getElementById('burger'),m=document.getElementById('mnav');b.onclick=function(){{var o=m.hidden;m.hidden=!o;b.classList.toggle('x',o);b.setAttribute('aria-expanded',o)}};m.querySelectorAll('a').forEach(function(a){{a.onclick=function(){{m.hidden=true;b.classList.remove('x')}}}})}})();</script>
'''

# 👁 Baxış sayğacı (Cloudflare Worker /v): saylar göstərilir; məqalədə 10 san qalan və ya aşağı sürüşdürən
# real oxucu 1 dəfə sayılır (botlar və fon vərəqləri sayılmır, cihaz başına gündə 1).
VIEWS = '''<script>(function(){var A="https://showband-bot.murad-f6f.workers.dev/v",E=[].slice.call(document.querySelectorAll("[data-views]"));if(!E.length||location.protocol==="file:")return;
var S=E.map(function(e){return e.dataset.views}).filter(function(v,i,a){return a.indexOf(v)===i});
function fmt(n){return n>=1e4?(n/1e3).toFixed(n>=1e5?0:1).replace(".0","")+"K":String(n).replace(/\\B(?=(\\d{3})+$)/g," ")}
fetch(A+"?s="+S.join(",")).then(function(r){return r.json()}).then(function(d){E.forEach(function(e){e.querySelector("b").textContent=fmt(d[e.dataset.views]||0);e.hidden=false})}).catch(function(){});
var h=document.querySelector("[data-hit]");if(!h||navigator.webdriver)return;var k="sbv:"+h.dataset.views,t0=Date.now(),vis=0,last=document.visibilityState==="visible"?t0:0,sent=0;
try{if(Date.now()-(+localStorage.getItem(k)||0)<864e5)return}catch(e){}
function seen(){return vis+(last?Date.now()-last:0)}
document.addEventListener("visibilitychange",function(){if(document.visibilityState==="visible")last=Date.now();else if(last){vis+=Date.now()-last;last=0}});
function go(){if(sent||document.visibilityState!=="visible")return;if(seen()<3000)return;sent=1;
try{localStorage.setItem(k,Date.now())}catch(e){}fetch(A,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({s:h.dataset.views,t:seen()}),keepalive:true}).catch(function(){})}
setInterval(go,1000)})();</script>'''

# Google Analytics 4 (müştərinin hesabı) + düymə klikləri hadisə kimi
GA = r'''<script async src="https://www.googletagmanager.com/gtag/js?id=G-90R0QJ1ZJQ"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-90R0QJ1ZJQ');
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href')||'',n=null;
if(/wa\.me|whatsapp/i.test(h))n='whatsapp_click';else if(/^tel:/.test(h))n='phone_click';else if(/instagram\.com/.test(h))n='instagram_click';else if(/#bron$/.test(h))n='tarix_sec_click';
if(n)gtag('event',n,{link_url:h,link_text:(a.textContent||'').trim().slice(0,60),page_path:location.pathname})},true);</script>
'''

FILEFIX = '<script>if(location.protocol==="file:")document.addEventListener("click",function(e){var a=e.target.closest("a[href]");if(!a)return;var h=a.getAttribute("href");if(/^(https?:|mailto:|tel:|#)/.test(h))return;var p=h.split("#");if(p[0]===""||p[0].slice(-1)==="/"){p[0]+="index.html";e.preventDefault();location.href=p.join("#")}});</script>'

def foot(rel):
    y = dt.date.today().year
    return f'''
 <footer>
  <a class="logo" href="{rel}"><img src="{rel}img/logo.png" alt="Showband Group" width="900" height="258"></a>
  <p>Toy, nişan, ad günü və korporativ tədbirlər üçün canlı musiqi və şou. Bakı.</p>
  <p class="pt"><a href="{rel}toy/">Toy və nişan</a> · <a href="{rel}korporativ/">Korporativ</a> · <a href="{rel}ad-gunu/">Ad günü</a></p>
  <p class="pt"><a href="tel:+994556118787">+994 55 611 87 87</a> · <a href="mailto:info@showbandgroup.az">info@showbandgroup.az</a></p>
  <p class="pt">© {y} Showband Group · <a href="{rel}">Ana səhifə</a> · <a href="{rel}xeberler/">Xəbərlər</a> · <a href="{rel}#bron">Bron</a></p>
 </footer>
</div>
<a class="fab" href="{rel}#bron">Tarix seç</a>
'''+VIEWS+FILEFIX+'''
</body>
</html>
'''

def cover(p, big=False, rel='', lang='az'):
    if p.get('image'):
        return (f'<div class="cv ph{" big" if big else ""}"><img src="{rel}{E(p["image"])}" alt="{E(p["title"])}" loading="lazy">'
                f'<span>{E(p["category"])}</span>' + f'<img class="wm" src="{rel}img/logo.png" alt="Showband Group">' + '</div>')
    return f'<div class="cv{" big" if big else ""}" style="background:{grad(p["category"])}"><span>{E(p["category"])}</span><b>{E(p["title"])}</b><i>{NT[lang]["badge"]}</i></div>'

def card(p, rel, big=False, lang='az'):
    p = tp(p, lang)
    return (f'<a class="nc{" big" if big else ""}" href="{rel}xeberler/{p["slug"]}/" data-cat="{E(p["category"])}">{cover(p, big, rel, lang)}'
            f'<div class="nb"><small>{fdate(p["date"], lang)} · {mins(p)} {NT[lang]["mn"]}</small><h3>{E(p["title"])}</h3><p>{E(p["description"])}</p></div></a>')

def article(p0, lang='az'):
    from i18n_site import pre, localize
    p = tp(p0, lang); T = NT[lang]
    rel = '../../' if lang == 'az' else '../../../'
    url = f'{SITE}/{pre(lang)}xeberler/{p["slug"]}/'
    ld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'NewsArticle', 'headline': p['title'][:110], 'description': p['description'],
             'datePublished': p['date'], 'dateModified': p.get('updated', p['date']),
             'inLanguage': lang, 'mainEntityOfPage': url, 'image': [f'{SITE}/' + p.get('image', 'img/og.jpg')],
             'keywords': ', '.join(p['tags']), 'articleSection': p['category'],
             'author': {'@type': 'Organization', 'name': CFG['site_name'], 'url': SITE + '/'},
             'publisher': {'@type': 'Organization', 'name': CFG['site_name'],
                           'logo': {'@type': 'ImageObject', 'url': f'{SITE}/img/logo.png'}}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': T['home'], 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': T['news'], 'item': f'{SITE}/{pre(lang)}xeberler/'},
                {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url}]}]}
    extra = (f'<meta property="article:published_time" content="{p["date"]}">'
             f'<meta property="article:section" content="{E(p["category"])}">'
             + ''.join(f'<meta property="article:tag" content="{E(t)}">' for t in p['tags'])
             + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    body = ''.join(f'<h2>{E(b["h"])}</h2>' if 'h' in b else f'<p>{E(b["p"])}</p>' for b in p['body'])
    rel_posts = [x for x in POSTS if x['slug'] != p['slug']]
    rel_posts = sorted(rel_posts, key=lambda x: (x['category'] != p0['category'], x['date']), reverse=False)[:3]
    wa = f'https://wa.me/{CFG["whatsapp"]}?text=' + re.sub(' ', '%20', T['wa'])
    t = p['title'] if len(p['title']) > 44 else f'{p["title"]} | Showband Group'  # uzun başlıqda Google quyruğu kəsir
    html_ = head(t, p['description'], url, rel, 'article', extra, p.get('image', 'img/og.jpg')) + f'''
 <nav class="bc" aria-label="breadcrumb"><a href="{rel}">{T["home"]}</a><span>›</span><a href="{rel}xeberler/">{T["news"]}</a><span>›</span><em>{E(p["category"])}</em></nav>
 <article class="art">
  <header class="ah">
   <span class="chip">{E(p["category"])}</span>
   <h1>{E(p["title"])}</h1>
   <div class="meta"><time datetime="{p["date"]}">{fdate(p["date"], lang)}</time><span>{mins(p)} {T["read"]}</span><span class="vw" data-views="{p["slug"]}" data-hit hidden>👁 <b></b> {T["views"]}</span><span>Showband Group</span></div>
  </header>
  {cover(p, True, rel, lang)}
  <div class="tx">
   <p class="lead">{E(p["lead"])}</p>
   {body}
   <ul class="tags">{"".join(f"<li>#{E(t)}</li>" for t in p["tags"])}</ul>
   {(f'<p class="src">{T["src"]}: <a href="{E(p["source"]["url"])}" target="_blank" rel="noopener nofollow">{E(p["source"]["name"])}</a></p>' if p.get("source") else '')}
  </div>
 </article>
 <aside class="cta">
  <div><span class="k">Showband Group</span><h2>{T["cta_h"]}</h2><p>{T["cta_p"]}</p></div>
  <div class="cb"><a class="btn" href="{rel}#bron">{T["cta_b"]}</a><a class="btn o" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></div>
 </aside>
 <section class="more"><h2>{T["more"]}</h2><div class="ng">{"".join(card(x, rel, False, lang) for x in rel_posts)}</div></section>
''' + foot(rel)
    if not own(p0): html_ = html_.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"', 1)
    return localize(html_, lang, rel, f'xeberler/{p["slug"]}/')

def listing(lang='az'):
    from i18n_site import pre, localize
    T = NT[lang]
    rel = '../' if lang == 'az' else '../../'
    url = f'{SITE}/{pre(lang)}xeberler/'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': T['l_name'],
          'url': url, 'inLanguage': lang,
          'mainEntity': {'@type': 'ItemList', 'itemListElement': [
              {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/{pre(lang)}xeberler/{p["slug"]}/'} for i, p in enumerate(POSTS[:30])]}}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    chips = f'<button class="on" data-f="">{T["all"]}</button>' + ''.join(f'<button data-f="{E(catname(c, lang))}">{E(catname(c, lang))}</button>' for c in CATS)
    first, rest = (POSTS[0], POSTS[1:]) if POSTS else (None, [])
    html_ = head(T['l_title'], T['l_desc'], url, rel, 'website', extra) + f'''
 <section class="lh">
  <span class="k">{T["l_k"]}</span>
  <h1>{T["l_h"]}</h1>
  <p>{T["l_p"]}</p>
  <div class="chips" id="chips">{chips}</div>
 </section>
 <section class="ng" id="ng">{(card(first, rel, False, lang) if first else '')}{"".join(card(p, rel, False, lang) for p in rest)}</section>
 <p class="empty" id="empty" hidden>{T["empty"]}</p>
<script>
(function(){{var b=document.querySelectorAll('#chips button'),c=document.querySelectorAll('#ng .nc'),e=document.getElementById('empty');
b.forEach(function(x){{x.onclick=function(){{b.forEach(function(y){{y.classList.toggle('on',y===x)}});var f=x.dataset.f,n=0;
c.forEach(function(k){{var s=!f||k.dataset.cat===f;k.hidden=!s;if(s)n++}});e.hidden=n>0}}}})}})();
</script>
''' + foot(rel)
    return localize(html_, lang, rel, 'xeberler/')

def own(p):
    """Öz xəbərimiz (Showband tədbirləri)? Başqa saytdan götürülən xəbərlər Google-da indekslənmir (noindex, sitemap-da yoxdur) —
    Instagram/TikTok üçün paylaşılmağa davam edir."""
    return not p.get('source') or p['source'].get('name') == 'Showband Group'

def rss():
    items = ''.join(f'''<item><title>{E(p["title"])}</title><link>{SITE}/xeberler/{p["slug"]}/</link><guid>{SITE}/xeberler/{p["slug"]}/</guid><pubDate>{dt.datetime.fromisoformat(p["date"]).strftime("%a, %d %b %Y 09:00:00 +0400")}</pubDate><description>{E(p["description"])}</description><category>{E(p["category"])}</category></item>''' for p in [q for q in POSTS if own(q)][:30])
    return f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Showband Group — Musiqi xəbərləri</title><link>{SITE}/xeberler/</link><description>Musiqi xəbərləri</description><language>az</language>{items}</channel></rss>'

def sitemap():
    today = dt.date.today().isoformat()
    urls = [(SITE + '/', today, '1.0'), (SITE + '/ru/', today, '0.9'), (SITE + '/en/', today, '0.9')] + [(f'{SITE}/{l}xeberler/', POSTS[0]['date'] if POSTS else today, '0.8') for l in ('', 'ru/', 'en/')]
    urls += [(f'{SITE}/{l}{s}/', today, '0.9' if not l else '0.8') for l in ('', 'ru/', 'en/') for s in [x['slug'] for x in __import__('pages').PAGES]]  # xidmət səhifələri (pages.py, az/ru/en)
    try:
        import paketler; urls += [(f'{SITE}/{paketler.pre(l)}paket/{p["slug"]}/', today, '0.8' if l == 'az' else '0.7') for l in paketler.LANGS for p in paketler.P]  # paket səhifələri (az/ru/en)
    except Exception as e: print('paketler:', e)
    try:
        import videos; urls += [(f'{SITE}/{s}/', today, '0.7') for s in videos.build()]  # video səhifələri (videos.py)
    except Exception as e: print('videos:', e)
    urls += [(f'{SITE}/{l}xeberler/{p["slug"]}/', p.get('updated', p['date']), '0.6') for l in ('', 'ru/', 'en/') for p in POSTS if own(p)]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f' <url><loc>{u}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>\n' for u, d, pr in urls) + '</urlset>\n'

def w(path, txt):
    path = os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(txt)

def home_block():
    """Ana səhifədəki <!--NEWS--> blokunu son 3 xəbərlə doldurur."""
    path = os.path.join(ROOT, 'index.html')
    s = open(path, encoding='utf-8').read()
    a, b = '<!--NEWS-->', '<!--/NEWS-->'
    if a not in s or b not in s: print('index.html: NEWS marker tapılmadı'); return
    def one(p0, lang):
        p = tp(p0, lang); pre = '' if lang == 'az' else lang + '/'
        return (f'<a class="nwc" href="{pre}xeberler/{p["slug"]}/">' + (f'<div class="cv ph"><img src="{E(p["image"])}" alt="{E(p["title"])}" loading="lazy"><span>{E(p["category"])}</span></div>' if p.get('image') else f'<div class="cv" style="background:{grad(p["category"])}"><span>{E(p["category"])}</span><b>{E(p["title"])}</b><i>{NT[lang]["badge"]}</i></div>') +
                f'<div class="nb"><small>{fdate(p["date"], lang)}</small><h3>{E(p["title"])}</h3></div></a>')
    # hər dil üçün ayrıca qrup; görünən qrup <html lang> ilə seçilir (ana səhifənin apply() funksiyası lang-ı dəyişir)
    cards = ('<style>.nwl{display:contents}html[lang=az] .nwl:not([data-l=az]),html[lang=ru] .nwl:not([data-l=ru]),html[lang=en] .nwl:not([data-l=en]){display:none}</style>'
             + ''.join(f'<div class="nwl" data-l="{l}">' + ''.join(one(p, l) for p in POSTS[:3]) + '</div>' for l in ('az', 'ru', 'en')))
    s = s[:s.index(a) + len(a)] + cards + s[s.index(b):]
    va, vb = '<!--VIEWS-->', '<!--/VIEWS-->'
    if va not in s: s = s.replace('</body>', va + vb + '\n</body>', 1)
    s = s[:s.index(va) + len(va)] + VIEWS + s[s.index(vb):]
    open(path, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    import shutil
    slugs = {p['slug'] for p in POSTS}
    for lang, pre in (('az', ''), ('ru', 'ru/'), ('en', 'en/')):
        w(f'{pre}xeberler/index.html', listing(lang))
        for p in POSTS: w(f'{pre}xeberler/{p["slug"]}/index.html', article(p, lang))
        base = os.path.join(ROOT, pre + 'xeberler')  # posts.json-da olmayan köhnə səhifələri sil
        for dname in os.listdir(base):
            dp = os.path.join(base, dname)
            if os.path.isdir(dp) and dname not in slugs:
                try: shutil.rmtree(dp)
                except Exception as e: print('silinmədi:', dname, e)
    w('xeberler/rss.xml', rss()); w('sitemap.xml', sitemap())
    home_block()
    import home_i18n; home_i18n.build()  # /ru/ və /en/ ana səhifələri
    import pages; pages.build()
    import videos; videos.build()
    w('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('ok:', len(POSTS), 'xəbər')
