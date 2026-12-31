#!/usr/bin/env python3
"""Telegram təsdiqi.
  python3 news/tg.py send <drafts/slug.json>   # qaralamanı video + düymələrlə göndərir
  python3 news/tg.py poll                      # düymə basışlarını oxuyur: ✅ → publish.py, ❌ → ləğv
Açarlar (mühit və ya news/.env): TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
"""
import json, os, sys, uuid, html, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'tg_state.json')

# Qrup + mövzular (forum): hər iş öz mövzusuna yazılır. news/tg_topics.json: {"chat": ..., "news": id, ...}
TOPICS_F = os.path.join(HERE, 'tg_topics.json')
try: TOPICS = json.load(open(TOPICS_F, encoding='utf-8'))
except Exception: TOPICS = {}
TOPIC_NAMES = [('news', '📰 Xəbərlər', 0x6FB9F0), ('promo', '⭐ Promo', 0xFFD67E), ('video', '🎬 Video', 0xCB86DB),
               ('mail', '✉️ Məktublar', 0x8EEE98)]
THREAD = None


def topic(name):
    """Bundan sonrakı mesajlar bu mövzuya gedir (news / promo / video / mail; None — Ümumi)."""
    global THREAD
    THREAD = TOPICS.get(name) if name else None


def make_topics():
    for k, name, color in TOPIC_NAMES:
        if not TOPICS.get(k):
            TOPICS[k] = api('createForumTopic', {'chat_id': TOPICS['chat'], 'name': name, 'icon_color': color})['message_thread_id']
    json.dump(TOPICS, open(TOPICS_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def env(k):
    if k == 'TELEGRAM_CHAT_ID' and TOPICS.get('chat'): return str(TOPICS['chat'])
    v = os.environ.get(k)
    if not v and os.path.exists(os.path.join(HERE, '.env')):
        for l in open(os.path.join(HERE, '.env')):
            if l.startswith(k + '='): v = l.split('=', 1)[1].strip()
    return v.strip() if v else v


CTYPE = {'.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}


def vmeta(video):
    """Telegram-a videonun ölçüsünü və müddətini bildiririk — yoxsa iPhone-da kvadrat (sıxılmış) göstərir."""
    import re, subprocess
    data, files = {'width': 1080, 'height': 1920}, {'video': video}
    try:
        err = subprocess.run(['ffmpeg', '-i', video], capture_output=True, text=True).stderr
        m = re.search(r'Video:.*?(\d{3,4})x(\d{3,4})', err)
        if m: data['width'], data['height'] = int(m.group(1)), int(m.group(2))
        h, mi, sec = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err).groups()
        data['duration'] = round(int(h) * 3600 + int(mi) * 60 + float(sec))
    except Exception: pass
    return data, files


def api(method, data=None, files=None):
    if THREAD and data is not None and method.startswith(('send', 'copy', 'forward')) and 'message_thread_id' not in data \
            and str(data.get('chat_id')) == str(TOPICS.get('chat')):
        data = {**data, 'message_thread_id': THREAD}
    url = f'https://api.telegram.org/bot{env("TELEGRAM_TOKEN")}/{method}'
    if files:
        b = uuid.uuid4().hex; body = b''
        for k, v in (data or {}).items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, path in files.items():
            body += (f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n'
                     f'Content-Type: {CTYPE.get(os.path.splitext(path)[1].lower(), "application/octet-stream")}\r\n\r\n').encode() + open(path, 'rb').read() + b'\r\n'
        body += f'--{b}--\r\n'.encode()
        req = urllib.request.Request(url, data=body, headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    else:
        req = urllib.request.Request(url, data=json.dumps(data or {}).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=300 if files else 120) as r:
            j = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{method}: {e.code} {e.read().decode("utf-8", "ignore")[:300]}') from None
    if not j.get('ok'): raise RuntimeError(j)
    return j['result']


def ans(data):
    if not data.get('callback_query_id'): return
    try: api('answerCallbackQuery', data)  # köhnə düymələrdə Telegram xəta verir — vacib deyil
    except Exception: pass


def caption(d, status=''):
    E = html.escape
    lab = {'hype': '🔥 Hype xəbər', 'event': '🎉 Tədbir xəbəri', 'article': '📝 Faydalı məqalə', 'promo': '⭐ Showband promo (yalnız Reels)'}.get(d.get('mode'), '🆕 Yeni xəbər')
    s = (f'<b>{lab}</b> — təsdiq gözləyir\n\n<b>{E(d["title"])}</b>\n{E(d["lead"])}\n\n'
         f'🔥 Viral: {d.get("viral", "?")}/10 · 🏷 {E(d["category"])}\n'
         f'📰 Mənbə: <a href="{E(d["source"]["url"])}">{E(d["source"]["name"])}</a>\n\n'
         f'<b>Instagram mətni:</b>\n{E(d.get("ig_caption", ""))}')
    if status: s += f'\n\n{status}'
    return s[:1024]


def kb(slug):
    h = sid(slug)  # Telegram callback_data maksimum 64 bayt — qısa id istifadə olunur
    return json.dumps({'inline_keyboard': [
        [{'text': '✅ Paylaş', 'callback_data': f'ok:{h}'}, {'text': '❌ Ləğv et', 'callback_data': f'no:{h}'}],
        [{'text': '✍️ Yenidən yaz', 'callback_data': f'rw:{h}'}, {'text': '✏️ Başlığı dəyiş', 'callback_data': f'tt:{h}'}],
        [{'text': '🖼 Şəkilsiz', 'callback_data': f'ph:{h}'}, {'text': '🔄 Başqa xəbər', 'callback_data': f'nx:{h}'}], [{'text': '🎬 Yeni video (sayta)', 'callback_data': 'vn:0'}]]})


def sid(slug):
    import hashlib; return hashlib.sha1(slug.encode()).hexdigest()[:12]


def find_draft(key):
    dd = os.path.join(HERE, 'drafts')
    for f in os.listdir(dd) if os.path.isdir(dd) else []:
        if f.endswith('.json') and (f[:-5] == key or sid(f[:-5]) == key): return os.path.join(dd, f)
    return None


def send(path):
    d = json.load(open(path, encoding='utf-8'))
    video = os.path.join(HERE, 'out', d['slug'] + '.mp4')
    mk = kb(d['slug']) if d.get('mode') != 'promo' else json.dumps({'inline_keyboard': [
        [{'text': '✅ Paylaş', 'callback_data': f'ok:{sid(d["slug"])}'}, {'text': '❌ Ləğv et', 'callback_data': f'no:{sid(d["slug"])}'}],
        [{'text': '✏️ Başlığı dəyiş', 'callback_data': f'tt:{sid(d["slug"])}'}, {'text': '📝 Mətni dəyiş', 'callback_data': f'tx:{sid(d["slug"])}'}],
        [{'text': '🎬 Başqa video', 'callback_data': f'pv:{sid(d["slug"])}'}, {'text': '🔄 Başqa növ', 'callback_data': f'nx:{sid(d["slug"])}'}], [{'text': '🎬 Yeni video (sayta)', 'callback_data': 'vn:0'}]]})
    data = {'chat_id': env('TELEGRAM_CHAT_ID'), 'caption': caption(d), 'parse_mode': 'HTML', 'reply_markup': mk,
            'supports_streaming': 'true'}
    try:
        if os.path.exists(video): vd, vf = vmeta(video)
        m = api('sendVideo', {**data, **vd}, vf) if os.path.exists(video) else api('sendMessage', {
            'chat_id': data['chat_id'], 'text': data['caption'], 'parse_mode': 'HTML', 'reply_markup': json.loads(data['reply_markup'])})
        d['tg_message'] = m['message_id']
    except Exception as x:
        # Telegram cavabı gecikəndə video çox vaxt artıq çatıb — qaralamanı itirməmək üçün davam edirik
        print('  ! göndərmə cavabı alınmadı (yəqin çatıb):', x)
    d['status'] = 'pending'
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('göndərildi:', d['slug'])


def save(path, d): json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


TT_CTA = {'hype': '📲 Ətraflı — showbandgroup.az',
          'event': '🎉 Tədbirinizi biz təşkil edək — showbandgroup.az'}


def tiktok_caption(d):
    """Instagram mətnindən TikTok üçün qısa mətn: mətn + çağırış + heşteqlər."""
    import re, write
    cap = d.get('ig_caption', '').split('\n\n🎵')[0]
    for c in write.CTA.values(): cap = cap.replace('\n\n' + c, '').replace(c, '')
    m = re.search(r'(\s*#\S+)+\s*$', cap)
    txt, tags = (cap[:m.start()], cap[m.start():].split()) if m else (cap, [])
    for t in ('#baku', '#azerbaijan', '#fyp'):
        if t.lower() not in [x.lower() for x in tags]: tags.append(t)
    cta = TT_CTA['hype' if d.get('mode', 'hype') == 'hype' else 'event']
    return (txt.strip() + '\n\n' + cta + '\n\n' + ' '.join(tags[:8])).strip()


def send_tiktok(d):
    """Paylaşdıqdan sonra TikTok: əvvəlcə avtomatik (Upload-Post); alınmasa — video + mətn Telegram-a (əl ilə)."""
    video = os.path.join(HERE, 'out', d['slug'] + '.mp4')
    if not os.path.exists(video): return
    txt = tiktok_caption(d)
    if env('UPLOADPOST_API_KEY') and env('UPLOADPOST_USER'):   # profil təsdiqlənəndən sonra avtomatik
        import tiktok
        r = tiktok.post(video, txt, key=d['slug'])
        if r['ok']:
            d['tiktok'] = {'id': r.get('id'), 'user': r.get('user')}
            try: save(os.path.join(HERE, 'drafts', d['slug'] + '.json'), d)
            except Exception: pass
            say('🎵 <b>TikTok-a göndərildi</b>' + (f' · <a href="{r["url"]}">bax</a>' if r.get('url') else '') +
                '\n<i>TikTok 1–3 dəqiqəyə göstərəcək</i>')
            return
        say('⚠️ <b>TikTok avtomatik alınmadı</b>: ' + html.escape(r['error']) + '\nVideo aşağıda — əl ilə paylaşın 👇')
    cap = '📱 <b>TikTok üçün</b> — videonu yadda saxlayın, mətnə toxunub kopyalayın:\n\n<code>' + html.escape(txt) + '</code>'
    if len(cap) > 1000: cap = '📱 <b>TikTok üçün</b> — videonu yadda saxlayın, mətn aşağıda 👇'
    try:
        vd, vf = vmeta(video)
        api('sendVideo', {'chat_id': env('TELEGRAM_CHAT_ID'), 'caption': cap, 'parse_mode': 'HTML', 'supports_streaming': 'true', **vd}, vf)
        if not cap.endswith('</code>'):
            api('sendMessage', {'chat_id': env('TELEGRAM_CHAT_ID'), 'text': '<code>' + html.escape(txt) + '</code>', 'parse_mode': 'HTML'})
    except Exception as e: print('  ! tiktok:', e)


def say(text):
    try: return api('sendMessage', {'chat_id': env('TELEGRAM_CHAT_ID'), 'text': text, 'parse_mode': 'HTML'})
    except Exception as e: print('  ! say:', e)


def drop(chat, mid):
    try: api('deleteMessage', {'chat_id': chat, 'message_id': mid})
    except Exception as e: print('  ! delete:', e)


def resend(path, old):
    """Reels-i yenidən hazırlayır, köhnə mesajı silir və yenisini göndərir."""
    d = json.load(open(path, encoding='utf-8'))
    if d.get('mode') == 'promo':  # promo: eyni növ + eyni video, yeni başlıq/mətnlə
        d['status'] = 'rejected'; save(path, d)
        if old: drop(env('TELEGRAM_CHAT_ID'), old)
        get_promo(kind=d.get('promo_kind'), k=d.get('clip'), title=d['title'], text=d.get('lead') or None); return
    prepare(path)
    if old: drop(env('TELEGRAM_CHAT_ID'), old)
    send(path)


# ---------- 🎬 Yeni video: YouTube Shorts linki → sayt + promo (news/vadd.py) ----------
VREQ = os.path.join(HERE, 'vreq.json')


def vload():
    try: return json.load(open(VREQ, encoding='utf-8'))
    except Exception: return {'prompts': [], 'pending': {}}


def vsave(st): json.dump(st, open(VREQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def vn_start(chat, note=''):
    m = api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML',
                            'text': (note + '\n\n' if note else '') + '🎬 <b>Yeni video</b>\nYouTube linkini və ya videonun özünü (20 MB-a qədər) <b>bu mesaja cavab (reply)</b> olaraq göndərin.\n<i>Fayl kimi göndərilən video yalnız promo üçün olur — saytda çıxmır.</i>',
                            'reply_markup': {'force_reply': True, 'input_field_placeholder': 'https://youtube.com/shorts/…'}})
    st = vload(); st['prompts'] = (st['prompts'] + [m['message_id']])[-20:]; vsave(st)


def vn_link(e, st):
    import vadd
    chat = env('TELEGRAM_CHAT_ID')
    st['prompts'] = [x for x in st['prompts'] if x != e['reply_to']]; vsave(st)
    drop(chat, e['reply_to'])
    if e.get('file_id'):  # video faylı → yalnız promo
        if (e.get('file_size') or 0) > 20 * 1024 * 1024:
            vn_start(chat, f'⚠️ Video {e["file_size"] / 1048576:.0f} MB-dır — Telegram botu 20 MB-dan böyük faylı yükləyə bilmir. '
                           'Videonu sıxılmış göndərin (fayl kimi yox, adi video kimi) və ya YouTube linkini (gizli «link ilə» də olar) göndərin.'); return
        fk = f'f{e.get("message_id") or e["reply_to"]}'
        st['pending'][fk] = {'file_id': e['file_id'], 'title': (e.get('text') or '').strip()[:100]}; vsave(st)
        cats = [{'text': t, 'callback_data': f'vc:{fk}:{c}'} for c, t in vadd.CATS]
        rows = [cats[i:i + 2] for i in range(0, len(cats), 2)] + [[{'text': '✖️ Ləğv et', 'callback_data': f'vx:{fk}'}]]
        api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML', 'reply_markup': {'inline_keyboard': rows},
                            'text': '📲 <b>Video alındı</b> — yalnız promo üçün (saytda çıxmayacaq).\nKateqoriyanı seçin:'}); return
    yid = vadd.yt_id(e['text'])
    if not yid: vn_start(chat, '⚠️ Link tanınmadı.'); return
    if vadd.exists(yid): say('ℹ️ Bu video artıq saytdadır.'); return
    title = vadd.oembed(yid)
    st['pending'][yid] = {'title': title}; vsave(st)
    cats = [{'text': t, 'callback_data': f'vc:{yid}:{c}'} for c, t in vadd.CATS]
    rows = [cats[i:i + 2] for i in range(0, len(cats), 2)] + [[{'text': '✖️ Ləğv et', 'callback_data': f'vx:{yid}'}]]
    api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML', 'reply_markup': {'inline_keyboard': rows},
                        'text': f'🎬 <b>{html.escape(title or "YouTube video")}</b>\nKateqoriyanı seçin:'})


def vn_cat(e):
    """Kateqoriya seçildi: fayl → dərhal yalnız promo; YouTube linki → harada çıxsın?"""
    _, key, cat = e['data'].split(':', 2)
    if key.startswith('f'): vn_desc(e['chat_id'], e['message_id'], key, cat); return
    api('editMessageText', {'chat_id': e['chat_id'], 'message_id': e['message_id'], 'parse_mode': 'HTML',
                            'text': '🎬 Video harada çıxsın?\n🌐 <b>Sayt + promo</b> — saytda video kartı + promo Reels\n📲 <b>Yalnız promo</b> — saytda çıxmır, yalnız Instagram Reels',
                            'reply_markup': {'inline_keyboard': [[{'text': '🌐 Sayt + promo', 'callback_data': f'vs:{key}:{cat}'},
                                                                  {'text': '📲 Yalnız promo', 'callback_data': f'vp:{key}:{cat}'}],
                                                                 [{'text': '✖️ Ləğv et', 'callback_data': f'vx:{key}'}]]}})


def vn_desc(chat, old_mid, key, cat):
    """Promo üçün qısa təsvir istəyir (Reels başlığı olur) — və ya «⏭ Keç»."""
    drop(chat, old_mid)
    m = api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML',
                            'text': '📝 <b>Qısa təsvir</b> — Reels-in başlığı olacaq.\nMəsələn: <i>Neapol Saray, LED şou</i>\n\n'
                                    'Bu mesaja <b>cavab (reply)</b> olaraq yazın və ya «⏭ Keç» basın.',
                            'reply_markup': {'inline_keyboard': [[{'text': '⏭ Keç', 'callback_data': f'vk:{key}:{cat}'}]]}})
    st = vload(); st.setdefault('dprompts', {})[str(m['message_id'])] = [key, cat]; vsave(st)


def vn_promo(e, key, cat, title=None, drop_id=None):
    """📲 Yalnız promo: video promo bazasına düşür və dərhal ondan promo Reels hazırlanır."""
    import vadd
    chat = e['chat_id']; drop(chat, drop_id or e['message_id'])
    st = vload(); p = st['pending'].pop(key, None) or {}
    st['dprompts'] = {m: v for m, v in st.get('dprompts', {}).items() if v[0] != key}; vsave(st)
    if title: p['title'] = title
    if key.startswith('f') and not p.get('file_id'):
        if any(c['k'] == 'tg_' + key for c in vadd.promo_clips()): return   # düymə ikinci dəfə basılıb — artıq əlavə olunub
        say('⚠️ Video tapılmadı — yenidən göndərin.'); return
    say('⏳ Video promo bazasına əlavə olunur… ~2 dəqiqə')
    try: r = vadd.add_promo(cat, p.get('title', ''), yid='' if key.startswith('f') else key, file_id=p.get('file_id', ''), fkey=key)
    except Exception as x: say(f'⚠️ Alınmadı: {html.escape(str(x))[:300]}'); print(x); return
    if not r['ok']: say(f'⚠️ Video yüklənmədi: <code>{html.escape(r["err"])[:200]}</code>'); return
    api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML',
                        'text': f'✅ <b>Promo bazasına əlavə olundu:</b> {html.escape(r["n"][0])}\nSaytda çıxmır. İndi ondan promo Reels hazırlanır — təsdiq üçün göndəriləcək.',
                        'reply_markup': {'inline_keyboard': [[{'text': '🗑 Promo bazasından sil', 'callback_data': f'vq:{r["k"]}'}, {'text': '🎬 Yeni video', 'callback_data': 'vn:0'}]]}})
    topic('promo'); get_promo(kind='event', k=r['k'])


def vn_add(e):
    import vadd
    _, yid, cat = e['data'].split(':', 2)
    chat = e['chat_id']; drop(chat, e['message_id'])
    st = vload(); title = (st['pending'].pop(yid, None) or {}).get('title', ''); vsave(st)
    if vadd.exists(yid): say('ℹ️ Bu video artıq saytdadır.'); return
    say('⏳ Video hazırlanır və sayta əlavə olunur… ~2–3 dəqiqə')
    try: r = vadd.add(yid, cat, title)
    except Exception as x: say(f'⚠️ Video əlavə olunmadı: {html.escape(str(x))[:300]}'); print(x); return
    lab = dict(vadd.CATS)[cat]
    seg = {'toy': 'toy', 'acilis': 'acilis', 'band': 'instrumental-band', 'korp': 'korporativ', 'adgunu': 'ad-gunu', 'party': 'party', 'diger': 'diger'}[cat]
    txt = (f'✅ <b>Sayta əlavə olundu:</b> {html.escape(r["n"][0])}\n📂 {lab} · RU: {html.escape(r["n"][1])}\n'
           + ('🎞 Promo bazasına da düşdü — bot ondan Reels hazırlaya bilər.' if r['promo'] else
              f'⚠️ Video YouTube-dan yüklənmədi: <code>{html.escape(r["err"])[:200]}</code>\n'
              'Saytda video YouTube pleyeri ilə açılır, promo-ya hələ düşmədi — «🔁 Yenidən yüklə» basın.')
           + f'\n\n🔗 https://showbandgroup.az/videolar/{seg}/ (1–2 dəqiqəyə yenilənir)')
    api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML', 'disable_web_page_preview': True, 'text': txt,
                        'reply_markup': {'inline_keyboard': ([] if r['promo'] else [[{'text': '🔁 Yenidən yüklə (promo üçün)', 'callback_data': f'vr:{r["k"]}'}]])
                                         + [[{'text': '🗑 Saytdan sil', 'callback_data': f'vd:{r["k"]}'}, {'text': '🎬 Yeni video', 'callback_data': 'vn:0'}]]}})


def on_reply(e):
    """✏️ Başlığı dəyiş → istifadəçi bota cavab olaraq yeni başlıq yazır."""
    import outreach
    if outreach.on_reply(e): return
    st = vload()
    if e.get('reply_to') in st['prompts']: vn_link(e, st); return
    dp = st.get('dprompts', {}).get(str(e.get('reply_to')))
    if dp:  # 📝 promo video üçün təsvir
        topic('video'); vn_promo(e, dp[0], dp[1], title=' '.join((e.get('text') or '').split())[:100], drop_id=e['reply_to']); return
    dd = os.path.join(HERE, 'drafts')
    for f in os.listdir(dd) if os.path.isdir(dd) else []:
        p = os.path.join(dd, f)
        if not f.endswith('.json'): continue
        d = json.load(open(p, encoding='utf-8'))
        if d.get('text_prompt') == e['reply_to'] and d.get('status') == 'pending':
            new = ' '.join(e['text'].split())[:220]
            if len(new) < 10: say('⚠️ Mətn çox qısadır — yenidən yazın.'); return
            d['lead'] = new; prompt = d.pop('text_prompt'); save(p, d)
            drop(env('TELEGRAM_CHAT_ID'), prompt)
            resend(p, d.get('tg_message'))
            return
        if d.get('title_prompt') == e['reply_to'] and d.get('status') == 'pending':
            new = ' '.join(e['text'].split())[:110]
            if len(new) < 10: say('⚠️ Başlıq çox qısadır — yenidən yazın.'); return
            d['title'] = new; prompt = d.pop('title_prompt'); save(p, d)
            drop(env('TELEGRAM_CHAT_ID'), prompt)
            resend(p, d.get('tg_message'))
            return


def del_kb(slug):
    return {'inline_keyboard': [[{'text': '🗑 Saytdan sil', 'callback_data': f'dl:{sid(slug)}'}]]}


def find_post(key):
    for p in json.load(open(os.path.join(HERE, 'posts.json'), encoding='utf-8')):
        if p['slug'] == key or sid(p['slug']) == key: return p
    return None


def unpublish(slug):
    """Xəbəri saytdan silir: posts.json, səhifə, şəkil, video; sonra saytı yenidən qurur."""
    import shutil, subprocess
    ROOT = os.path.dirname(HERE)
    pp = os.path.join(HERE, 'posts.json'); posts = json.load(open(pp, encoding='utf-8'))
    posts = [p for p in posts if p['slug'] != slug]
    json.dump(posts, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f in (os.path.join(ROOT, 'img', 'news', slug + '.jpg'), os.path.join(ROOT, 'reels', slug + '.mp4')):
        if os.path.exists(f): os.remove(f)
    shutil.rmtree(os.path.join(ROOT, 'xeberler', slug), ignore_errors=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'build_news.py')], check=True)
    dp = os.path.join(HERE, 'drafts', slug + '.json')
    if os.path.exists(dp):
        d = json.load(open(dp, encoding='utf-8')); d['status'] = 'deleted'; save(dp, d)


def get_news(mode='hype'):
    """📰 Yeni xəbər al — dərhal yeni xəbər hazırlayır və göndərir."""
    import write, collect
    try: collect.main()
    except Exception as x: print('  ! collect:', x)
    try: write.main(1, mode)
    except SystemExit as x: say(f'⚠️ Hazırda uyğun yeni xəbər tapılmadı ({x}). Bir az sonra yenidən yoxlayın.'); return
    except RuntimeError as x: say('⚠️ AI modelləri (Gemini, Groq, OpenRouter) hazırda cavab vermir. 10-15 dəqiqə sonra «📰» düyməsini basın.'); print(x); return
    except Exception as x:
        import traceback; traceback.print_exc()
        say('⚠️ Bu dəfə xəbər hazırlana bilmədi. Bir azdan «📰 Xəbər» düyməsini yenidən basın.'); return
    send_new()


def auto_mode():
    import datetime as _dt
    return 'hype' if _dt.date.today().timetuple().tm_yday % 2 else 'event'


# Klaviatura düymələri (yazı sətrinin üstündə, həmişə görünür). Worker mətni gt:* kimi göndərir.
PANEL = {'keyboard': [[{'text': '⭐ Promo video'}, {'text': '📰 Xəbər'}], [{'text': '🎬 Yeni video'}, {'text': '📋 Saytdakı xəbərlər'}], [{'text': '✉️ Şirkətlərə məktub'}]],
         'resize_keyboard': True, 'is_persistent': True}


def panel():
    """🎛 İdarə paneli — klaviatura düymələrini quraşdırır (köhnə sancaqlanmış paneli götürür)."""
    if TOPICS.get('chat'): make_topics()
    topic(None)
    try: api('unpinChatMessage', {'chat_id': env('TELEGRAM_CHAT_ID')})
    except Exception as x: print('  ! unpin:', x)
    api('sendMessage', {'chat_id': env('TELEGRAM_CHAT_ID'), 'parse_mode': 'HTML', 'reply_markup': PANEL, 'text':
        '🎛 <b>Showband bot — idarə paneli</b>\n\n'
        'Avtomatik: <b>10:00</b> — ⭐ Showband promo · <b>11:30</b> — ✉️ şirkətlərə məktublar · <b>17:00</b> — 📰 xəbər\n\n'
        'Düymələr aşağıda, yazı sətrinin üstündədir:\n⭐ <b>Promo video</b> — Showband haqqında Reels\n📰 <b>Xəbər</b> — yeni xəbər + Reels\n'
        '🎬 <b>Yeni video</b> — video faylı (yalnız promo) və ya YouTube linki (sayt + promo)\n📋 <b>Saytdakı xəbərlər</b> — siyahı və silmək\n'
        '✉️ <b>Şirkətlərə məktub</b> — MDB, Türkiyə, Körfəz: daha 5 şirkət tap və məktub göndər (hər gün 11:30 avtomatik 15 məktub)'})


def get_promo(**kw):
    """⭐ Showband promo Reels hazırlayır və təsdiqə göndərir."""
    import promo
    try: promo.make_draft(**kw)
    except Exception as x: say(f'⚠️ Promo Reels hazırlanmadı: {x}'); print(x); return
    send_new()


def list_news():
    posts = json.load(open(os.path.join(HERE, 'posts.json'), encoding='utf-8'))[:10]
    if not posts: say('Saytda hələ xəbər yoxdur.'); return
    rows = [[{'text': '🗑 ' + (p['title'][:55] + ('…' if len(p['title']) > 55 else '')), 'callback_data': f'dl:{sid(p["slug"])}'}] for p in posts] + [[{'text': '🎬 Yeni video (sayta)', 'callback_data': 'vn:0'}]]
    api('sendMessage', {'chat_id': env('TELEGRAM_CHAT_ID'), 'text': '📰 <b>Saytdakı son xəbərlər</b>\nSilmək üçün xəbərə basın:',
                        'parse_mode': 'HTML', 'reply_markup': {'inline_keyboard': rows}})


def delete_flow(act, key, chat):
    p = find_post(key)
    if act == 'dl':
        if not p: say('Bu xəbər saytda artıq yoxdur.'); return
        api('sendMessage', {'chat_id': chat, 'parse_mode': 'HTML',
                            'text': f'🗑 <b>{html.escape(p["title"])}</b>\n\nSaytdan silinsin?',
                            'reply_markup': {'inline_keyboard': [[{'text': '✅ Bəli, sil', 'callback_data': f'dy:{key}'},
                                                                  {'text': '✖️ Xeyr', 'callback_data': f'dn:{key}'}]]}})
    elif act == 'dy':
        if not p: say('Bu xəbər saytda artıq yoxdur.'); return
        unpublish(p['slug'])
        say(f'🗑 <b>Saytdan silindi:</b> {html.escape(p["title"])}\n\n⚠️ Instagram-dakı Reels varsa, onu tətbiqdə əl ilə silin.')


def poll():
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'offset': 0}
    ev = os.environ.get('TG_EVENT')  # Cloudflare Worker-dən gələn hadisə (webhook rejimi)
    if not ev: print('TG_EVENT yoxdur'); return
    e = json.loads(ev)
    global THREAD
    THREAD = e.get('thread') or None          # cavab düymənin olduğu mövzuya gedir
    d_ = e.get('data') or ''
    if d_.startswith('ob:'): topic('mail')
    elif d_.startswith(('vn:', 'vc:', 'vs:', 'vp:', 'vk:', 'vq:', 'vx:', 'vr:', 'vd:')): topic('video')
    elif d_ == 'gt:p' or (e.get('kind') == 'cmd' and e.get('cmd') == 'yeni'): topic('promo')
    elif d_.startswith(('gt:', 'dl:', 'dy:', 'dn:')) or e.get('kind') == 'cmd': topic('news')
    if e.get('kind') == 'reply': on_reply(e); return
    if str(e['chat_id']) != str(env('TELEGRAM_CHAT_ID')): return
    if e.get('kind') == 'cmd' and e.get('cmd') in ('yeni', 'tedbir'):
        import datetime as _dt
        now = _dt.datetime.now(_dt.timezone.utc)
        if e['cmd'] == 'yeni' and now.hour == 6 and now.minute < 30: get_promo(); return   # 10:00 Bakı — hər gün Showband promo
        topic('news')
        if e['cmd'] == 'tedbir' and now.hour == 13 and now.minute < 30:                       # 17:00 Bakı — növbə ilə hype / tədbir
            get_news(auto_mode()); return
        get_news('event' if e['cmd'] == 'tedbir' else 'hype'); return
    if (e.get('data') or '').startswith('gt:'):
        g = e['data'][3:]
        if g == 'p': get_promo(); return                       # ⭐ Promo video
        if g == 'l': list_news(); return                       # 📋 Saytdakı xəbərlər
        if g == 'n': get_news(auto_mode()); return             # 📰 Xəbər (hype / tədbir növbə ilə)
        get_news('event' if g == 'e' else 'hype'); return
    if e.get('kind') == 'cmd': list_news(); return
    d0 = e.get('data') or ''
    if d0.startswith('ob:'):
        import outreach; outreach.on_cb(e); return
    if d0.startswith('vn:'): vn_start(e['chat_id']); return
    if d0.startswith('vc:'): vn_cat(e); return
    if d0.startswith('vs:'): vn_add(e); return
    if d0.startswith('vp:'): _, k_, c_ = d0.split(':', 2); vn_desc(e['chat_id'], e['message_id'], k_, c_); return
    if d0.startswith('vk:'): _, k_, c_ = d0.split(':', 2); vn_promo(e, k_, c_); return
    if d0.startswith('vq:'):
        import vadd
        drop(e['chat_id'], e['message_id'])
        say('🗑 Video promo bazasından silindi.' if vadd.remove_promo(d0[3:]) else 'ℹ️ Bu video promo bazasında artıq yoxdur.'); return
    if d0.startswith('vx:'):
        st = vload(); st['pending'].pop(d0[3:], None); vsave(st); drop(e['chat_id'], e['message_id']); return
    if d0.startswith('vr:'):
        import vadd
        drop(e['chat_id'], e['message_id']); say('⏳ Video yenidən yüklənir… ~2 dəqiqə')
        ok, err = vadd.retry(d0[3:])
        if ok: say('✅ Video yükləndi — saytda önizləmə yeniləndi və promo bazasına düşdü.'); return
        api('sendMessage', {'chat_id': e['chat_id'], 'parse_mode': 'HTML', 'text': f'⚠️ Yenə alınmadı: <code>{html.escape(err)[:200]}</code>',
                            'reply_markup': {'inline_keyboard': [[{'text': '🔁 Yenidən yüklə', 'callback_data': d0}]]}}); return
    if d0.startswith('vd:'):
        import vadd
        drop(e['chat_id'], e['message_id'])
        say('🗑 Video saytdan silindi.' if vadd.remove(d0[3:]) else 'ℹ️ Bu video saytda artıq yoxdur.'); return
    act, key = e['data'].split(':', 1)
    if act in ('dl', 'dy', 'dn'):
        if act != 'dl': drop(e['chat_id'], e['message_id'])  # təsdiq mesajını sil
        delete_flow(act, key, e['chat_id']); return
    path = find_draft(key)
    if not path: say('⚠️ Bu qaralama artıq yoxdur. Yeni xəbər üçün aşağıdakı «📰 Xəbər» düyməsini basın.'); return
    d = json.load(open(path, encoding='utf-8'))
    if d.get('status') in ('published', 'rejected'): return
    chat, mid, is_video = e['chat_id'], e['message_id'], e.get('video')

    def mark(status, markup=None):
        method = 'editMessageCaption' if is_video else 'editMessageText'
        body = {'chat_id': chat, 'message_id': mid, ('caption' if is_video else 'text'): caption(d, status), 'parse_mode': 'HTML'}
        if markup: body['reply_markup'] = markup
        try: api(method, body)
        except Exception as x: print('  ! edit:', x)

    if d.get('mode') == 'promo' and act == 'tx':  # mətni özün yaz
        m = api('sendMessage', {'chat_id': chat, 'reply_to_message_id': mid,
                                'text': '📝 Yeni mətni <b>bu mesaja cavab (reply)</b> olaraq yazın:', 'parse_mode': 'HTML',
                                'reply_markup': {'force_reply': True, 'input_field_placeholder': 'Yeni mətn…'}})
        d['text_prompt'] = m['message_id']; save(path, d); json.dump(st, open(STATE, 'w')); return
    if d.get('mode') == 'promo' and act in ('rw', 'nx', 'ph', 'pv'):  # promo: başqa növ / başqa video
        d['status'] = 'rejected'; save(path, d)
        drop(chat, mid)
        if act == 'pv': get_promo(kind=d.get('promo_kind'), exclude=d.get('clip'))
        else: get_promo()
        json.dump(st, open(STATE, 'w')); return
    if act == 'ok':
        import publish
        res = publish.publish(path); d = json.load(open(path, encoding='utf-8'))
        mark('✅ <b>Saytda paylaşıldı</b>' + (' · Instagram: ' + res['ig'] if res.get('ig') else ''), del_kb(d['slug']))
        send_tiktok(d)
    elif act == 'no':
        d['status'] = 'rejected'; save(path, d); mark('❌ <b>Ləğv edildi</b>')
    elif act == 'ph':  # şəkilsiz
        d['no_photo'] = True; save(path, d); resend(path, mid)
    elif act == 'rw':  # mətni yenidən yaz
        import write, collect
        text, _ = collect.article_text(d['source']['url'])
        it = {'source': d['source']['name'], 'url': d['source']['url'], 'title': d.get('source_title', d['title'])}
        j = write.rewrite(it, text or d['lead'])
        for k in ('title', 'description', 'category', 'lead', 'body', 'reel', 'ig_caption'):
            if j.get(k): d[k] = j[k]
        d['ig_caption'] = write.add_cta(d.get('ig_caption', ''), d.get('mode', 'hype'))
        d['tags'] = j.get('tags', d['tags'])[:6]; save(path, d); resend(path, mid)
    elif act == 'tt':  # başlığı özün yaz
        m = api('sendMessage', {'chat_id': chat, 'reply_to_message_id': mid,
                                'text': '✏️ Yeni başlığı <b>bu mesaja cavab (reply)</b> olaraq yazın:', 'parse_mode': 'HTML',
                                'reply_markup': {'force_reply': True, 'input_field_placeholder': 'Yeni başlıq…'}})
        d['title_prompt'] = m['message_id']; save(path, d)
    elif act == 'nx':  # başqa xəbər
        d['status'] = 'rejected'; save(path, d); mark('🔄 <b>Başqa xəbər axtarılır…</b>')
        import write
        try: write.main(1, 'event' if d.get('mode') in ('event', 'article') else 'hype')
        except SystemExit as x: say(f'⚠️ Başqa uyğun xəbər tapılmadı ({x})'); return
        send_new()
    json.dump(st, open(STATE, 'w'))


def prepare(p):
    """Reels-i hazırlayır və Instagram mətninə mahnının adını əlavə edir."""
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, 'reels.py'), p], check=True)
    f = os.path.basename(p)
    meta = os.path.join(HERE, 'out', f[:-5] + '.json'); tp = os.path.join(HERE, 'music', 'titles.json')
    if os.path.exists(meta) and os.path.exists(tp):
        tr = json.load(open(meta, encoding='utf-8')).get('track'); title = json.load(open(tp, encoding='utf-8')).get(tr or '')
        if title:
            d = json.load(open(p, encoding='utf-8')); d['ig_caption'] = d.get('ig_caption', '').split('\n\n🎵')[0] + f'\n\n🎵 {title}'; d['track'] = title
            save(p, d)


def send_new():
    """Hələ göndərilməmiş qaralamalar üçün Reels hazırlayır və Telegram-a göndərir."""
    dd = os.path.join(HERE, 'drafts')
    for f in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        p = os.path.join(dd, f)
        if not f.endswith('.json'): continue
        d = json.load(open(p, encoding='utf-8'))
        if d.get('status'): continue
        if d.get('mode') != 'promo': prepare(p)  # promo videosu artıq hazırdır
        send(p)


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    if len(sys.argv) > 1 and sys.argv[1] == 'send-new': topic('news'); send_new()
    if len(sys.argv) > 1 and sys.argv[1] == 'promo': topic('promo'); get_promo()
    if len(sys.argv) > 1 and sys.argv[1] == 'panel': panel()
    elif len(sys.argv) > 2 and sys.argv[1] == 'send': topic('news'); send(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == 'poll': poll()
    else: print(__doc__)
