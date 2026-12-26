"""Ana səhifənin RU / EN versiyaları: /ru/index.html və /en/index.html.
index.html-dən (AZ) qurulur: meta mətnlər, <html lang>, canonical, hreflang, <base href="/"> və
JS-in qurduğu blokların tərcümə olunmuş hazır HTML-i (news/home_i18n.json — prerender.py yaradır).
Brauzerdə JS yenə işləyir; Google isə JS-siz də rus / ingilis mətnini görür.

build_news.py hər dəfə çağırır (xəbər bloku yenilənəndə RU/EN ana səhifələr də yenilənir).
SV/PK/CL/TM/RV və ya T lüğəti dəyişəndə: python3 news/prerender.py (həm AZ, həm home_i18n.json yenilənir)."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://showbandgroup.az'

META = {
 'ru': dict(locale='ru_RU',
            title='Showband Group — живая музыка и шоу на свадьбы и мероприятия в Баку',
            desc='Showband Group — живая музыка, DJ, шоумен, звук и свет для свадеб, помолвок, дней рождения и корпоративов. В Баку и за рубежом — выберите дату.',
            ogt='Showband Group — живая музыка и шоу',
            ogd='Живой бэнд и шоу для свадеб, помолвок, дней рождения и корпоративов. Выберите дату.'),
 'en': dict(locale='en_US',
            title='Showband Group — live music and show for weddings and events in Baku',
            desc='Showband Group — live music, DJ, showman, sound and lighting for weddings, engagements, birthdays and corporate events. In Baku and abroad — pick your date.',
            ogt='Showband Group — live music and show',
            ogd='Live band and show for weddings, engagements, birthdays and corporate events. Pick your date.'),
}


def _attr(name, val):
    return val.replace('&', '&amp;').replace('"', '&quot;')


def one(src, lang, data):
    m = META[lang]
    s = src.replace('<html lang="az">', f'<html lang="{lang}" data-lang="{lang}">', 1)
    s = s.replace('<head>\n', '<head>\n<base href="/">\n', 1)
    s = re.sub(r'<title>.*?</title>', f'<title>{m["title"]}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{_attr(0, m["desc"])}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{_attr(0, m["ogt"])}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{_attr(0, m["ogd"])}">', s, count=1)
    s = s.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/{lang}/">', 1)
    s = s.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/{lang}/">', 1)
    s = s.replace('<meta property="og:locale" content="az_AZ">', f'<meta property="og:locale" content="{m["locale"]}">', 1)
    ft = {'ru': ['Свадьба и помолвка', 'Корпоратив', 'День рождения', 'Помолвка', 'DJ', 'Живая музыка', 'Шоумен', 'Инструментальный бэнд'],
          'en': ['Weddings & engagements', 'Corporate', 'Birthday', 'Engagement', 'DJ', 'Live music', 'Showman', 'Instrumental band']}[lang]
    sl = ['toy', 'korporativ', 'ad-gunu', 'nisan', 'dj', 'canli-musiqi', 'showman', 'instrumental-band']
    s = re.sub(r'<div class="pt"><a href="toy/">.*?</div>', lambda _m: '<div class="pt">' + ' · '.join(f'<a href="{lang}/{x}/">{n}</a>' for x, n in zip(sl, ft)) + '</div>', s, count=1)
    s = s.replace('<meta http-equiv="content-language" content="az">', f'<meta http-equiv="content-language" content="{lang}">', 1)
    # JS-in qurduğu bloklar (xidmətlər, paketlər, kliplər, komanda, rəylər, addımlar, forma)
    for k, h in data.get('pre', {}).items():
        a, z = f'<!--pre:{k}-->', f'<!--/pre:{k}-->'
        if a in s and z in s: s = s[:s.index(a) + len(a)] + h + s[s.index(z):]
    # data-i mətnləri (başlıqlar, düymələr, menyu)
    tr = data.get('i', {})
    def di(mm):
        k = mm.group(3)
        return mm.group(1) + tr[k] + mm.group(4) if k in tr else mm.group(0)
    s = re.sub(r'(<(\w+)\b[^>]*?\sdata-i="(\w+)"[^>]*>).*?(</\2>)', di, s, flags=re.S)
    ph = data.get('ph', {})
    def dp(mm):
        tag, k = mm.group(0), mm.group(1)
        return re.sub(r'placeholder="[^"]*"', f'placeholder="{_attr(0, ph[k])}"', tag) if k in ph else tag
    s = re.sub(r'<[^>]*\sdata-ph="(\w+)"[^>]*>', dp, s)
    return s


def build():
    jp = os.path.join(ROOT, 'news', 'home_i18n.json')
    if not os.path.exists(jp): print('home_i18n.json yoxdur — python3 news/prerender.py'); return []
    data = json.load(open(jp, encoding='utf-8'))
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    out = []
    for lang in ('ru', 'en'):
        p = os.path.join(ROOT, lang, 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(one(src, lang, data.get(lang, {})))
        out.append(f'{lang}/')
    return out


if __name__ == '__main__':
    print(build())
