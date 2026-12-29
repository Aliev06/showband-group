#!/usr/bin/env python3
"""Təsdiqlənmiş qaralamanı paylaşır:
  1) news/posts.json-a əlavə edir və saytı yenidən qurur (build_news.py)
  2) Reels-i reels/<slug>.mp4 kimi sayta qoyur (Instagram videonu buradan götürür)
  3) IG_TOKEN və IG_USER_ID varsa — Instagram-a Reels kimi (yalnız Reels bölməsinə) göndərir
  python3 news/publish.py drafts/<slug>.json
Qeyd: GitHub Actions-da bu addımdan sonra dəyişikliklər commit olunur, Netlify saytı yeniləyir.
"""
import json, os, sys, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from tg import env

KEEP = ['slug', 'title', 'description', 'category', 'date', 'tags', 'lead', 'body', 'reel', 'source', 'image', 'i18n']


def site_url(): return json.load(open(os.path.join(HERE, 'config.json'), encoding='utf-8'))['site_url'].rstrip('/')


def translate(post):
    """Xəbəri rus və ingilis dilinə tərcümə edir (sayt /ru/xeberler/, /en/xeberler/ üçün).
    Bütün modellər bir dəfə yoxlanılır; alınmasa {} — xəbər yalnız AZ dərc olunur (RU/EN-də AZ mətn görünür)."""
    import write
    src = {k: post[k] for k in ('title', 'description', 'lead', 'tags', 'body')}
    prompt = ('Translate this Azerbaijani music-news article into Russian (ru) and English (en). Natural, fluent news style, not word-for-word. '
              'Keep names of people, brands, songs and venues; use their usual Russian/English spelling. Keep the JSON structure exactly: '
              'same keys, same number and order of "body" items, each item keeps its key ("h" = heading, "p" = paragraph). '
              'Return JSON: {"ru": {...}, "en": {...}}.\n\n' + json.dumps(src, ensure_ascii=False))
    chain = [lambda m=m: write._gemini(m, prompt, 0.3) for m in write.MODELS]
    if write.secret('GROQ_API_KEY'):
        chain += [lambda m=m: write._openai('https://api.groq.com/openai/v1/chat/completions', write.secret('GROQ_API_KEY'), m, prompt, 0.3) for m in write.GROQ]
    if write.secret('OPENROUTER_API_KEY'):
        chain += [lambda m=m: write._openai('https://openrouter.ai/api/v1/chat/completions', write.secret('OPENROUTER_API_KEY'), m, prompt, 0.3) for m in write.OPENROUTER]
    for call in chain:
        try:
            r = call(); out = {}
            for l in ('ru', 'en'):
                t = (r or {}).get(l) or {}
                ok = (all(isinstance(t.get(k), str) and t[k].strip() for k in ('title', 'description', 'lead'))
                      and isinstance(t.get('body'), list) and len(t['body']) == len(post['body'])
                      and all(isinstance(b, dict) and (('h' in b) == ('h' in a)) for a, b in zip(post['body'], t['body'])))
                if ok:
                    out[l] = {'title': t['title'], 'description': t['description'], 'lead': t['lead'],
                              'tags': [str(x) for x in (t.get('tags') or post['tags'])], 'body': t['body']}
            if out: return out
        except Exception as e:
            print('  ! tərcümə:', str(e)[:200])
    return {}


def publish(path):
    d = json.load(open(path, encoding='utf-8'))
    if d.get('reels_only'):  # promo: saytda post yoxdur, yalnız Instagram Reels
        vid = os.path.join(HERE, 'out', d['slug'] + '.mp4')
        os.makedirs(os.path.join(ROOT, 'reels'), exist_ok=True)
        if os.path.exists(vid): shutil.copy(vid, os.path.join(ROOT, 'reels', d['slug'] + '.mp4'))
        d['status'] = 'published'; d['ig_status'] = 'queued' if env('IG_TOKEN') else 'no-token'
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return {'site': '', 'ig': 'növbədə' if env('IG_TOKEN') else ''}
    posts = json.load(open(os.path.join(HERE, 'posts.json'), encoding='utf-8'))
    posts = [p for p in posts if not p.get('demo') and p['slug'] != d['slug']]  # demo məqalələr ilk real xəbərlə silinir
    post = {k: d[k] for k in KEEP if k in d}
    img = os.path.join(HERE, 'out', 'img', d['slug'] + '.jpg')
    if os.path.exists(img):  # saytda da şəkil (og:image üçün)
        os.makedirs(os.path.join(ROOT, 'img', 'news'), exist_ok=True)
        dst = os.path.join(ROOT, 'img', 'news', d['slug'] + '.jpg')
        try:  # saytda yüngül şəkil: max 1200px, JPEG q80
            from PIL import Image
            im = Image.open(img).convert('RGB')
            if im.width != 1200:  # Google Discover böyük şəkil üçün ≥1200px istəyir
                from PIL import ImageFilter
                small = im.width < 1200
                im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
                if small: im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
            im.save(dst, quality=80, optimize=True, progressive=True)
        except Exception:
            shutil.copy(img, dst)
        post['image'] = f'img/news/{d["slug"]}.jpg'
    try:  # RU / EN versiyalar — alınmasa xəbər yenə də dərc olunur
        tr = translate(post)
        if tr: post['i18n'] = tr
        print('tərcümə:', ', '.join(tr) or 'yoxdur')
    except Exception as e:
        print('tərcümə alınmadı:', e)
    posts.insert(0, post)
    json.dump(posts, open(os.path.join(HERE, 'posts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, os.path.join(HERE, 'build_news.py')], check=True)
    vid = os.path.join(HERE, 'out', d['slug'] + '.mp4')
    if os.path.exists(vid):
        os.makedirs(os.path.join(ROOT, 'reels'), exist_ok=True)
        shutil.copy(vid, os.path.join(ROOT, 'reels', d['slug'] + '.mp4'))
    # istifadə olunmuş mənbəni yadda saxla
    sp = os.path.join(HERE, 'seen.json')
    seen = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {'urls': [], 'titles': []}
    seen['urls'] = (seen['urls'] + [d['source']['url']])[-500:]
    import collect; seen['titles'] = (seen['titles'] + [collect.norm(d['title'])])[-500:]
    json.dump(seen, open(sp, 'w', encoding='utf-8'), ensure_ascii=False)
    d['status'] = 'published'; d['ig_status'] = 'queued' if env('IG_TOKEN') else 'no-token'
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return {'site': f'{site_url()}/xeberler/{d["slug"]}/', 'ig': 'növbədə (sayt yenilənəndən sonra)' if env('IG_TOKEN') else ''}


# ---------- Instagram ----------
GRAPH = 'https://graph.facebook.com/v21.0'  # Facebook Login for Business tokeni


# Instagram hesabları: (ad, token env, user id env / sabit id). Token olmayan hesab ötürülür.
# feed=False — yalnız Reels bölməsi; True — həm də profilin əsas lentinə
# NO_NEWS — bu hesablara xəbər videoları getmir, yalnız promo (reels_only)
NO_NEWS = {'showmanorxan'}
ACCOUNTS = [('showband_group', 'IG_TOKEN', None, False), ('showmanorxan', 'IG_TOKEN_ORXAN', '17841400501425476', False),
            ('showband_az', 'IG_TOKEN_AZ', '17841468303779264', True)]
ACC = {'tok': '', 'uid': '', 'feed': False}


def accounts():
    out = []
    for n, t, u, feed in ACCOUNTS:
        uid = env('IG_USER_ID') if u is None else (env(u) if u.startswith('IG_') else u)
        if env(t) and uid: out.append((n, env(t), uid, feed))
    return out


def graph(path, params, method='POST'):
    params = dict(params, access_token=ACC['tok'] or env('IG_TOKEN'))
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f'{GRAPH}/{path}' + ('' if method == 'POST' else '?' + data.decode()),
                                 data=data if method == 'POST' else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')
        if '"code":190' in body.replace(' ', ''):
            raise RuntimeError('Instagram tokeninin vaxtı bitib — yeni token yaradıb IG_TOKEN-i yeniləyin')
        raise RuntimeError(f'HTTP {e.code}: {body[:300]}')


def ig_publish(d, again=True):
    """Sayt yeniləndikdən sonra çağırılır (video URL artıq açıq olmalıdır)."""
    url = f'{site_url()}/reels/{d["slug"]}.mp4'
    local = os.path.exists(os.path.join(ROOT, 'reels', d['slug'] + '.mp4'))
    for _ in range(0 if local else 40):  # video lokal varsa birbaşa yüklənir; yoxsa saytı 10 dəq gözlə
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=20) as r:
                if r.status == 200: break
        except Exception: pass
        time.sleep(15)
    else:
        if not local: raise TimeoutError('video saytda hələ yoxdur')
    # video faylını birbaşa Meta-ya yükləyirik (resumable upload) — URL-dən yükləmə xətalarından qaçmaq üçün
    c = graph(f'{ACC["uid"]}/media', {'media_type': 'REELS', 'upload_type': 'resumable', 'caption': d.get('ig_caption', ''),
                                             'share_to_feed': 'true' if ACC['feed'] else 'false',  # hesab ayarına görə
                                             'thumb_offset': '3000'})  # örtük: 3-cü saniyə (kart tam görünür)
    fn = os.path.join(ROOT, 'reels', d['slug'] + '.mp4'); data = open(fn, 'rb').read()
    req = urllib.request.Request(c.get('uri') or f'https://rupload.facebook.com/ig-api-upload/v21.0/{c["id"]}', data=data, method='POST',
                                 headers={'Authorization': 'OAuth ' + ACC['tok'], 'offset': '0', 'file_size': str(len(data))})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: print('  yükləndi:', r.read().decode()[:120])
    except urllib.error.HTTPError as e: raise RuntimeError('upload ' + e.read().decode()[:300])
    for _ in range(40):
        s = graph(c['id'], {'fields': 'status_code,status'}, 'GET')
        if s.get('status_code') == 'FINISHED': break
        if s.get('status_code') == 'ERROR':
            if again: time.sleep(60); return ig_publish(d, False)
            raise RuntimeError(s)
        time.sleep(10)
    r = graph(f'{ACC["uid"]}/media_publish', {'creation_id': c['id']})
    return r['id']


def ig_queue():
    """Saytda paylaşılıb, Instagram-a hələ getməyən qaralamaları bütün hesablara göndərir (yalnız Reels bölməsi)."""
    from tg import api, topic
    dd = os.path.join(HERE, 'drafts')
    for f in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        p = os.path.join(dd, f); d = json.load(open(p, encoding='utf-8'))
        if d.get('ig_status') != 'queued': continue
        done = d.setdefault('ig_done', {}); msgs = []; wait = False
        if d.get('ig_id') and 'showband_group' not in done: done['showband_group'] = d['ig_id']  # köhnə qaralamalar
        for name, tok, uid, feed in accounts():
            if name in done: continue
            if name in NO_NEWS and not d.get('reels_only'):
                done[name] = 'skip: xəbər'; continue
            ACC.update(tok=tok, uid=uid, feed=feed); tries = d.setdefault('ig_tries_' + name, 0)
            try:
                done[name] = ig_publish(d); msgs.append(f'📲 Instagram ({name}) paylaşıldı: {d["title"]}')
            except TimeoutError:
                print('  sayt hələ yenilənməyib, növbəti saat yenidən:', d['slug']); wait = True; break
            except Exception as e:
                d['ig_tries_' + name] = tries + 1
                if tries + 1 < 4 and '2207' in str(e):
                    print('  Meta xətası, yenidən cəhd olunacaq:', name, e); wait = True; continue
                done[name] = 'error: ' + str(e)[:200]; msgs.append(f'⚠️ Instagram ({name}) xətası: {d["title"]}\n{str(e)[:200]}')
        if not wait and all(a[0] in done for a in accounts()):
            d['ig_status'] = 'done' if any(not str(v).startswith(('error', 'skip')) for v in done.values()) else 'error'
            d['ig_id'] = done.get('showband_group', d.get('ig_id'))
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for msg in msgs:
            try: topic('video'); api('sendMessage', {'chat_id': env('TELEGRAM_CHAT_ID'), 'text': msg})
            except Exception: pass


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--ig-check':  # tokenin növünü yoxlayır (tokeni çap etmir)
        for name, tok, uid, _ in accounts():
            host, path, f = 'graph.facebook.com', uid, 'username,media_count'
            try:
                q = urllib.parse.urlencode({'fields': f, 'access_token': tok})
                with urllib.request.urlopen(f'https://{host}/v21.0/{path}?{q}', timeout=30) as r: print('OK', host, r.read().decode()[:200])
            except urllib.error.HTTPError as e: print('XETA', host, e.read().decode()[:300])
    elif len(sys.argv) > 1 and sys.argv[1] == '--ig-queue': ig_queue()
    elif len(sys.argv) > 1: print(publish(sys.argv[1]))
    else: print(__doc__)
