# -*- coding: utf-8 -*-
"""Превью ссылок (og:image): снимок главного экрана каждой страницы.

Запуск из папки сайта:  python3 deploy/pages/og.py  (только блог: добавить --blog)
Нужны Google Chrome и Pillow. Результат: og/<ru|ua>-<страница>.jpg, 1200x630.
Запускать после изменения текста или фото на главном экране.
Адреса картинок в страницы подставляет deploy/pages/build.py.
Счётчики при съёмке отключены. Обрезанное снизу (подпись на фото, цифры, вторая кнопка услуг) скрыто.
"""
import functools, http.server, io, os, re, subprocess, sys, tempfile, threading
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texts_blog

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SLUGS = ['', 'konsultaciya', 'psiholog-dlya-pary', 'semejnye-rasstanovki', 'psiholog-vygoranie',
         'master-gruppa', 'retrit', 'nastavnichestvo', 'blog'] + [f'blog/{a["slug"]}' for a in texts_blog.ARTICLES]
CSS = ('<style>*{animation:none!important;transition:none!important}.hero{border-radius:0}'
       '.hero .wrap{padding-top:34px}.hero-name{padding-top:4px}.kicker{margin-bottom:16px}.role{margin-top:14px}'
       '.hero .lead{margin-top:20px}.cta{margin-top:24px}.tag,.facts,.p-hero .btn.line{display:none}</style></head>')

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        p = self.translate_path(self.path)
        if os.path.isdir(p) and os.path.exists(os.path.join(p, 'index.html')):
            t = open(os.path.join(p, 'index.html'), encoding='utf-8').read()
            t = t.replace('https://www.googletagmanager.com/', 'about:blank#').replace('</head>', CSS, 1).encode()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(t))); self.end_headers()
            return io.BytesIO(t)
        return super().send_head()

if __name__ == '__main__':
    if '--blog' in sys.argv:  # только страницы блога
        sys.argv.remove('--blog'); SLUGS = [x for x in SLUGS if x.startswith('blog')]
    langs = [('ru', ''), ('ua', 'ua/')]
    for x in ('ru', 'ua'):  # один язык: --ru или --ua, удобно запускать параллельно
        if '--' + x in sys.argv: sys.argv.remove('--' + x); langs = [y for y in langs if y[0] == x]
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'og')
    os.makedirs(out, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as tmp:
        for lang, pre in langs:
            for s in SLUGS:
                png = os.path.join(tmp, 's.png')
                if os.path.exists(png): os.remove(png)
                subprocess.run([CHROME, '--headless=new', f'--user-data-dir={tmp}/p', '--no-first-run', '--hide-scrollbars',
                    '--window-size=1200,630', '--force-device-scale-factor=2', '--virtual-time-budget=6000', f'--screenshot={png}',
                    f'http://127.0.0.1:{srv.server_port}/{pre}{s + "/" if s else ""}'], check=True, capture_output=True, timeout=90)
                im = Image.open(png).convert('RGB').resize((1200, 630), Image.LANCZOS)
                dst = os.path.join(out, f'{lang}-{(s or "glavnaya").replace("/", "-")}.jpg')
                im.save(dst, quality=86, optimize=True, progressive=True)
                print(os.path.basename(dst), os.path.getsize(dst) // 1024, 'КБ')
