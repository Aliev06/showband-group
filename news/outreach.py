"""Şirkətlərə məktub botu (MDB, Türkiyə, Körfəz).

Hər gün: şirkət tapır (Groq veb-axtarış) → saytından e-poçtu götürür → AI fərdi məktub yazır → dərhal göndərir
(Orxanın istəyi ilə təsdiqsiz) → Telegram «✉️ Məktublar» mövzusuna günün hesabatı.
Göndəriş Brevo ilə info@showbandgroup.az adından; cavablar info@ → showbandtour@gmail.com.

python news/outreach.py daily [N]   — yeni şirkətlər tap və kartları göndər
python news/outreach.py find CITY   — yoxlama: yalnız axtarış, Telegram-sız
Açarlar: GEMINI_API_KEY (+Groq/OpenRouter ehtiyat), BREVO_API_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
"""
import html, json, os, re, ssl, sys, time, hashlib, urllib.request, urllib.parse, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import write  # noqa: E402  (gemini(), secret(), parse_json())

STATE = os.path.join(HERE, 'outreach.json')
SENDER = {'name': 'Showband Group', 'email': 'info@showbandgroup.az'}
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'

# (şəhər, ölkə, dil, axtarış növləri). Prioritet: Azərbaycan → Türkiyə → Dubay → Qazaxıstan → Özbəkistan → digər MDB
AZ = ['toy və tədbir agentliyi', 'tədbir təşkilatı şirkəti', 'şadlıq sarayı', 'restoran banket zalı', 'korporativ tədbir agentliyi',
      'otel konfrans və banket zalı', 'toy planlayıcısı (wedding planner)', 'event agency']
RU = ['ивент-агентство', 'свадебное агентство', 'агентство корпоративных мероприятий']
TR = ['organizasyon şirketi', 'düğün organizasyon firması', 'kurumsal etkinlik ajansı', 'otel düğün ve etkinlik']
EN = ['event management company', 'wedding planner', 'corporate events agency', 'luxury hotel events and weddings']
AZ_T = [('Bakı', 'Azərbaycan', 'az', AZ), ('Gəncə', 'Azərbaycan', 'az', AZ[:4]), ('Sumqayıt', 'Azərbaycan', 'az', AZ[:4]),
        ('Qəbələ', 'Azərbaycan', 'az', AZ[2:6]), ('Şəki', 'Azərbaycan', 'az', AZ[2:6]), ('Lənkəran', 'Azərbaycan', 'az', AZ[:4]),
        ('Quba', 'Azərbaycan', 'az', AZ[2:6]), ('Şamaxı', 'Azərbaycan', 'az', AZ[2:6]), ('Mingəçevir', 'Azərbaycan', 'az', AZ[:4]),
        ('Naftalan', 'Azərbaycan', 'az', AZ[5:6]), ('Xırdalan', 'Azərbaycan', 'az', AZ[:3])]
REST = [('Antalya', 'Türkiye', 'tr', TR), ('Bodrum', 'Türkiye', 'tr', TR), ('İstanbul', 'Türkiye', 'tr', TR), ('İzmir', 'Türkiye', 'tr', TR),
        ('Ankara', 'Türkiye', 'tr', TR), ('Dubai', 'UAE', 'en', EN), ('Abu Dhabi', 'UAE', 'en', EN[:3]),
        ('Алматы', 'Казахстан', 'ru', RU), ('Астана', 'Казахстан', 'ru', RU), ('Шымкент', 'Казахстан', 'ru', RU[:2]),
        ('Ташкент', 'Узбекистан', 'ru', RU), ('Самарканд', 'Узбекистан', 'ru', RU[:2]),
        ('Fethiye', 'Türkiye', 'tr', TR[1:]), ('Bursa', 'Türkiye', 'tr', TR[:3]), ('Doha', 'Qatar', 'en', EN[:3]),
        ('Тбилиси', 'Грузия', 'ru', RU), ('Батуми', 'Грузия', 'ru', RU), ('Москва', 'Россия', 'ru', RU + ['организация азербайджанской свадьбы']),
        ('Санкт-Петербург', 'Россия', 'ru', RU), ('Бишкек', 'Кыргызстан', 'ru', RU), ('Riyadh', 'Saudi Arabia', 'en', EN[:3]),
        ('Казань', 'Россия', 'ru', RU), ('Екатеринбург', 'Россия', 'ru', RU), ('Новосибирск', 'Россия', 'ru', RU)]
_az = [(c, k, l, x) for c, k, l, segs in AZ_T for x in segs]
_rest = [(c, k, l, x) for c, k, l, segs in REST for x in segs]
QUERIES = []   # hər 2 sorğudan biri Azərbaycan
for i_ in range(max(len(_az), len(_rest))):
    if i_ < len(_az): QUERIES.append(_az[i_])
    if i_ < len(_rest): QUERIES.append(_rest[i_])
TARGETS = AZ_T + REST

SKIP_DOMAINS = ('facebook.', 'instagram.', 'vk.com', 'youtube.', 'tiktok.', 'linkedin.', 'wikipedia.', 'yandex.', 'google.',
                '2gis.', 'tripadvisor.', 'yelp.', 'avito.', 'hh.ru', 'zoon.ru', 'profi.ru', 'weddywood', 'bridestory', 'theknot.',
                'dugun.com', 'armut.com', 'bark.com', 'clutch.co')
BAD_MAIL = re.compile(r'\.(png|jpe?g|gif|webp|svg)$|example\.|sentry|wixpress|domain\.|email\.com$|yourmail|@2x', re.I)
MAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')


# ---------- vəziyyət ----------
def load():
    try: return json.load(open(STATE, encoding='utf-8'))
    except Exception: return {'qi': 0, 'cos': {}, 'domains': [], 'prompts': {}}


def save(st): json.dump(st, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def dom(url):
    h = urllib.parse.urlparse(url if '//' in url else 'https://' + url).hostname or ''
    return h.lower().removeprefix('www.')


# ---------- axtarış ----------
def gsearch(prompt):
    """Gemini + Google Search (grounding). JSON rejimi alətlə işləmir — mətndən çıxarırıq."""
    body = json.dumps({'contents': [{'parts': [{'text': prompt}]}], 'tools': [{'google_search': {}}],
                       'generationConfig': {'temperature': 0.2}}).encode()
    last = ''
    for m in ('gemini-flash-latest', 'gemini-3.5-flash-lite', 'gemini-flash-lite-latest'):
        try:
            req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=body,
                                         headers={'x-goog-api-key': write.key(), 'content-type': 'application/json'})
            with urllib.request.urlopen(req, timeout=120) as r:
                parts = json.load(r)['candidates'][0]['content']['parts']
            return write.parse_json(''.join(p.get('text', '') for p in parts))
        except Exception as e:
            last = f'{m}: {e}'; print('  ! gsearch', last)
    raise RuntimeError(last)


def groq_search(prompt):
    """Groq gpt-oss + browser_search — model özü vebdə axtarır (pulsuz limit)."""
    k = write.secret('GROQ_API_KEY')
    if not k: raise RuntimeError('GROQ_API_KEY yoxdur')
    last = ''
    for m in ('openai/gpt-oss-120b', 'openai/gpt-oss-20b'):
        try:
            body = json.dumps({'model': m, 'tools': [{'type': 'browser_search'}], 'temperature': 0.2,
                               'messages': [{'role': 'user', 'content': prompt.replace('Use Google Search.', 'Search the web.')}]}).encode()
            req = urllib.request.Request('https://api.groq.com/openai/v1/chat/completions', data=body,
                                         headers={'authorization': 'Bearer ' + k, 'content-type': 'application/json', 'user-agent': 'showband-bot'})
            with urllib.request.urlopen(req, timeout=240) as r:
                return write.parse_json(json.load(r)['choices'][0]['message']['content'].split('**Sources')[0])
        except Exception as e: last = f'{m}: {e}'
    raise RuntimeError(last)


def _links(t, pat):
    out = []
    for u in re.findall(pat, t):
        u = html.unescape(urllib.parse.unquote(u))
        if u.startswith('http') and not any(x in u for x in SKIP_DOMAINS) and dom(u) and dom(u) not in [dom(x['website']) for x in out]:
            out.append({'name': dom(u), 'website': 'https://' + dom(u)})
    return out


def web(q):
    """Pulsuz veb-axtarış: Bing → Mojeek → Yandex → DuckDuckGo (hansı cavab versə)."""
    eng = [('Bing', 'https://www.bing.com/search?setlang=ru&count=30&q=', r'<h2[^>]*><a[^>]+href="(https?://[^"]+)"'),
           ('Mojeek', 'https://www.mojeek.com/search?q=', r'<a class="ob" href="(https?://[^"]+)"'),
           ('Yandex', 'https://yandex.com/search/?text=', r'<a[^>]+class="[^"]*(?:OrganicTitle|Link)[^"]*"[^>]+href="(https?://[^"]+)"'),
           ('DuckDuckGo', 'https://html.duckduckgo.com/html/?q=', r'uddg=([^&"]+)')]
    for name, base, pat in eng:
        try:
            req = urllib.request.Request(base + urllib.parse.quote(q), headers={'User-Agent': UA, 'Accept-Language': 'ru,en;q=0.8'})
            t = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'ignore')
            r = _links(t, pat)
            print(f'  · {name}: {len(r)}')
            if len(r) >= 3: return r
        except Exception as e: print(f'  ! {name}:', str(e)[:100])
    return []


def ddg(q):
    """Ehtiyat: DuckDuckGo HTML nəticələri (sayt linkləri)."""
    req = urllib.request.Request('https://html.duckduckgo.com/html/?' + urllib.parse.urlencode({'q': q}), headers={'User-Agent': UA})
    t = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'ignore')
    out = []
    for u in re.findall(r'uddg=([^&"]+)', t):
        u = urllib.parse.unquote(u)
        if u.startswith('http') and not any(s in u for s in SKIP_DOMAINS) and dom(u) not in [dom(x['website']) for x in out]:
            out.append({'name': dom(u), 'website': u})
    return out


def companies(city, country, seg, n=10, lang='ru'):
    p = (f'Use Google Search. Find {n} real, currently operating companies of this type: "{seg}" in {city}, {country}. '
         'Only companies with their own official website (not directories, marketplaces or social networks). '
         'Include the public contact email and their Instagram / TikTok username if you find them. '
         'Return ONLY a JSON array: [{"name": "...", "website": "https://...", "email": "...", "instagram": "...", "tiktok": "..."}]')
    for name, call in (('Groq veb-axtarış', lambda: groq_search(p)),
                       ('AI bilik', lambda: write.gemini(p.replace('Use Google Search. ', '') + ' Only companies you are confident exist.', 0.2)),
                       ):
        try:
            res = call()
            if isinstance(res, dict): res = next((v for v in res.values() if isinstance(v, list)), [])
            if res: print(f'  · {name}: {len(res)}'); break
        except Exception as e: print(f'  ! {name}:', str(e)[:160])
    out = []
    for c in res if isinstance(res, list) else []:
        w = (c.get('website') or '').strip()
        if w and not any(s in w for s in SKIP_DOMAINS):
            h = lambda v: (re.search(r'([A-Za-z0-9_.]{2,30})/?$', str(v or '').strip().lstrip('@')) or [None, ''])[1].strip('.')
            out.append({'name': (c.get('name') or dom(w)).strip()[:80], 'website': w if w.startswith('http') else 'https://' + w,
                        'email': (c.get('email') or '').strip().lower(), 'ig': h(c.get('instagram')), 'tt': h(c.get('tiktok'))})
    return out


# ---------- saytdan e-poçt ----------
_ctx = ssl.create_default_context(); _loose = ssl._create_unverified_context()


def fetch(url):
    for ctx in (_ctx, _loose):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ru,en;q=0.8,tr;q=0.7'})
            with urllib.request.urlopen(req, timeout=12, context=ctx) as r:
                if 'html' not in (r.headers.get('content-type') or 'html'): return ''
                return r.read(800_000).decode(r.headers.get_content_charset() or 'utf-8', 'ignore')
        except ssl.SSLError: continue
        except Exception: return ''
    return ''


def emails_of(site):
    home = fetch(site)
    emails_of.wa = []; emails_of.ig = ''; emails_of.tt = ''
    if not home: return [], ''
    pages = [home]
    links = re.findall(r'href=["\']([^"\'#]+)["\']', home)
    cont = [urllib.parse.urljoin(site, l) for l in links
            if re.search(r'contact|kontakt|контакт|iletisim|iletişim|about|o-nas|о-нас|hakkimizda|bize-ulasin', l, re.I)]
    guess = [urllib.parse.urljoin(site, x) for x in ('/contacts', '/contact', '/kontakty', '/iletisim', '/contact-us')]
    for u in list(dict.fromkeys(cont))[:3] or guess[:3]: pages.append(fetch(u))
    d = dom(site); found = []; wa = []
    for t in pages:
        for n in re.findall(r'(?:wa\.me/|api\.whatsapp\.com/send\?phone=|whatsapp://send\?phone=)\+?(\d{9,15})', t) \
                + [re.sub(r'\D', '', x) for x in re.findall(r'href=["\']tel:([+\d\s()-]{9,20})', t)]:
            if 9 <= len(n) <= 15 and n not in wa: wa.append(n)
        t = t.replace('&#64;', '@').replace('[at]', '@').replace('(at)', '@')
        for m in MAIL.findall(t) + re.findall(r'mailto:([^"\'?>\s]+)', t):
            m = urllib.parse.unquote(m).strip('.').lower()
            if MAIL.fullmatch(m) and not BAD_MAIL.search(m) and m not in found: found.append(m)
    rank = lambda m: (0 if m.split('@')[1].removeprefix('www.') == d else 1,
                      next((i for i, p in enumerate(('event', 'info', 'hello', 'contact', 'sales', 'office', 'zakaz', 'order')) if m.startswith(p)), 9))
    title = re.search(r'<title[^>]*>([^<]{2,120})', home, re.I)
    emails_of.wa = wa[:3]
    allt = ' '.join(pages)
    ig = [u for u in re.findall(r'instagram\.com/([A-Za-z0-9_.]{2,30})', allt)
          if u.lower().strip('.') not in ('p', 'reel', 'reels', 'explore', 'stories', 'accounts', 'tv', 'share', 'instagram', 'showband_group')]
    tt = [u for u in re.findall(r'tiktok\.com/@([A-Za-z0-9_.]{2,30})', allt) if u.lower() != 'showband.group']
    emails_of.ig = ig[0].strip('.') if ig else ''
    emails_of.tt = tt[0].strip('.') if tt else ''
    return sorted(found, key=rank), html.unescape(title.group(1).strip()) if title else ''


# ---------- məktub ----------
LANG = {'ru': 'Russian', 'tr': 'Turkish', 'en': 'English', 'az': 'Azerbaijani (Latin script)'}
FACTS = """Showband Group (Baku, Azerbaijan) — a show band led by showman and host Orxan Abbasov.
What we do: live music (saxophone, violin, vocals, drums, national instruments), DJ, showman/host, instrumental band,
interactive quiz and lottery game for guests on their phones via QR, own sound and light. Weddings, engagements,
corporate events, birthdays, openings. We travel abroad for events.
Website: https://showbandgroup.az  ·  Videos: https://showbandgroup.az/videolar/  ·  WhatsApp: +994 55 611 87 87"""


AZ_LOC = {'Bakı': 'Bakıda', 'Gəncə': 'Gəncədə', 'Sumqayıt': 'Sumqayıtda', 'Qəbələ': 'Qəbələdə', 'Şəki': 'Şəkidə', 'Lənkəran': 'Lənkəranda',
          'Quba': 'Qubada', 'Şamaxı': 'Şamaxıda', 'Mingəçevir': 'Mingəçevirdə', 'Naftalan': 'Naftalanda', 'Xırdalan': 'Xırdalanda'}
AZ_KI = {'Bakı': 'Bakıdakı', 'Gəncə': 'Gəncədəki', 'Sumqayıt': 'Sumqayıtdakı', 'Qəbələ': 'Qəbələdəki', 'Şəki': 'Şəkidəki',
         'Lənkəran': 'Lənkərandakı', 'Quba': 'Qubadakı', 'Şamaxı': 'Şamaxıdakı', 'Mingəçevir': 'Mingəçevirdəki',
         'Naftalan': 'Naftalandakı', 'Xırdalan': 'Xırdalandakı'}
AZ_DESC = {'toy və tədbir agentliyi': '{L} toy və tədbirlərin təşkili ilə məşğul olduğunuzu',
           'tədbir təşkilatı şirkəti': '{L} tədbirlərin təşkili ilə məşğul olduğunuzu',
           'şadlıq sarayı': '{K} şadlıq sarayınızda toy və məclislər keçirildiyini',
           'restoran banket zalı': '{K} restoranınızda banket və məclislər keçirildiyini',
           'korporativ tədbir agentliyi': '{L} korporativ tədbirlər təşkil etdiyinizi',
           'otel konfrans və banket zalı': '{K} otelinizdə toy, konfrans və banketlər keçirildiyini',
           'toy planlayıcısı (wedding planner)': '{L} toyların planlaşdırılması ilə məşğul olduğunuzu',
           'event agency': '{L} tədbirlərin təşkili ilə məşğul olduğunuzu'}


def letter_az(c):
    """Azərbaycan üçün hazır, yoxlanmış mətn (AI-siz — qrammatika səhvi olmasın)."""
    loc = AZ_LOC.get(c['city'], c['city'] + '-da')
    desc = AZ_DESC.get(c['seg'], '{L} tədbirlərin təşkili ilə məşğul olduğunuzu').format(L=loc, K=AZ_KI.get(c['city'], loc))
    if c['city'] == 'Bakı':
        offer = ('Sizə əməkdaşlıq təklif edirik: müştəriləriniz canlı musiqi, aparıcı və ya şou proqramı axtardıqda bizi tövsiyə edə '
                 'və ya öz paketinizə daxil edə bilərsiniz. Tərəfdaşlıq şərtlərini birlikdə müzakirə edə bilərik.')
    else:
        offer = (f'Sizə əməkdaşlıq təklif edirik: {loc} keçirdiyiniz toy və tədbirlərə tam komanda ilə — səs və işıq avadanlığı ilə '
                 'birlikdə — Bakıdan gələ bilərik. Tərəfdaşlıq şərtlərini birlikdə müzakirə edə bilərik.')
    body = (f'Salam!\n\nSaytınızla tanış olduq və {desc} gördük.\n\n'
            'Biz Showband Group-uq — Orxan Abbasovun rəhbərlik etdiyi şou qrupu. Toy, nişan, korporativ tədbir və ad günlərində '
            'canlı musiqi (saksofon, skripka, vokal), DJ, aparıcı-şoumen və qonaqlar üçün telefonla interaktiv viktorina və '
            'lotereya təqdim edirik. Səs və işıq avadanlığımız özümüzdədir.\n\n'
            f'{offer}\n\n'
            'Çıxışlarımız: https://showbandgroup.az/videolar/\nSayt: https://showbandgroup.az\n\n'
            'Təqdimatımızı və 2027-ci il üçün şərtlərimizi göndərək?\n\n'
            'Əgər bu sizin üçün aktual deyilsə, sadəcə «yox» yazın — bir daha narahat etməyəcəyik.\n\n'
            'Hörmətlə,\nOrxan Abbasov\nShowband Group · +994 55 611 87 87 (WhatsApp) · showbandgroup.az')
    return 'Əməkdaşlıq təklifi — Showband Group (canlı musiqi və şou)', body


def letter(c, note=''):
    if c['lang'] == 'az' and not note: return letter_az(c)
    if c['lang'] == 'az' and c['city'] == 'Bakı':
        offer = ('partnership in Baku — when their clients need live music, a host or a show, they can recommend us or include us in '
                 'their package; we are local and work with partners on good terms. Do NOT say we travel abroad.')
    elif c['lang'] == 'az':
        offer = (f"partnership — we can come from Baku to {c['city']} with the full team, sound and light; they can include our show "
                 'in their weddings and events. Do NOT mention travelling abroad.')
    else:
        offer = f"partnership — they can include our show in their events in {c['city']}; we come with the full team."
    p = f"""Write a short cold email from Showband Group to the company below, in {LANG[c['lang']]}.
Company: {c['name']} — {c.get('title') or ''} — {c['website']} — {c['city']}, {c['country']} (type: {c['seg']}).
About us (use ONLY these facts, invent nothing — no numbers, awards, prices, client names):
{FACTS}
Rules: 70–100 words in the body (excluding signature), natural human tone, not salesy, no emojis, no bullet lists.
Do NOT claim we follow or admire their work, do NOT call us a "cover band", no flattery. One plain sentence about what they do
(from their type/name). Mention only 3–4 of our services, not the whole list. Perfect grammar and spelling. Offer: {offer}
End with one easy question (e.g. may we send our presentation and 2027 terms?). Put both links in the text.
Last line: if this is not relevant, they can just reply "no" and we will not write again.
Signature: Orxan Abbasov · Showband Group · +994 55 611 87 87 (WhatsApp) · showbandgroup.az
{('Extra instruction from Orxan: ' + note) if note else ''}
Return JSON: {{"subject": "...", "body": "..."}} (body with \\n line breaks)."""
    for _ in range(2):
        j = None
        for m in ('openai/gpt-oss-120b', 'openai/gpt-oss-20b'):
            try: j = write._openai('https://api.groq.com/openai/v1/chat/completions', write.secret('GROQ_API_KEY'), m, p, 0.5); break
            except Exception as e: print('   ! Groq məktub', m, str(e)[:80]); time.sleep(8)
        if j is None: j = write.gemini(p, 0.5)
        b = j['body'].strip()
        if len(' '.join(b.splitlines()[:-2]).split()) <= 130: break
        p += '\nYour previous draft was too long — make it shorter.'
    return j['subject'].strip()[:120], b


def to_html(body):
    t = html.escape(body)
    t = re.sub(r'(https?://[^\s<]+)', r'<a href="\1">\1</a>', t)
    return '<div style="font-family:Arial,sans-serif;font-size:14px;line-height:1.55;color:#222">' + t.replace('\n', '<br>') + '</div>'


def brevo_send(c):
    k = write.secret('BREVO_API_KEY')
    if not k: raise RuntimeError('BREVO_API_KEY yoxdur')
    body = json.dumps({'sender': SENDER, 'replyTo': SENDER, 'to': [{'email': c['email'], 'name': c['name'][:60]}],
                       'bcc': [{'email': 'showbandtour@gmail.com'}],   # gizli surət — Gmail-də «Göndərilən məktublar»
                       'subject': c['subject'], 'textContent': c['body'], 'htmlContent': to_html(c['body']),
                       'tags': ['outreach', c['country']]}).encode()
    req = urllib.request.Request('https://api.brevo.com/v3/smtp/email', data=body,
                                 headers={'api-key': k, 'content-type': 'application/json', 'accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r).get('messageId', '')


# ---------- Telegram ----------
def tg(): import tg as t; return t


def card_text(c):
    return (f'✉️ <b>{html.escape(c["name"])}</b> · {html.escape(c["city"])}, {html.escape(c["country"])}\n'
            f'🌐 {html.escape(c["website"])}\n📧 <code>{html.escape(c["email"])}</code>\n\n'
            f'<b>Mövzu:</b> {html.escape(c["subject"])}\n\n{html.escape(c["body"])}')[:4000]


def kb(cid):
    return {'inline_keyboard': [[{'text': '✅ Göndər', 'callback_data': f'ob:s:{cid}'}, {'text': '✏️ Dəyiş', 'callback_data': f'ob:e:{cid}'},
                                 {'text': '⏭ Keç', 'callback_data': f'ob:x:{cid}'}]]}


def post_card(st, cid):
    c = st['cos'][cid]
    m = tg().api('sendMessage', {'chat_id': tg().env('TELEGRAM_CHAT_ID'), 'parse_mode': 'HTML', 'disable_web_page_preview': True,
                                 'text': card_text(c), 'reply_markup': kb(cid)})
    c['msg'] = m['message_id']


def dm_text(c):
    """İnstagram/TikTok direkt üçün qısa, hazır mətn (AI-siz)."""
    if c['lang'] == 'az':
        off = ('Müştəriləriniz üçün əməkdaşlıq etmək istərdik.' if c['city'] == 'Bakı'
               else f"{AZ_LOC.get(c['city'], c['city'])} keçirdiyiniz tədbirlərə Bakıdan tam komanda ilə gələ bilərik.")
        return ('Salam! Biz Showband Group-uq (Orxan Abbasov) — toy və tədbirlər üçün canlı musiqi, DJ, aparıcı-şoumen və '
                f'qonaqlar üçün interaktiv oyun. {off} Videolarımız: showbandgroup.az/videolar — təqdimatımızı göndərək?')
    if c['lang'] == 'tr':
        return ("Merhaba! Biz Bakü'den Showband Group'uz (şovmen Orxan Abbasov): canlı müzik, DJ, sunucu ve misafirler için "
                'interaktif oyun. Etkinliklerinizde iş birliği yapmak isteriz — tüm ekibimizle gelebiliriz. '
                'Videolarımız: showbandgroup.az/videolar — sunumumuzu gönderebilir miyiz?')
    if c['lang'] == 'ru':
        return ('Здравствуйте! Мы Showband Group из Баку (шоумен Орхан Аббасов): живая музыка, DJ, ведущий и интерактивная игра '
                'для гостей. Хотим предложить партнёрство — можем приехать на ваши мероприятия полным составом. '
                'Видео: showbandgroup.az/videolar — можно отправить вам презентацию?')
    return ('Hello! We are Showband Group from Baku (showman Orxan Abbasov): live music, DJ, host and an interactive game for guests. '
            "We'd love to partner on your events — we travel with the full team. Videos: showbandgroup.az/videolar — may we send our presentation?")


def add_dm(st, c):
    q = st.setdefault('dm', [])
    d = dom(c['website'])
    # bir şirkət = bir kanal: artıq e-poçt göndərilibsə və ya direkt siyahısında varsa, əlavə etmirik
    if any(dom(x.get('website', '')) == d for x in st.get('cos', {}).values()): return
    if any(dom(x.get('website', '')) == d or (c['ig'] and x.get('ig') == c['ig']) or (c['tt'] and x.get('tt') == c['tt']) for x in q): return
    c.update({'text': dm_text(c), 'status': 'new', 'at': dt.date.today().isoformat()}); q.append(c)
    dm_today.append(c)


dm_today = []
DM_N = 10   # gündə direkt üçün hədəf


def send_one(st, cid):
    c = st['cos'][cid]
    try:
        c['mid'] = brevo_send(c); c['status'] = 'sent'
        c['sent'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'); return True
    except Exception as x:
        c['err'] = (x.read().decode()[:200] if hasattr(x, 'read') else str(x)[:200]); print('   ! göndərilmədi:', c['email'], c['err'])
        return False


def daily(n=15, notify=True):
    """Avtomatik rejim (Orxanın istəyi): təsdiqsiz — tapır, yazır, dərhal göndərir; sonda Telegram-a hesabat."""
    if notify: tg().topic('mail')
    st = load(); made = 0; tries = 0; sent = []; wa_today = []; dm_today.clear()
    for cid, c in list(st['cos'].items()):            # əvvəlki təsdiq gözləyən kartlar da gedir
        if c['status'] != 'draft': continue
        try: c['subject'], c['body'] = letter(c)          # köhnə qaralamaları yeni qaydalarla yenidən yaz
        except Exception as e: print('   ! məktub:', e); continue
        if send_one(st, cid): sent.append(cid)
        time.sleep(10)
    save(st)
    seen = set(st['domains'])
    while made < n and tries < 10:
        city, country, lang, seg = QUERIES[st['qi'] % len(QUERIES)]; st['qi'] += 1; tries += 1
        print(f'🔎 {seg} · {city}')
        for co in companies(city, country, seg, lang=lang):
            if made >= n: break
            d = dom(co['website'])
            if not d or d in seen: continue
            seen.add(d); st['domains'].append(d)
            mails, title = emails_of(co['website'])
            em = co.get('email') or ''
            if not mails and title and MAIL.fullmatch(em) and not BAD_MAIL.search(em) and em.split('@')[1].removeprefix('www.') == d:
                mails = [em]   # sayt açılır, e-poçt sayt domenində — axtarışdan götürürük
            ig, tt = emails_of.ig, emails_of.tt      # yalnız saytdakı keçiddən — təxmin etmirik
            if title and lang == 'az' and (ig or tt) and not mails:     # direkt yalnız Azərbaycan şirkətlərinə və yalnız e-poçtu olmayanlara
                add_dm(st, {'name': co['name'], 'website': co['website'], 'city': city, 'country': country, 'lang': lang, 'seg': seg,
                            'ig': ig, 'tt': tt})
            if not mails:
                ph = getattr(emails_of, 'wa', [])
                print('   – e-poçt yoxdur:', d, ph[:1], ig, tt)
                if ph and title:
                    st.setdefault('nomail', []).append({'name': co['name'], 'website': co['website'], 'phones': ph, 'city': city,
                                                        'country': country, 'at': dt.date.today().isoformat()})
                    wa_today.append(st['nomail'][-1])
                continue
            if any(x.get('email') == mails[0] for x in st['cos'].values()): continue
            cid = hashlib.md5(d.encode()).hexdigest()[:8]
            c = {'name': co['name'], 'website': co['website'], 'email': mails[0], 'alt': mails[1:4], 'title': title[:120],
                 'city': city, 'country': country, 'lang': lang, 'seg': seg, 'status': 'draft', 'at': dt.date.today().isoformat()}
            try: c['subject'], c['body'] = letter(c)
            except Exception as e: print('   ! məktub:', e); continue
            if re.search(r'\[|\{|lorem|placeholder|XXX', c['body'], re.I): print('   ! şübhəli mətn, keçildi'); continue
            st['cos'][cid] = c; made += 1
            if send_one(st, cid): sent.append(cid); print('   ✉️', d, mails[0])
            save(st)
            time.sleep(20)                                   # göndərişlər arasında fasilə
    # Direkt üçün əlavə axtarış: gündə ən azı DM_N yeni Instagram/TikTok hesabı olsun
    extra = 0
    while len(dm_today) < DM_N and extra < 6:
        city, country, lang, seg = _az[st.get('qd', 0) % len(_az)]; st['qd'] = st.get('qd', 0) + 1; extra += 1   # direkt: yalnız Azərbaycan
        print(f'📸 {seg} · {city}')
        for co in companies(city, country, seg, lang=lang):
            if len(dm_today) >= DM_N: break
            _, title = emails_of(co['website']); ig, tt = emails_of.ig, emails_of.tt   # yalnız saytdakı keçid
            if title and (ig or tt):
                add_dm(st, {'name': co['name'], 'website': co['website'], 'city': city, 'country': country, 'lang': lang, 'seg': seg,
                            'ig': ig, 'tt': tt})
        save(st)
    save(st)
    if notify and (sent or wa_today or dm_today):
        total = sum(1 for c in st['cos'].values() if c['status'] == 'sent')
        rows = [f'• {html.escape(st["cos"][k]["name"])} — {html.escape(st["cos"][k]["city"])} — <code>{html.escape(st["cos"][k]["email"])}</code>' for k in sent]
        txt = f'📬 <b>Bu gün {len(sent)} şirkətə məktub göndərildi</b>\n\n' + '\n'.join(rows) if sent else '📬 Bu gün yeni məktub getmədi.'
        txt += f'\n\nCəmi göndərilib: {total}. Cavablar — info@showbandgroup.az (showbandtour@gmail.com).'
        if dm_today:
            txt += f'\n\n📸 <b>Direkt üçün hazır: {len(dm_today)}</b> (Instagram/TikTok — Claude Chrome-da göndərir)\n' + '\n'.join(
                f'• {html.escape(x["name"])} ({html.escape(x["city"])}) — ' + ' · '.join(
                    ([f'ig.me/m/{x["ig"]}'] if x['ig'] else []) + ([f'tiktok.com/@{x["tt"]}'] if x['tt'] else [])) for x in dm_today[:25])
        if wa_today:
            txt += '\n\n📱 <b>E-poçtu olmayan şirkətlər</b> — özünüz WhatsApp-da yaza bilərsiniz:\n' + '\n'.join(
                f'• {html.escape(x["name"])} ({html.escape(x["city"])}) — https://wa.me/{x["phones"][0]}' for x in wa_today[:25])
        tg().api('sendMessage', {'chat_id': tg().env('TELEGRAM_CHAT_ID'), 'parse_mode': 'HTML', 'disable_web_page_preview': True,
                                 'text': txt[:4000], 'reply_markup': {'inline_keyboard': [([{'text': '👁 Nümunə məktub', 'callback_data': f'ob:v:{sent[-1]}'}] if sent else [])
                                                                                          + [{'text': '➕ Daha 5 şirkət', 'callback_data': 'ob:more:5'}]]}})
    return made


def on_cb(e):
    """Telegram düymələri: ob:s|e|x:<id>, ob:more:N"""
    t = tg(); _, act, cid = e['data'].split(':', 2); chat, mid = e['chat_id'], e['message_id']
    if act == 'more':
        t.say('⏳ Şirkətlər axtarılır… 2–4 dəqiqə'); daily(int(cid) if cid.isdigit() else 5); return
    st = load(); c = st['cos'].get(cid)
    if not c: t.say('⚠️ Bu kart artıq yoxdur.'); return
    if act == 'v':
        t.api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML', 'disable_web_page_preview': True, 'text': card_text(c)}); return
    if c['status'] in ('sent', 'skipped'): return
    if act == 'x':
        c['status'] = 'skipped'; save(st); t.drop(chat, mid); return
    if act == 's':
        try: c['mid'] = brevo_send(c)
        except Exception as x:
            err = x.read().decode()[:300] if hasattr(x, 'read') else str(x)[:300]
            t.say(f'⚠️ Göndərilmədi ({html.escape(c["email"])}): <code>{html.escape(err)}</code>'); return
        c['status'] = 'sent'; c['sent'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'); save(st)
        t.api('editMessageText', {'chat_id': chat, 'message_id': mid, 'parse_mode': 'HTML', 'disable_web_page_preview': True,
                                  'text': f'✅ <b>Göndərildi</b> → {html.escape(c["name"])} (<code>{html.escape(c["email"])}</code>)\n'
                                          f'Cavab gəlsə — info@showbandgroup.az (showbandtour@gmail.com)'})
        return
    if act == 'e':
        m = t.api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML',
                                  'text': f'✏️ <b>{html.escape(c["name"])}</b>\nNəyi dəyişək? Bu mesaja <b>cavab (reply)</b> yazın:\n'
                                          '• qısa göstəriş — məs. «daha qısa», «toy haqqında yaz», «başqa e-poçt: x@y.com»\n'
                                          '• və ya məktubun tam yeni mətni',
                                  'reply_markup': {'force_reply': True, 'input_field_placeholder': 'Göstəriş və ya yeni mətn…'}})
        st['prompts'][str(m['message_id'])] = cid; save(st)


def on_reply(e):
    """True qaytarır, əgər cavab bu bota aiddirsə."""
    st = load(); cid = st['prompts'].pop(str(e.get('reply_to')), None)
    if not cid: return False
    t = tg(); c = st['cos'].get(cid); save(st)
    t.drop(e['chat_id'], e['reply_to'])
    if not c: return True
    txt = e['text'].strip()
    m = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', txt)
    if m and len(txt) < 120:
        c['email'] = m.group(0).lower(); txt = MAIL.sub('', txt).strip(' :,-—')
    if len(txt) > 250: c['body'] = txt
    elif txt and not re.fullmatch(r'(başqa|other|new)?\s*e-?poçt\W*', txt, re.I):
        try: c['subject'], c['body'] = letter(c, txt)
        except Exception as x: t.say(f'⚠️ AI cavab vermədi: {html.escape(str(x))[:200]}'); return True
    if c.get('msg'): t.drop(e['chat_id'], c['msg'])
    post_card(st, cid); save(st)
    return True


if __name__ == '__main__':
    a = sys.argv[1:] or ['daily']
    if a[0] == 'daily': daily(int(a[1]) if len(a) > 1 else 12)
    elif a[0] == 'copies':   # əvvəl göndərilmiş məktubların surətini Gmail-ə (yalnız showbandtour@gmail.com-a)
        st = load(); k = write.secret('BREVO_API_KEY'); n = 0
        for c in st['cos'].values():
            if c['status'] != 'sent' or c.get('copied'): continue
            head = f"Kimə: {c['name']} <{c['email']}> · {c['city']}, {c['country']} · göndərilib: {c.get('sent', '')}\n\n"
            body = json.dumps({'sender': SENDER, 'to': [{'email': 'showbandtour@gmail.com'}],
                               'subject': f"{c['subject']} → {c['email']}", 'textContent': head + c['body'],
                               'htmlContent': to_html(head + c['body'])}).encode()
            req = urllib.request.Request('https://api.brevo.com/v3/smtp/email', data=body,
                                         headers={'api-key': k, 'content-type': 'application/json', 'accept': 'application/json'})
            try: urllib.request.urlopen(req, timeout=30).read(); c['copied'] = True; n += 1
            except Exception as x: print('!', c['email'], x)
            time.sleep(1)
        save(st); print('surət:', n)
    elif a[0] == 'backfill':   # əvvəl e-poçtsuz keçilən .az saytlarından Instagram/TikTok yığ
        st = load(); have = {dom(c['website']) for c in st['cos'].values()}
        for d in st['domains']:
            if d.endswith('.az') and d not in have:
                m, t = emails_of('https://' + d)
                if t and (emails_of.ig or emails_of.tt):
                    add_dm(st, {'name': t.split('|')[0].split('—')[0].strip()[:60] or d, 'website': 'https://' + d, 'city': 'Bakı',
                                'country': 'Azərbaycan', 'lang': 'az', 'seg': 'event agency', 'ig': emails_of.ig, 'tt': emails_of.tt})
                    print('  +', d, emails_of.ig, emails_of.tt)
        save(st)
    elif a[0] == 'repost':   # gözləyən kartları yenidən göndər (məs. yeni qrupa)
        tg().topic('mail'); st = load()
        for cid, c in st['cos'].items():
            if c['status'] == 'draft': post_card(st, cid)
        save(st)
    elif a[0] == 'find':
        q = [x for x in QUERIES if x[0] == (a[1] if len(a) > 1 else 'Dubai')][0]
        for co in companies(q[0], q[1], q[3], lang=q[2]):
            print(co['website'], emails_of(co['website'])[0][:3])
