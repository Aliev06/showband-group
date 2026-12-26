"""Ana səhifənin JS ilə qurulan bloklarını (xidmətlər, paketlər, kliplər, komanda, rəylər, addımlar, forma)
hazır HTML kimi index.html-ə yazır — Google, Yandex, Bing və AI axtarışları JS işlətmədən də bütün mətni görsün.

İş prinsipi: səhifəni brauzerdə (AZ dilində) açır, JS-in qurduğu HTML-i götürür və
<!--pre:ID-->…<!--/pre:ID--> markerləri arasına yazır. Brauzerdə JS yenə də işləyir (dil dəyişmək üçün).

İşlətmə: python3 news/prerender.py   (SV/PK/RV/TM/CL massivləri dəyişəndən sonra)
Tələb: pip install playwright && playwright install chromium (və ya hazır Chromium)
"""
import os, re, sys, threading, http.server, socketserver, functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
IDS = ['svc', 'pl', 'alb', 'clips', 'team', 'rv', 'steps', 'ftype', 'fpk']


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=ROOT)
    srv = socketserver.TCPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    from playwright.sync_api import sync_playwright
    src = open(INDEX, encoding='utf-8').read()
    # boş konteynerlərə marker qoy (ilk dəfə)
    for i in IDS:
        if f'<!--pre:{i}-->' in src: continue
        m = re.search(r'(<(div|select)\b[^>]*\bid="%s"[^>]*>)\s*(</\2>)' % i, src)
        if not m:
            print('  ! tapılmadı / boş deyil:', i); continue
        src = src[:m.start()] + m.group(1) + f'<!--pre:{i}--><!--/pre:{i}-->' + m.group(3) + src[m.end():]
    open(INDEX, 'w', encoding='utf-8').write(src)

    srv = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1280, 'height': 900})
        pg.route(re.compile(r'googletagmanager|workers\.dev|fonts\.g'), lambda r: r.fulfill(body='{}'))
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html')
        pg.evaluate("try{localStorage.removeItem('sb_lang')}catch(e){}")
        pg.reload(); pg.wait_for_timeout(800)
        html = pg.evaluate("ids => { const o = {}; ids.forEach(i => { const e = document.getElementById(i); if (e) o[i] = e.innerHTML }); return o }", IDS)
        # RU / EN ana səhifələri üçün (news/home_i18n.py istifadə edir): bloklar, data-i mətnləri, placeholder-lər
        i18n = {}
        base = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
        for lang in ('ru', 'en'):
            body = src.replace('<html lang="az">', f'<html lang="az" data-lang="{lang}">', 1)
            pg.unroute('**/index.html*')
            pg.route('**/index.html*', lambda r, *_a, b=body: r.fulfill(body=b, content_type='text/html; charset=utf-8'))
            pg.goto(base + '?pre=' + lang); pg.wait_for_timeout(800)
            i18n[lang] = pg.evaluate('''([l, ids]) => { const o = {pre: {}, i: {}, ph: {}};
                ids.forEach(i => { const e = document.getElementById(i); if (e) o.pre[i] = e.innerHTML });
                document.querySelectorAll('[data-i]').forEach(e => { o.i[e.dataset.i] = e.innerHTML });
                document.querySelectorAll('[data-ph]').forEach(e => { o.ph[e.dataset.ph] = e.placeholder });
                return o }''', [lang, IDS])
        b.close()
    srv.shutdown()

    for i, h in html.items():
        a, z = f'<!--pre:{i}-->', f'<!--/pre:{i}-->'
        if a not in src: continue
        h = re.sub(r'<!--/?pre:[a-z]+-->', '', h)
        src = src[:src.index(a) + len(a)] + h + src[src.index(z):]
    open(INDEX, 'w', encoding='utf-8').write(src)
    import json
    for d in i18n.values():
        for k in d['pre']: d['pre'][k] = re.sub(r'<!--/?pre:[a-z]+-->', '', d['pre'][k])
    json.dump(i18n, open(os.path.join(ROOT, 'news', 'home_i18n.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import home_i18n; home_i18n.build()
    except Exception as e: print('home_i18n:', e)
    print('prerender:', ', '.join(f'{k} {len(v)}' for k, v in html.items()))


if __name__ == '__main__':
    main()
