# -*- coding: utf-8 -*-
"""Сборка страниц услуг (русская и украинская версии).

Запуск из папки сайта:  python3 deploy/pages/build.py
Тексты:   deploy/pages/texts_ru.py и texts_uk.py
Шаблон:   konsultaciya/index.html и ua/konsultaciya/index.html (шапка, стили, окно записи)
Делает:   12 страниц, меню и ссылки на старых 4 страницах, sitemap.xml, затем speed.py.
Повторный запуск безопасен.
"""
import html, json, os, re, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texts_ru, texts_uk

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = 'https://psykate.com.ua/'
DATE = '2026-12-18'
ORDER = ['konsultaciya', 'psiholog-dlya-pary', 'semejnye-rasstanovki', 'psiholog-vygoranie',
         'meditacii', 'master-gruppa', 'retrit', 'nastavnichestvo']
ANCHOR = {'psiholog-dlya-pary': '#svc-partner', 'semejnye-rasstanovki': '#svc-family',
          'master-gruppa': '#group', 'retrit': '#retreat', 'nastavnichestvo': '#mentor'}

L = {
 'ru': dict(T=texts_ru.PAGES, pre='', img='../img/', name='Екатерина Кузнецова', home='Главная', kons='Личная консультация', med='Медитации',
   hello='Здравствуйте, Екатерина! Хочу записаться: ', free='Бесплатное знакомство, 30 минут', freebook='Бесплатная консультация', how='Как это проходит',
   tag='психолог и трансформационный коуч', alt='Екатерина Кузнецова, психолог', faq='Частые вопросы', rel='Смотрите также', me='Кто ведёт', more='Подробнее обо мне',
   detail='Подробнее', services='Услуги',
   creds=[('i-graduation-cap','Диплом психолога','магистр психологии'),('i-sun','В практиках с 2013 года','духовные знания и психология'),
          ('i-messages-square','Консультации с 2017 года','личные и партнёрские'),('i-network','4 потока мастер-группы','обучение, практики и разборы')],
   burn='Психолог при выгорании', pair='Психолог для пары онлайн'),
 'uk': dict(T=texts_uk.PAGES, pre='ua/', img='../../img/', name='Катерина Кузнецова', home='Головна', kons='Особиста консультація', med='Медитації',
   hello='Вітаю, Катерино! Хочу записатися: ', free='Безкоштовне знайомство, 30 хвилин', freebook='Безкоштовна консультація', how='Як це проходить',
   tag='психолог і трансформаційний коуч', alt='Катерина Кузнецова, психолог', faq='Часті питання', rel='Дивіться також', me='Хто веде', more='Детальніше про мене',
   detail='Детальніше', services='Послуги',
   creds=[('i-graduation-cap','Диплом психолога','магістр психології'),('i-sun','У практиках з 2013 року','духовні знання та психологія'),
          ('i-messages-square','Консультації з 2017 року','особисті та партнерські'),('i-network','4 потоки майстер-групи','навчання, практики та розбори')],
   burn='Психолог при вигоранні', pair='Психолог для пари онлайн'),
}

CSS = '''/* страницы услуг: ссылки на них и общие блоки (deploy/pages/build.py) */
.k-more{display:inline-flex;align-items:center;gap:8px;margin-top:26px;color:var(--wine);font-weight:600;text-decoration:none}
.k-more:hover{text-decoration:underline;text-underline-offset:4px}
.k-more .svg{width:18px;height:18px;flex:none}
.dark .k-more{color:var(--champ)}
.calm .k-more,.sph-c .k-more{margin-top:18px}
.calm p a:not(.k-more),.p-hero .lead a{color:inherit;text-underline-offset:3px}
.card-btns{align-items:center}.card-btns .k-more,.cta .k-more{margin-top:0}.cta{align-items:center}
.fnav{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 22px;width:100%;max-width:900px}
.fnav a{padding:8px 0;color:var(--ivmut);text-decoration:none}
.fnav a:hover,.fnav a[aria-current]{color:var(--champ)}
.p-hero h1{font-size:clamp(38px,5vw,74px);line-height:1}
.p-hero .btn .svg{width:18px;height:18px}
.rel{margin-top:40px}
.rel b{display:block;font:500 21px/1.3 var(--serif);color:var(--head)}
.rel div{display:flex;flex-wrap:wrap;gap:10px 26px;margin-top:14px}
.rel .k-more{margin-top:0}
@media(max-width:560px){.rel div{flex-direction:column}.p-hero .btn .svg{display:none}}
'''
MARK = '/* страницы услуг:'

def ic(n): return f'<svg class="svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#{n}"/></svg>'
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)
def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:120]); return t.replace(a, b)
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
def label(l, s): return l['kons'] if s == 'konsultaciya' else l['T'][s]['menu']

def menu(l, cur, up, icons=True):
    """Ссылки на услуги. up: путь от страницы до главной этого языка, cur: текущая страница."""
    out = []
    for s in ORDER:
        if s == 'meditacii':
            out.append(f'<a href="{up}#svc-med">{l["med"]}</a>'); continue
        href, c = ('#top', ' aria-current="page"') if s == cur else (f'{up}{s}/', '')
        out.append(f'<a href="{href}"{c}>{label(l, s)}{" " + ic("i-arrow-up-right") if icons else ""}</a>')
    return ''.join(out)

def common(t, l, cur, up):
    """Меню, подвал и стили: одинаково на всех страницах."""
    t = re.sub(r'(<div class="dd-m">)\s*.*?\s*(</div>)', lambda m: m[1] + menu(l, cur, up) + m[2], t, count=1, flags=re.S)
    t = re.sub(r'(<div class="mnav-sub">).*?(</div>)', lambda m: m[1] + menu(l, cur, up) + m[2], t, count=1, flags=re.S)
    t = re.sub(r'\s*<nav class="fnav".*?</nav>', '', t, flags=re.S)
    t = one(t, '<footer class="ftr">\n  <div class="wrap">', f'<footer class="ftr">\n  <div class="wrap">\n    <nav class="fnav" aria-label="{l["services"]}">{menu(l, cur, up, False)}</nav>')
    # превью ссылки: снимок главного экрана этой страницы (deploy/pages/og.py)
    t, n = re.subn(r'(<meta property="og:image" content=")[^"]*', lambda m: f'{m[1]}{SITE}og/{"ua" if l["pre"] else "ru"}-{cur or "glavnaya"}.jpg', t)
    assert n == 1, n
    i = t.find(MARK)
    if i > 0: t = t[:i] + t[t.find('</style>', i):]
    return one(t, '</style>', CSS + '</style>')

def old_pages(lang):
    l = L[lang]; pre = l['pre']
    # главная
    p = pre + 'index.html'; t = common(rd(p), l, None, '')
    for s, a in ANCHOR.items(): t = t.replace(f'"{SITE}{pre}{a}"', f'"{SITE}{pre}{s}/"')
    def link(s, txt=None): return f'<a class="k-more" href="{s}/">{txt or l["detail"]} {ic("i-arrow-right")}</a>'
    def add(t, sec, s):
        i = t.index(sec)
        j = re.compile(r'<button class="btn[^>]*data-book=.*?</button>', re.S).search(t, i)
        if t[j.end():j.end() + 120].lstrip().startswith('<a class="k-more"'): return t
        return t[:j.start()] + j[0] + link(s) + t[j.end():]
    for sec, s in (('id="group"', 'master-gruppa'), ('id="retreat"', 'retrit'), ('id="mentor"', 'nastavnichestvo')): t = add(t, sec, s)
    for sec, s in (('id="svc-partner"', 'psiholog-dlya-pary'), ('id="svc-family"', 'semejnye-rasstanovki')):
        i = t.index(sec); j = re.compile(r'\n        (<button class="btn ghost".*?</button>)\n').search(t, i, t.index('<div class="card"', i))
        if j: t = t[:j.start()] + f'\n        <div class="card-btns">{j[1]}{link(s)}</div>\n' + t[j.end():]
    t = t.replace(f'<a class="btn ghost" href="#group">{l["detail"]}</a>', f'<a class="btn ghost" href="master-gruppa/">{l["detail"]}</a>')
    if '<div class="calm">' in t and 'class="k-more" href="psiholog-vygoranie/"' not in t:
        i = t.index('<div class="calm">'); j = t.index('</div>', i)
        t = t[:j].rstrip() + '\n      ' + link('psiholog-vygoranie', l['burn']) + '\n    ' + t[j:]
    wr(p, t)
    # личная консультация
    p = pre + 'konsultaciya/index.html'; t = common(rd(p), l, 'konsultaciya', '../')
    for s, a in ANCHOR.items(): t = t.replace(f'"{SITE}{pre}{a}"', f'"{SITE}{pre}{s}/"')
    arts = re.findall(r'<article class="sph-c">.*?</article>', t, re.S); assert len(arts) == 3
    for art, s, txt in ((arts[1], 'psiholog-dlya-pary', l['pair']), (arts[2], 'psiholog-vygoranie', l['burn'])):
        if 'k-more' not in art: t = t.replace(art, art.replace('</article>', f'  <a class="k-more" href="../{s}/">{txt} {ic("i-arrow-right")}</a>\n      </article>'))
    wr(p, t)

def schema(tpl, l, lang, s, d):
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S)[1])['@graph']
    person = next(x for x in g if x['@type'] == 'Person'); person.pop('makesOffer', None)
    url = f'{SITE}{l["pre"]}{s}/'; home = SITE + l['pre']; me = {'@id': person['@id']}
    out = [next(x for x in g if x['@type'] == 'WebSite'), person,
      {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': d['title'], 'description': d['desc'], 'inLanguage': lang,
       'datePublished': DATE, 'dateModified': DATE, 'author': me, 'mainEntity': {'@id': url + '#service'}},
      {'@type': 'Service', '@id': url + '#service', 'name': d['service'], 'alternateName': d['menu'], 'serviceType': d['service'], 'description': plain(d['lead']),
       'provider': me, 'areaServed': {'@type': 'Place', 'name': 'Онлайн, из любой точки мира' if lang == 'ru' else 'Онлайн, з будь-якої точки світу'},
       'availableLanguage': ['uk', 'ru'], 'url': url},
      {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': l['home'], 'item': home},
                                                     {'@type': 'ListItem', 'position': 2, 'name': d['menu'], 'item': url}]},
      {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in d['faq']]}]
    if s == 'retrit': out[3].pop('areaServed')
    return json.dumps({'@context': 'https://schema.org', '@graph': out}, ensure_ascii=False, separators=(',', ':'))

def img(l, pic, alt, size, extra):
    n, pos = pic
    return f'<img src="{l["img"]}w/{n}.webp" alt="{alt}" width="{size[0]}" height="{size[1]}" style="object-position:{pos}" {extra}>'
SIZE = {}
def size(n):
    if n not in SIZE:
        from PIL import Image
        src, dst = f'{ROOT}/img/{n}.jpg', f'{ROOT}/img/w/{n}.webp'
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im = Image.open(src).convert('RGB'); im.thumbnail((900, 1200)); im.save(dst, quality=80, method=6)
        SIZE[n] = Image.open(dst).size
    return SIZE[n]

def body(l, s, d):
    cta = d.get('cta')
    b1 = (f'<button class="btn champ" type="button" data-book="{d["book"]}">{cta} {ic("i-arrow-right")}</button>\n        <button class="btn line" type="button" data-book="{l["freebook"]}">{l["free"]}</button>'
          if cta else f'<button class="btn champ" type="button" data-book="{d["book"]}">{l["free"]} {ic("i-arrow-right")}</button>\n        <a class="btn line" href="#how">{l["how"]}</a>')
    b2 = f'<button class="btn" type="button" data-book="{d["book"]}">{cta or l["free"]}</button>'
    alt1 = d.get('alt1') or f'{l["alt"]}: {d["menu"][0].lower() + d["menu"][1:]}'
    if s == 'retrit': alt1 = 'Ретрит в Майами: медитация на природе' if l['pre'] == '' else 'Ретрит у Маямі: медитація на природі'
    alt2 = ('Участницы ретрита на практике у воды' if l['pre'] == '' else 'Учасниці ретриту на практиці біля води') if s == 'retrit' else l['name']
    tag = (l['name'], l['tag'])
    if s == 'retrit': tag = ('Ретрит в Майами', 'Форт-Лодердейл') if l['pre'] == '' else ('Ретрит у Маямі', 'Форт-Лодердейл')
    wa = 'https://wa.me/380503583550?text=' + quote(l['hello'] + d['book'][0].lower() + d['book'][1:], safe='')
    br = lambda n: f'<svg class="svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><use href="#b-{n.lower()}"/></svg> {n}'
    J = '\n'.join
    return f'''<main id="top">
<section class="hero p-hero">
  <div class="wrap">
    <div class="hero-name">
      <p class="kicker">{d["kicker"]}</p>
      <h1>{d["h1"]}</h1>
      <p class="role">{d["role"]}</p>
    </div>
    <div class="pic">
      <div class="glow"></div>
      <div class="frame"></div>
      <div class="photo">{img(l, d["pic"], alt1, size(d["pic"][0]), 'fetchpriority="high"')}</div>
      <div class="tag"><b>{tag[0]}</b>{tag[1]}</div>
    </div>
    <div class="hero-text">
      <p class="lead">{d["lead"]}</p>
      <div class="cta">
        {b1}
      </div>
      <div class="facts">
{J(f'        <div><b>{a}</b><span>{b}</span></div>' for a, b in d["facts"])}
      </div>
    </div>
  </div>
</section>

<section class="band know light alt" id="who">
  <div class="wrap">
    <h2>{d["who_h"]}</h2>
    <ul class="quotes">
{J(f'      <li>{x}</li>' for x in d["who"])}
    </ul>
    <div class="calm">
      <b>{d["note"][0]}</b>
      <p>{d["note"][1]}</p>
    </div>
  </div>
</section>

<section class="band way dark k-photo" id="inside">
  <div class="wrap">
    <h2>{d["in_h"]}</h2>
    <p class="lead">{d["in_lead"]}</p>
    <div class="pillars">
{J(f'      <div class="pill"><span class="ic">{ic(i)}</span><h3>{a}</h3><p>{b}</p></div>' for i, a, b in d["inside"])}
    </div>
  </div>
</section>

<section class="band first light" id="how">
  <div class="wrap">
    <div class="pic">
      <div class="frame"></div>
      <div class="photo">{img(l, d["pic2"], alt2, size(d["pic2"][0]), 'loading="lazy"')}</div>
    </div>
    <div>
      <h2>{d["how_h"]}</h2>
      <ol class="steps">
{J(f'        <li><div><b>{a}</b><span>{b}</span></div></li>' for a, b in d["steps"])}
      </ol>
      <div class="cta">{b2}</div>
    </div>
  </div>
</section>

<section class="band light alt" id="me">
  <div class="wrap k-me">
    <div>
      <h2>{l["me"]}</h2>
      <p class="lead">{d["me"]}</p>
      <a class="k-more" href="../#about">{l["more"]} {ic("i-arrow-right")}</a>
    </div>
    <ul class="creds">
{J(f'      <li><span class="ic">{ic(i)}</span><div><b>{a}</b><span>{b}</span></div></li>' for i, a, b in l["creds"])}
    </ul>
  </div>
</section>

<section class="band faq light" id="faq">
  <div class="wrap">
    <h2>{l["faq"]}</h2>
    <div>
{J(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(d["faq"]))}
      <div class="rel"><b>{l["rel"]}</b><div>{"".join(f'<a class="k-more" href="../{r}/">{label(l, r)} {ic("i-arrow-right")}</a>' for r in d["rel"])}</div></div>
    </div>
  </div>
</section>

<section class="band end dark" id="contact">
  <div class="wrap">
    <h2>{d["end_h"]}</h2>
    <p class="lead">{d["end"]}</p>
    <div class="msg">
      <a href="{wa}" target="_blank" rel="noopener">{br("WhatsApp")}</a>
      <a href="https://t.me/laskava_katya" target="_blank" rel="noopener">{br("Telegram")}</a>
      <a href="https://ig.me/m/laskava_kate" target="_blank" rel="noopener">{br("Instagram")}</a>
    </div>
  </div>
</section>

</main>'''

def build(lang):
    l = L[lang]; tpl = rd(l['pre'] + 'konsultaciya/index.html')
    sch = re.search(r'<script type="application/ld\+json">.*?</script>', tpl, re.S)[0]
    title0 = re.search(r'<title>(.*?)</title>', tpl)[1]; desc0 = re.search(r'name="description" content="(.*?)"', tpl)[1]
    for s, d in l['T'].items():
        head, rest = tpl.split('</head>', 1)
        head = head.replace(title0, d['title']).replace(desc0, d['desc'])
        head = re.sub(r'((?:href|content)="https://psykate\.com\.ua/(?:ua/)?)konsultaciya/', lambda m: m[1] + s + '/', head)
        head = one(head, sch, f'<script type="application/ld+json">{schema(tpl, l, lang, s, d)}</script>')
        rest = re.sub(r'<main id="top">.*?</main>', lambda m: body(l, s, d), rest, flags=re.S)
        rest = re.sub(r'(<div class="lang".*?</div>)', lambda m: m[1].replace('konsultaciya/', s + '/'), rest, count=1, flags=re.S)
        rest = re.sub(r"\n  // отзывы: карусель.*?(?=\n  // плавное появление)|\n  // відгуки: карусель.*?(?=\n  // плав)", '', rest, flags=re.S)
        wr(f'{l["pre"]}{s}/index.html', common(head + '</head>' + rest, l, s, '../'))

def sitemap():
    u = []
    for s in [''] + [x + '/' for x in ORDER if x != 'meditacii']:
        alt = ''.join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{p}{s}"/>\n' for h, p in (('ru', ''), ('uk', 'ua/'), ('x-default', '')))
        for p in ('', 'ua/'): u.append(f'  <url>\n    <loc>{SITE}{p}{s}</loc>\n    <lastmod>{DATE}</lastmod>\n{alt}  </url>\n')
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(u) + '</urlset>\n')

for lang in ('ru', 'uk'): old_pages(lang)
for lang in ('ru', 'uk'): build(lang)
sitemap()
import speed; speed.run()  # лёгкие картинки и шрифты (deploy/pages/speed.py)
print('готово')
