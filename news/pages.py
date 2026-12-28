#!/usr/bin/env python3
"""Showband Group — xidmət səhifələri (SEO): /toy/, /korporativ/, /ad-gunu/, /son-zeng/
build_news.py tərəfindən çağırılır; sitemap-ə də o əlavə edir."""
import json, re
import os
from build_news import head, foot, SITE, CFG, E, w, ROOT
from i18n_site import LANGS, pre, localize
import pages_i18n as I

WA = f'https://wa.me/{CFG["whatsapp"]}?text='


def load_pk():
    """Paketlər — ana səhifədəki var PK=[...] massivindən (yeganə mənbə; qiymət/tərkib orada dəyişir)."""
    import os
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html'), encoding='utf-8').read()
    blk = src[src.index('var PK=['):src.index('];', src.index('var PK=['))]
    out = {}
    for line in blk.splitlines()[1:]:
        m = re.search(r"id:'(\w+)'", line)
        if not m: continue
        q = lambda k: re.search(k + r":\['([^']*)'", line)
        out[m.group(1)] = {'pr': int(re.search(r'pr:(\d+)', line).group(1)), 'from': 'from:1' in line,
                           'n': q('n').group(1), 'dur': q('dur').group(1), 'h': q('h').group(1),
                           'it': re.findall(r"\['([^']*)','[^']*','[^']*'\]", line[line.index('it:'):])}
    return out


PK = load_pk()
# səhifə → paket və paketə əlavə edilə bilən xidmətlər (ana səhifədəki SV xidmətlərindən)
PKMAP = {'toy': (['toydisko', 'mega', 'kino', 'nisan'], ['Səs, işıq və səhnə', 'Dekorasiya və məkan dizaynı', 'Foto, video və Love Story']),
         'korporativ': (['korp', 'band'], ['Dekorasiya və brend dizaynı', 'Foto və video']),
         'ad-gunu': (['adgunu', 'mezun', 'band'], ['Dekorasiya və tematik dizayn', 'Foto və video'])}

PAGES = [
 {'slug': 'toy', 'video': 'toy', 'img': 'img/pk_toy.webp',
  'title': 'Bakıda toy təşkili — canlı musiqi, şou və DJ',
  'desc': 'Bakıda toy və nişan təşkili: canlı band, showman, DJ, ilk rəqs, sürprizlər və final şou. Səs, işıq, dekor, foto-video — hamısı bir komandadan.',
  'h1': 'Bakıda <em>toy təşkili</em> — canlı musiqi və şou',
  'lead': 'Toyunuzun hər anını — gəlin-bəyin girişindən ilk rəqsə və final şouya qədər — bir komanda idarə edir: canlı band, showman, DJ, səs, işıq və dekor.',
  'inc': ['DJ, Live Band və Showman', 'Ssenari və sürprizlər', 'Səs, işıq və dekor', 'Foto və video'],
  'about': [('Canlı band və showman', 'Qonaqlar oturub telefona baxmır: canlı ifa, interaktiv şou və enerjili aparıcılıq bütün gecə zalı ayaqda saxlayır.'),
            ('İlk rəqs və sürprizlər', 'Gəlin-bəyin girişi, ilk rəqs, tort anı və final şou — hər biri əvvəlcədən ssenariyə yazılır və vaxtında baş verir.'),
            ('Səs, işıq və dekor', 'Peşəkar səs sistemləri, işıqlandırma, lazer şouları və zalın konseptə uyğun bəzədilməsi bir komandadan.')],
  'venues': 'Altun Saray, Neapol Saray və Bakının digər şadlıq saraylarında çıxış etmişik.',
  'wa': 'Salam! Toy üçün məlumat almaq istəyirəm.'},
 {'slug': 'korporativ', 'video': 'korp', 'img': 'img/pk_korp.webp',
  'title': 'Bakıda korporativ tədbir təşkili — aparıcı və şou',
  'desc': 'Bakıda korporativ tədbir təşkili: şirkət gecələri, təqdimatlar, Yeni il proqramları — aparıcı, şou, Live Band və ya DJ, səs-işıq, səhnə və brend dekor.',
  'h1': 'Bakıda <em>korporativ tədbir</em> təşkili',
  'lead': 'Şirkət gecələri, təqdimatlar, Yeni il və bayram proqramları: aparıcı, şou, canlı musiqi, səhnə və brend dekor — hamısı bir komandadan.',
  'inc': ['Aparıcı və şou proqramı', 'Live Band və ya DJ', 'Səs, işıq və səhnə', 'Brend dekor', 'Foto və video'],
  'about': [('Aparıcı və proqram', 'Rəsmi hissədən əyləncəyə keçid, mükafatlandırma, interaktiv oyunlar — ssenarini şirkətinizə uyğun hazırlayırıq.'),
            ('Live Band və ya DJ', 'Tədbirin formatına görə canlı ifa, DJ və ya hər ikisi; milli və müasir repertuar.'),
            ('Səhnə və brend', 'Səhnə, işıq, ekranlar və brend rənglərinizdə dekor — tədbir şirkətinizin üslubunda görünür.')],
  'venues': 'Korporativ gecələr, təqdimatlar və bayram tədbirləri təşkil edirik.',
  'wa': 'Salam! Korporativ tədbir üçün məlumat almaq istəyirəm.'},
 {'slug': 'ad-gunu', 'video': 'adgunu', 'img': 'img/pk_mezun.webp',
  'title': 'Bakıda ad günü təşkili — DJ, showman və şou',
  'desc': 'Bakıda ad günü və party təşkili: DJ, showman, oyunlar, lazer və işıq şousu, tematik dekor və foto. Uşaq və böyük ad günləri.',
  'h1': 'Bakıda <em>ad günü</em> və party təşkili',
  'lead': 'Ad gününüzü yadda qalan gecəyə çeviririk: DJ, showman, oyunlar, lazer və işıq şousu, tematik dekor.',
  'inc': ['DJ və Showman', 'Lazer və işıq şousu', 'Tematik dekor', 'Foto'],
  'about': [('DJ və showman', 'Musiqi və aparıcılıq bir yerdə: oyunlar, müsabiqələr və rəqs — qonaqlar bütün gecə iştirak edir.'),
            ('Lazer və işıq şousu', 'Adi zalı bir neçə dəqiqəyə klub atmosferinə çeviririk.'),
            ('Tematik dekor', 'Mövzu, rənglər və detallar ad günü sahibinin zövqünə uyğun hazırlanır.')],
  'venues': 'Neolit və Bakının digər məkanlarında ad günləri keçirmişik.',
  'wa': 'Salam! Ad günü üçün məlumat almaq istəyirəm.'}
]

FAQ = [
 ('Qiymət nə qədərdir?', 'Qiymət tarixdən, məkandan, qonaq sayından və seçdiyiniz proqramdan asılıdır. WhatsApp-a yazın və ya saytda tarix seçin — paketi və dəqiq qiyməti dəqiqləşdirək.'),
 ('Səs, işıq və dekor paketə daxildir?', 'Nişan, ad günü, məzun gecəsi və korporativ paketlərinə peşəkar səs sistemi daxildir. Dekorasiya, foto-video və əlavə işıq ayrıca razılaşdırılır — hamısı bir komandadan, ayrı-ayrı podratçı axtarmağa ehtiyac yoxdur.'),
 ('Tarixi necə bron etmək olar?', 'Saytda «Tarix seç» düyməsi ilə və ya WhatsApp vasitəsilə: tarix, məkan və tədbir növünü yazın, sizinlə əlaqə saxlayaq.'),
]

# Axtarış üçün geniş mətn (SEO) və səhifəyə xas suallar
SEO = {
 'toy': {
  'h2': 'Bakıda toy təşkili necə olur',
  'p': ['Toy təşkili — bir gündə onlarla detalı eyni vaxtda idarə etməkdir: musiqi, aparıcı, səs, işıq, dekor, gəlin-bəyin girişi, ilk rəqs, tort anı və qonaqların əhvalı. Showband Group bütün bunları bir komanda kimi götürür — ayrı-ayrı müğənni, DJ, işıqçı və dekorçu axtarmağa ehtiyac qalmır.',
        'Hazırlıq tarixi seçməkdən başlayır. Sonra məkanla, qonaq sayı ilə və sizin istəklərinizlə tanış olur, toyun ssenarisini yazırıq: hansı anda hansı mahnı səslənəcək, sürprizlər nə vaxt olacaq, milli rəqslər və müasir hissə necə növbələşəcək. Toy günü komandamız tədbirin əvvəlindən sonuna qədər zaldadır və proqramı vaxtında aparır.',
        'Musiqidə canlı band, saksafon, nağara, saz və DJ birləşir — həm milli, həm müasir repertuar. Showman qonaqları oyunlara, fleşmoba və rəqsə qatır. İşıq şousu, lazer, işıqlı eynəklər və fleşmob çubuqları gecənin final hissəsini yadda qalan edir.',
        'Toy üçün paketlər: Toy Disko — 600 AZN (1 saat), Mega Disco Show (band + disko) — 800 AZN, Kino Açılış — 1000 AZN-dən, Nişan paketi — 1500 AZN. Qiymətlər Bakı üçündür; rayonlarda, bayram günlərində və bəzi məkanlarda dəyişə bilər. Xaricdə də — istənilən ölkədə çıxış edirik.'],
  'faq': [('Toy təşkilinə nə qədər əvvəl müraciət etmək lazımdır?', 'Yay və payız mövsümündə həftəsonu tarixlər tez dolur, ona görə 1–3 ay əvvəl yazmağı məsləhət görürük. Boş tarix olarsa, daha qısa müddətdə də hazırlaşırıq.'),
          ('Nişan da təşkil edirsiniz?', 'Bəli. Nişan və toy üçün eyni komanda ilə proqram hazırlayırıq — musiqi, aparıcı, səs-işıq və dekor.')]},
 'korporativ': {
  'h2': 'Bakıda korporativ tədbir təşkili',
  'p': ['Korporativ tədbir şirkətin üzüdür: əməkdaşlar, tərəfdaşlar və qonaqlar tədbirdən sonra brendi necə xatırlayacaqlar — bu, təşkilatdan asılıdır. Showband Group korporativ gecələri, təqdimatları, Yeni il və bayram proqramlarını, şirkətin ildönümlərini və mükafatlandırma mərasimlərini bir komanda ilə təşkil edir.',
        'İş brief ilə başlayır: tədbirin məqsədi, qonaqların sayı, məkan, rəsmi hissənin müddəti və brend tələbləri. Bunun əsasında ssenari hazırlayırıq — rəsmi çıxışlardan əyləncə hissəsinə rahat keçid, interaktiv oyunlar, müsabiqələr və şou nömrələri.',
        'Aparıcı, Live Band və ya DJ, səs sistemi, işıq və lazer şousu, səhnə və brend rənglərində dekor bir komandadan gəlir. Bu, podratçılar arasında koordinasiya problemini aradan qaldırır və tədbir vaxtında, planlı keçir.',
        'Korporativ paket — 2000 AZN-dən, hər şey daxil: hazırlıq, ssenari, aparıcı, tar, müğənni-gitarist, show band, ritm ansamblı, 1 saatlıq diskoteka, səs sistemi və gedişat. Qiymət Bakı üçündür; regionlarda və xaricdə dəyişə bilər.'],
  'faq': [('Yeni il korporativi üçün nə vaxt bron etmək lazımdır?', 'Dekabr tarixləri tez dolur, ona görə 1–2 ay əvvəl yazmağı məsləhət görürük.'),
          ('Tədbiri şirkətin brend rənglərində hazırlaya bilərsiniz?', 'Bəli. Səhnə, işıq, ekranlar və dekor brend rənglərinizə və üslubunuza uyğun hazırlanır.')]},
 'ad-gunu': {
  'h2': 'Bakıda ad günü təşkili',
  'p': ['Ad günü təşkili kiçik detallardan ibarətdir: musiqi, aparıcı, oyunlar, dekor, işıq və foto. Showband Group həm uşaq, həm böyük ad günlərini, eləcə də party və məzun gecələrini bir komanda ilə təşkil edir.',
        'Əvvəlcə ad günü sahibinin zövqünü, qonaq sayını və məkanı öyrənirik, sonra proqramı qururuq: DJ setləri, showman-ın oyunları və müsabiqələri, sürpriz anlar, tort çıxışı və final. Tematik dekor rəngləri və detalları ilə tədbirin üslubunu tamamlayır.',
        'Lazer və işıq şousu adi zalı bir neçə dəqiqəyə klub atmosferinə çevirir. Fotoqraf gecənin ən yaxşı anlarını çəkir ki, ad günü yalnız yaddaşda deyil, şəkillərdə də qalsın.',
        'Ad günü paketi — 1000 AZN (aparıcı, tar, ritm alətləri, Showband, DJ və 1 saatlıq diskoteka), məzun gecəsi və party paketi — 1000 AZN-dən. Qiymətlər Bakı üçündür; rayonlarda, bayram günlərində və bəzi məkanlarda dəyişə bilər.'],
  'faq': [('Uşaq ad günləri də təşkil edirsiniz?', 'Bəli. Uşaq ad günləri üçün yaşa uyğun oyunlar, aparıcı və musiqi ilə ayrıca proqram hazırlayırıq.'),
          ('Ad günü kiçik məkanda da keçirilə bilər?', 'Bəli, məkanın ölçüsünə görə səs və işıq avadanlığını uyğunlaşdırırıq — restoran, kafe və ya digər məkan.')]},
}

# əlavə səhifələr: /dj/, /canli-musiqi/, /showman/, /instrumental-band/, /nisan/
import pages_more as M
PAGES += M.PAGES; SEO.update(M.SEO); PKMAP.update(M.PKMAP)
for _l in ('ru', 'en'):
    I.PAGES[_l].update(M.I18N[_l]); I.SEO[_l].update(M.SEO_I18N[_l]); I.UI[_l]['extra'].update(M.EXTRA[_l]); I.UI[_l]['links'].update(M.LINKS[_l])

CSS = '''<style>
.svx{max-width:1180px;margin:0;padding-top:24px;display:grid;grid-template-columns:minmax(0,1fr) 380px;grid-template-rows:auto 1fr;grid-template-areas:"a v" "b v";column-gap:64px;align-items:start}
.sva{grid-area:a}.svb{grid-area:b}.svv{grid-area:v}
.svx h1{font:900 clamp(34px,4.4vw,58px)/1.04 var(--d);letter-spacing:-.035em;margin:18px 0 18px;text-wrap:balance}
.svx h1 em,.svx h2 em{font-style:normal;color:var(--red2)}
.svx .lead{font-size:20px;line-height:1.6;color:#e2e2e8;margin:0 0 30px;max-width:560px}
.svx h2{font:700 22px/1.3 var(--d);margin:0 0 14px}
.svp .tx{max-width:760px;margin:0}
.svbt{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.svv{position:sticky;top:96px;width:100%;border-radius:24px;overflow:hidden;background:#000;aspect-ratio:9/16;box-shadow:0 30px 80px rgba(227,18,43,.18)}
@media(max-width:900px){.svx{grid-template-columns:1fr;grid-template-areas:"a" "v" "b"}.svv{position:static;width:min(420px,100%);margin:0 auto 30px}.svx .lead{margin-bottom:24px}}
.svv video{width:100%;height:100%;object-fit:cover;display:block}
.inc{list-style:none;padding:0;margin:0 0 10px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.inc li{background:var(--card,#16161c);border:1px solid var(--line,#26262e);border-radius:16px;padding:14px 16px;font-weight:600}
.inc li:before{content:"✓ ";color:var(--red2)}
.pkbs{display:grid;gap:12px;margin-bottom:16px}.pkb{display:block;color:inherit;text-decoration:none;background:var(--card,#16161c);border:1px solid var(--line,#26262e);border-radius:18px;padding:16px 18px;transition:border-color .2s}.pkb:hover{border-color:var(--red2)}.pkb .pkg{color:var(--red2);font-weight:700;font-size:14px}.pkh b s{opacity:.45;font-size:.75em;margin-right:6px}.pkh b small{font-size:.7em}.pkh{display:flex;justify-content:space-between;align-items:baseline;gap:12px}.pkh h3{font:700 19px var(--d);margin:0}.pkh b{color:var(--red2);font:800 19px var(--d);white-space:nowrap}.pkm{margin:4px 0 12px;color:var(--mut,#a9a9b3);font-size:14px}
.pkp a{color:var(--red2)}
.pkp{margin:4px 0 0;color:var(--mut,#a9a9b3);font-size:15px;line-height:1.6}.pkp b{color:var(--fg);font-size:18px}
.faq details{border-bottom:1px solid var(--line,#26262e);padding:14px 0}
.faq summary{cursor:pointer;font-weight:600;color:var(--fg)}
.faq p{margin:10px 0 0}
.svl{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
@media(max-width:600px){.inc{grid-template-columns:1fr}}
</style>'''


def links(rel, cur='', lang='az'):
    names = dict({'toy': 'Toy və nişan', 'korporativ': 'Korporativ', 'ad-gunu': 'Ad günü və party'}, **M.LINKS['az']) if lang == 'az' else I.UI[lang]['links']
    return '<div class="svl">' + ''.join(f'<a class="btn o sm" href="{rel}{s}/">{n}</a>' for s, n in names.items() if s != cur) + '</div>'


def pkblock(pk_id, rel, lang='az'):
    import paketler
    pk0 = next(x for x in paketler.P if x['id'] == pk_id)
    pk = paketler.loc(pk0, lang)
    more = 'Ətraflı →' if lang == 'az' else I.UI[lang]['more']
    return (f'<a class="pkb" href="{rel}paket/{pk["slug"]}/"><div class="pkh"><h3>{E(pk["name"])}</h3><b>{paketler.price_html(pk, lang)}</b></div>'
            f'<p class="pkm">{E(pk["desc"])}</p><span class="pkg">{more}</span></a>')


def page(p0, lang='az'):
    p = p0 if lang == 'az' else dict(p0, **I.PAGES[lang][p0['slug']])
    rel = '../' if lang == 'az' else '../../'
    url = f'{SITE}/{pre(lang)}{p["slug"]}/'
    seo = SEO.get(p['slug'], {}) if lang == 'az' else I.SEO[lang].get(p['slug'], {})
    pk_ids, extra_sv = PKMAP[p['slug']]
    if lang != 'az': extra_sv = I.UI[lang]['extra'][p['slug']]
    faq = seo.get('faq', []) + (FAQ if lang == 'az' else I.FAQ[lang])
    L = dict(pk='Paketlər və qiymətlər', add='Əlavə edilə bilər', pdf='Bütün paketlər — PDF', faq='Tez-tez verilən suallar',
             other='Digər xidmətlər', chip='Showband Group · Bakı', home='Ana səhifə', video='video') if lang == 'az' else I.UI[lang]
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Service', 'name': re.sub('<[^>]+>', '', p['h1']), 'description': p['desc'], 'url': url,
         'areaServed': [{'@type': 'City', 'name': 'Bakı'}, {'@type': 'Country', 'name': 'Azərbaycan'}], 'image': f'{SITE}/{p["img"].replace(".webp", ".jpg")}',
         'provider': {'@type': 'EntertainmentBusiness', 'name': 'Showband Group', 'url': SITE + '/', 'telephone': '+994556118787', 'email': 'info@showbandgroup.az'}},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': L['home'], 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': re.sub('<[^>]+>', '', p['h1']), 'item': url}]}]}
    extra = CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    wa = WA + p['wa'].replace(' ', '%20')
    plain = re.sub('<[^>]+>', '', p['h1'])
    body = ''.join(f'<h2>{E(h)}</h2><p>{E(t)}</p>' for h, t in p['about'])
    hd = head(f'{p["title"]} | Showband Group', p['desc'], url, rel, 'website', extra,
                p['img'].replace('.webp', '.jpg')).replace(f'<a class="on" href="{rel}xeberler/">', f'<a href="{rel}xeberler/">').replace(f'<a href="{rel}#xidmet">', f'<a class="on" href="{rel}#xidmet">')
    return localize(hd + f'''
 <nav class="bc" aria-label="breadcrumb"><a href="{rel}">{L["home"]}</a><span>›</span><em>{E(plain)}</em></nav>
 <article class="svp">
  <div class="svx">
   <div class="sva">
    <span class="chip">{L["chip"]}</span>
    <h1>{p["h1"]}</h1>
    <p class="lead">{E(p["lead"])}</p>
   </div>
   <div class="svv"><video controls playsinline preload="none" poster="{rel}video/ev_{p["video"]}{"_hd" if os.path.exists(os.path.join(ROOT, "video", "ev_" + p["video"] + "_hd.jpg")) else ""}.jpg" src="{rel}video/ev_{p["video"]}.mp4" aria-label="{E(plain)} — {L["video"]}"></video></div>
   <div class="svb">
    <h2>{L["pk"]}</h2>
    <div class="pkbs">{"".join(pkblock(i, rel, lang) for i in pk_ids)}</div>
    <p class="pkp"><span>{L["add"]}: {E(", ".join(extra_sv))}</span> · <a href="{rel}files/Showband_Paketler_2026.pdf" target="_blank" rel="noopener">{L["pdf"]}</a></p>
    <div class="svbt"><a class="btn" href="{rel}#bron">Tarix seç</a><a class="btn o" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></div>
   </div>
  </div>
  <div class="tx">
   {body}
   <p>{E(p["venues"])}</p>
   {(f'<h2>{E(seo["h2"])}</h2>' + "".join(f"<p>{E(x)}</p>" for x in seo["p"])) if seo else ""}
   <h2>{L["faq"]}</h2>
   <div class="faq">{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq)}</div>
   <h2>{L["other"]}</h2>
   {links(rel, p["slug"], lang)}
  </div>
 </article>
 <aside class="cta">
  <div><span class="k">Showband Group</span><h2>Tarixinizi <em>bron</em> edin</h2><p>Tarix, məkan və tədbir növünü yazın — paketi və qiyməti dəqiqləşdirək.</p></div>
  <div class="cb"><a class="btn" href="{rel}#bron">Tarix seç</a><a class="btn o" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></div>
 </aside>
''' + foot(rel), lang, rel, f'{p["slug"]}/')


def build():
    for lang in LANGS:
        for p in PAGES: w(f'{pre(lang)}{p["slug"]}/index.html', page(p, lang))
    import paketler; paketler.build()
    return [p['slug'] for p in PAGES]
