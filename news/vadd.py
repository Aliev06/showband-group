"""🎬 Yeni video (Telegram botdan): YouTube Shorts linki → sayt (index.html CL) + promo hovuzu (video/ev_<k>.mp4).

Axın: «🎬 Yeni video» düyməsi → bot linki istəyir (reply) → kateqoriya düymələri → bu modul:
  1) YouTube-dan adı (oEmbed) götürür, AI ilə AZ/RU/EN kart adı yazır;
  2) videonu yt-dlp ilə yükləyir (GitHub secret YT_COOKIES — YouTube hesabının cookies.txt faylı);
     → video/ev_<k>.mp4 (720×1280, promo üçün), ev_<k>_p.mp4 (6 san önizləmə), ev_<k>.jpg (poster);
     yükləmə alınmasa — YouTube önizləmə şəklindən poster, video saytda YouTube pleyeri ilə açılır, promo-ya düşmür;
  3) CL siyahısının əvvəlinə yazır və saytı yenidən qurur (build_news.py).
"""
import json, os, re, subprocess, tempfile, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
VID = os.path.join(ROOT, 'video')

# Saytdakı kateqoriyalar (videos.py CATS) — eyni adlar və sıra
CATS = [('toy', '💍 Toy'), ('band', '🎷 İnstrumental Band'), ('korp', '🏢 Korporativ'), ('adgunu', '🎂 Ad günü'),
        ('party', '🎓 Son Zəng & Party'), ('acilis', '🎉 Açılış'), ('diger', '🎬 Digər')]
CATN = {'toy': ['Toy', 'Свадьба', 'Wedding'], 'korp': ['Korporativ', 'Корпоратив', 'Corporate'],
        'adgunu': ['Ad günü', 'День рождения', 'Birthday'], 'party': ['Party', 'Вечеринка', 'Party'],
        'band': ['İnstrumental Band', 'Инструментальный бэнд', 'Instrumental Band'],
        'acilis': ['Açılış', 'Открытие', 'Opening'], 'diger': ['Səhnədə', 'На сцене', 'On stage']}


def yt_id(text):
    m = re.search(r'(?:youtu\.be/|youtube\.com/(?:shorts/|watch\?(?:.*&)?v=|embed/|live/))([\w-]{11})', text or '')
    return m.group(1) if m else ''


def key(yid):
    """Fayl adı üçün açar (CL regex-i yalnız \\w qəbul edir)."""
    return 'yt_' + re.sub(r'\W', '_', yid)


def oembed(yid):
    try:
        u = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote(f'https://youtu.be/{yid}')
        with urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': 'showband-bot'}), timeout=20) as r:
            return json.load(r).get('title', '')
    except Exception as x:
        print('  ! oembed:', x); return ''


def exists(yid):
    s = open(INDEX, encoding='utf-8').read()
    return yid in s.split('var CL=[', 1)[1].split('\n];', 1)[0]


def names(title, cat):
    """Kart adı 3 dildə, saytdakı üslubda: «Toy · Neapol Saray»."""
    base = CATN[cat]
    clean = lambda s: re.sub(r"['\\\n]", '’', str(s)).strip()[:48]
    if title:
        try:
            import write
            r = write.gemini(
                'Showband Group (Bakı, toy və tədbir şou-bendi) saytındakı video kartı üçün qısa ad yaz. '
                f'YouTube adı: «{title}». Kateqoriya: {base[0]}. '
                'Format: «Kateqoriya · Məkan və ya əsas detal», 45 simvoldan qısa, emoji və «Showband» sözü olmadan. '
                f'Nümunələr: «Toy · Neapol Saray», «Korporativ · Pambıq zavodu», «Ad günü · Neolit». '
                'Rus və ingilis versiyasını da yaz; məkan və adları dəyişmə. '
                'JSON qaytar: {"az": "...", "ru": "...", "en": "..."}', 0.3)
            if all(isinstance(r.get(l), str) and r[l].strip() for l in ('az', 'ru', 'en')):
                return [clean(r['az']), clean(r['ru']), clean(r['en'])]
        except Exception as x:
            print('  ! names:', x)
        t = clean(title)
        return [t, t, t]
    return base[:]


def download(yid, out):
    """yt-dlp + cookies. (fayl yolu, xəta) qaytarır."""
    ck = os.environ.get('YT_COOKIES', '').strip()
    if not ck: return None, 'YT_COOKIES sirri yoxdur'
    cf = os.path.join(tempfile.mkdtemp(), 'cookies.txt'); open(cf, 'w').write(ck + '\n')
    cmd = ['yt-dlp', '--cookies', cf, '--no-playlist', '--no-progress', '-f',
           'bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b', '--merge-output-format', 'mp4',
           '-o', out, f'https://www.youtube.com/watch?v={yid}']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except Exception as x:
        return None, str(x)
    if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 50_000: return out, ''
    err = (r.stderr or r.stdout or '').strip().splitlines()
    err = next((l for l in reversed(err) if 'ERROR' in l), err[-1] if err else 'naməlum xəta')
    return None, err[:300]


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True, timeout=600)


V916 = 'scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1'


def encode(src, k):
    full, prev, post = (os.path.join(VID, f'ev_{k}{x}') for x in ('.mp4', '_p.mp4', '.jpg'))
    ff('-i', src, '-vf', V916 + ',fps=30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', full)
    ff('-ss', '1', '-i', full, '-t', '6', '-an', '-vf', 'scale=360:640,fps=30', '-c:v', 'libx264', '-preset', 'veryfast',
       '-b:v', '800k', '-maxrate', '900k', '-bufsize', '1600k', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', prev)
    ff('-ss', '1.5', '-i', full, '-frames:v', '1', '-vf', 'scale=540:960', '-q:v', '3', post)


def thumb_poster(yid, k):
    """Yükləmə alınmasa: YouTube önizləmə şəklindən 9:16 poster."""
    from PIL import Image
    import io
    for q in ('maxresdefault', 'sddefault', 'hqdefault'):
        try:
            with urllib.request.urlopen(f'https://i.ytimg.com/vi/{yid}/{q}.jpg', timeout=20) as r:
                im = Image.open(io.BytesIO(r.read())).convert('RGB')
            if im.width < 200: continue
            w = min(im.width, int(im.height * 9 / 16)); x = (im.width - w) // 2
            im.crop((x, 0, x + w, im.height)).resize((540, 960), Image.LANCZOS).save(os.path.join(VID, f'ev_{k}.jpg'), quality=86)
            return True
        except Exception as x:
            print('  ! thumb', q, x)
    return False


def add_cl(cat, k, n, yid):
    s = open(INDEX, encoding='utf-8').read()
    line = " {e:'%s',k:'%s',n:['%s','%s','%s'],url:'https://youtu.be/%s'}," % (cat, k, *n, yid)
    s = s.replace('var CL=[\n', 'var CL=[\n' + line + '\n', 1)
    open(INDEX, 'w', encoding='utf-8').write(s)


def remove(k):
    s = open(INDEX, encoding='utf-8').read()
    head, rest = s.split('var CL=[\n', 1); body, tail = rest.split('\n];', 1)
    lines = [l for l in body.split('\n') if f"k:'{k}'" not in l]
    if len(lines) == len(body.split('\n')): return False
    open(INDEX, 'w', encoding='utf-8').write(head + 'var CL=[\n' + '\n'.join(lines) + '\n];' + tail)
    for x in ('.mp4', '_p.mp4', '.jpg'):
        p = os.path.join(VID, f'ev_{k}{x}')
        if os.path.exists(p): os.remove(p)
    rebuild(); return True


def rebuild():
    subprocess.run(['python3', os.path.join(HERE, 'build_news.py')], cwd=HERE, check=False, timeout=600)


def retry(k):
    """Yükləmə alınmamış videonu yenidən yükləyir (sayt kartı artıq var). (promo: bool, err)."""
    yid = next((c['yt'] for c in __import__('videos').clips() if c['k'] == k), '')
    if not yid: return False, 'video saytda tapılmadı'
    tmp = os.path.join(tempfile.mkdtemp(), 'src.mp4')
    src, err = download(yid, tmp)
    if not src: return False, err
    try: encode(src, k); return True, ''
    except Exception as x: return False, f'ffmpeg: {x}'


def add(yid, cat, title=''):
    """Əsas iş. Nəticə: dict(k, n, promo: bool, err)."""
    k = key(yid)
    n = names(title or oembed(yid), cat)
    tmp = os.path.join(tempfile.mkdtemp(), 'src.mp4')
    src, err = download(yid, tmp)
    promo = False
    if src:
        try: encode(src, k); promo = True
        except Exception as x: err = f'ffmpeg: {x}'
    if not promo and not thumb_poster(yid, k):
        err = (err + '; ' if err else '') + 'poster alınmadı'
    add_cl(cat, k, n, yid)
    rebuild()
    return {'k': k, 'n': n, 'promo': promo, 'err': err}
