# -*- coding: utf-8 -*-
"""Скорость страниц: лёгкие картинки и шрифты без блокировки показа.

Запуск из папки сайта:  python3 deploy/pages/speed.py
build.py запускает его сам в конце. Повторный запуск безопасен.
Делает на всех страницах:
  1. Фото в <img> -> WebP нескольких размеров (img/w/<имя>-<ширина>.webp) и srcset,
     браузер телефона берёт маленький файл. Скриншоты отзывов -> WebP того же размера.
     Ссылки на полные отзывы, превью ссылок og/ и разметка schema.org не меняются.
  2. Шрифты Google: вместо внешнего CSS, который задерживает показ страницы,
     те же правила @font-face прямо в странице и заранее загружаются 2 главных файла.
Внешний вид не меняется: те же фото, кадрирование, шрифты.
"""
import glob, os, re
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WIDTHS = (480, 640, 800, 1000)    # не шире исходного фото
LIMIT = {480: 24, 640: 36, 800: 48, 1000: 64}  # потолок веса, КБ: качество снижается, пока файл не уложится
Q = 74
SIZES = '(max-width: 720px) calc(100vw - 48px), 530px'
FONT_MARK = '<!-- шрифты: deploy/pages/speed.py -->'
FONT_LINKS = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*'
                        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\s*'
                        r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">')
FONT_BLOCK = re.compile(re.escape(FONT_MARK) + r'.*?' + re.escape('<!-- /шрифты -->'), re.S)
# Файлы с кириллицей, которые нужны первому экрану: Lora (заголовки) и Manrope (текст)
PRELOAD = ('https://fonts.gstatic.com/s/lora/v37/0QI6MX1D_JOuGQbT0gvTJPa787wsuxJFkq18ndeYxZ2JTg.woff2',
           'https://fonts.gstatic.com/s/manrope/v23/xn7gYHE41ni1AdIRggOxSvfedN62Zw.woff2')
THEME = ''  # блок оформления, передаёт build.py
FONTS_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts.css')


def webp(src, dst, width=None, q=Q):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return
    im = Image.open(src).convert('RGB')
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    top = LIMIT.get(width) or (LIMIT[1000] if width and width < 1000 else None)
    if not top:
        return im.save(dst, 'WEBP', quality=q, method=6)
    # пёстрые кадры (трава, ткань): чуть смягчаем мелкую рябь, она весит больше всего
    for pic, qs in ((im, (q, 66, 58)), (im.filter(ImageFilter.GaussianBlur(.6)), (62, 54, 46, 40))):
        for x in qs:
            pic.save(dst, 'WEBP', quality=x, method=4)
            if os.path.getsize(dst) <= top * 1024: return


def photo_set(name):
    """WebP-варианты фото img/<name>.jpg. Возвращает [(путь от img/, ширина)]."""
    src = os.path.join(ROOT, 'img', name + '.jpg')
    w0 = Image.open(src).width
    out = []
    for w in sorted({w for w in WIDTHS if w <= w0 and not (w > 800 and name.startswith('retrit'))} | ({w0} if w0 < WIDTHS[-1] else set())):
        rel = f'w/{name}-{w}.webp'
        webp(src, os.path.join(ROOT, 'img', rel), w)
        out.append((rel, w))
    return out


IMG = re.compile(r'<img\b[^>]*>')
SRC = re.compile(r'\ssrc="((?:\.\./)*)img/([^"]+)"')


def fix_img(tag):
    m = SRC.search(tag)
    if not m:
        return tag
    up, path = m[1], m[2]
    p = re.fullmatch(r'(?:w/)?([a-z0-9-]+?)(?:-\d{3,4})?\.(?:jpg|webp)', path)
    if p and os.path.exists(os.path.join(ROOT, 'img', p[1] + '.jpg')) and '/' not in p[1] and not p[1].startswith('diploma'):
        # фото: несколько ширин
        variants = photo_set(p[1])
        src = next((r for r, w in variants if w == 800), variants[-1][0])
        srcset = ', '.join(f'{up}img/{r} {w}w' for r, w in variants)
        tag = re.sub(r'\s(srcset|sizes)="[^"]*"', '', tag)
        tag = tag.replace(m[0], f' src="{up}img/{src}" srcset="{srcset}" sizes="{SIZES}"', 1)
        return tag
    r = re.fullmatch(r'(rev/r\d+-sm|diploma-sm)\.(?:jpg|webp)', path)
    if r:
        # скриншоты отзывов и диплом: тот же размер, формат WebP
        rel = r[1] + '.webp'
        webp(os.path.join(ROOT, 'img', r[1] + '.jpg'), os.path.join(ROOT, 'img', rel), q=80)
        return tag.replace(m[0], f' src="{up}img/{rel}"', 1)
    return tag


def fonts_block():
    css = open(FONTS_CSS, encoding='utf-8').read()
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s*\n\s*', '', css).replace(': ', ':').replace('; ', ';')
    pre = ''.join(f'<link rel="preload" href="{u}" as="font" type="font/woff2" crossorigin>\n' for u in PRELOAD)
    return (f'{FONT_MARK}\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n{pre}'
            f'<style>{css}</style>\n<!-- /шрифты -->')


def page(path):
    t0 = t = open(path, encoding='utf-8').read()
    t = IMG.sub(lambda m: fix_img(m[0]), t)
    # фон блока мастер-группы
    t = t.replace('img/group-bg.jpg)', 'img/w/group-bg-1600.webp)')
    blk = fonts_block()
    if FONT_MARK in t:
        t = FONT_BLOCK.sub(lambda m: blk, t, count=1)
    else:
        t, n = FONT_LINKS.subn(lambda m: blk, t, count=1)
        assert n == 1, path
    if THEME:
        t = re.sub(r'<!--theme-->.*?<!--/theme-->\n?', '', t, flags=re.S).replace('</head>', THEME + '</head>', 1)
    if t != t0:
        open(path, 'w', encoding='utf-8').write(t)
    return t != t0


def run():
    webp(os.path.join(ROOT, 'img', 'group-bg.jpg'), os.path.join(ROOT, 'img', 'w', 'group-bg-1600.webp'), 1600, q=70)
    pages = sorted(glob.glob(os.path.join(ROOT, 'index.html')) + glob.glob(os.path.join(ROOT, '*', 'index.html'))
                   + glob.glob(os.path.join(ROOT, 'ua', '*', 'index.html'))
                   + glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + glob.glob(os.path.join(ROOT, 'ua', 'blog', '*', 'index.html')))
    pages = [p for p in pages if '/deploy/' not in p and '/og/' not in p]
    changed = [os.path.relpath(p, ROOT) for p in pages if page(p)]
    print('скорость:', len(pages), 'страниц,', len(changed), 'изменено')


if __name__ == '__main__':
    run()
