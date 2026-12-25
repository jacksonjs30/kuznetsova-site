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
import texts_ru, texts_uk, blog

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = 'https://psykate.com.ua/'
DATE = '2026-12-25'
ORDER = ['konsultaciya', 'psiholog-dlya-pary', 'semejnye-rasstanovki', 'psiholog-vygoranie',
         'meditacii', 'master-gruppa', 'retrit', 'nastavnichestvo']
ANCHOR = {'psiholog-dlya-pary': '#svc-partner', 'semejnye-rasstanovki': '#svc-family',
          'master-gruppa': '#group', 'retrit': '#retreat', 'nastavnichestvo': '#mentor'}

L = {
 'ru': dict(T=texts_ru.PAGES, pre='', img='../img/', name='Екатерина Кузнецова', home='Главная', kons='Личная консультация', med='Медитации',
   hello='Здравствуйте, Екатерина! Хочу записаться: ', free='Бесплатное знакомство, 30 минут', freebook='Бесплатная консультация', how='Как это проходит',
   tag='психолог и трансформационный коуч', alt='Екатерина Кузнецова, психолог', faq='Частые вопросы', rel='Смотрите также', me='Кто ведёт', more='Подробнее обо мне',
   detail='Подробнее', services='Услуги',
   creds=[('i-graduation-cap','Диплом психолога','магистр психологии'),('i-sun','В практиках с 2013 года','психология и духовные знания'),
          ('i-messages-square','Консультации','лично и в паре'),('i-network','4 потока мастер-группы','лекции, практики и живые разборы')],
   burn='Психолог при выгорании', pair='Психолог для пары онлайн'),
 'uk': dict(T=texts_uk.PAGES, pre='ua/', img='../../img/', name='Катерина Кузнецова', home='Головна', kons='Особиста консультація', med='Медитації',
   hello='Вітаю, Катерино! Хочу записатися: ', free='Безкоштовне знайомство, 30 хвилин', freebook='Безкоштовна консультація', how='Як це проходить',
   tag='психолог і трансформаційний коуч', alt='Катерина Кузнецова, психолог', faq='Часті питання', rel='Дивіться також', me='Хто веде', more='Детальніше про мене',
   detail='Детальніше', services='Послуги',
   creds=[('i-graduation-cap','Диплом психолога','магістр психології'),('i-sun','У практиках з 2013 року','психологія та духовні знання'),
          ('i-messages-square','Консультації','особисто і в парі'),('i-network','4 потоки майстер-групи','лекції, практики та живі розбори')],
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
.ftr{border-top:0;background:radial-gradient(70% 90% at 12% 0,#1C4B4D 0,rgba(28,75,77,0) 70%),#123335;font-size:15px}
.ftr .wrap{display:grid;grid-template-columns:1.35fr 1fr 1.15fr 1fr;gap:44px 48px;align-items:start;justify-content:stretch;padding-block:76px 30px}
.f-logo{display:flex;align-items:center;gap:14px;color:var(--ivory);text-decoration:none;font:500 21px/1.15 var(--serif)}
.f-logo small{display:block;margin-top:6px;font:400 13px/1.35 var(--sans);color:var(--ivmut)}
.flm{width:52px;height:52px;flex:none}
.f-me p,.f-go p{margin:20px 0 0;line-height:1.6;max-width:320px}
.f-go p{margin:0 0 18px}
.f-ig{display:inline-flex;align-items:center;gap:14px;margin-top:24px;padding:12px 22px 12px 14px;border-radius:18px;border:1px solid rgba(216,160,132,.32);background:rgba(216,160,132,.07);color:var(--ivmut);text-decoration:none;font-size:13px;line-height:1.35;transition:border-color .25s,background .25s}
.f-ig:hover{border-color:var(--champ);background:rgba(216,160,132,.14)}
.f-ig .svg{width:30px;height:30px;color:var(--champ);flex:none}
.f-ig b{display:block;font-size:16px;font-weight:600;color:var(--ivory)}
.ftr .soc{margin-top:16px;gap:10px}.ftr .soc a{width:44px;height:44px}.ftr .soc .svg{width:19px;height:19px}
.f-col{display:flex;flex-direction:column;align-items:flex-start}
.f-col>b{margin-bottom:14px;font:600 13px/1.2 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--champ)}
.f-col>a{padding:7px 0;line-height:1.4;color:var(--ivmut);text-decoration:none}
.f-col>a:hover,.f-col>a[aria-current]{color:var(--champ)}
.f-col .f-all{display:inline-flex;align-items:center;gap:8px;margin-top:6px;color:var(--ivory);font-weight:600}
.f-all .svg{width:17px;height:17px}
.f-go .btn{margin-bottom:12px}
.f-end{grid-column:1/-1;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 28px;margin-top:12px;padding-top:24px;border-top:1px solid rgba(216,160,132,.16);font-size:13px}
@media(max-width:1100px){.ftr .wrap{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.ftr .wrap{gap:40px 22px;padding-block:56px 26px}.f-me,.f-go{grid-column:1/-1}.f-go p{max-width:none}.f-col>a{padding:9px 0}.f-go .btn{width:100%}}
.askbar{position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:45;display:none;align-items:center;gap:8px;padding:7px 8px 7px 18px;border-radius:999px;border:1px solid rgba(216,160,132,.38);background:#1C4B4D;color:var(--ivory);box-shadow:0 14px 34px -12px rgba(16,40,42,.7);transform:translateY(calc(100% + 24px));visibility:hidden;transition:transform .35s,visibility .35s}
.askbar.on{transform:none;visibility:visible}
.askbar p{margin:0 auto 0 0;line-height:1.25;white-space:nowrap}.askbar b{display:block;font:500 17px/1.2 var(--serif)}.askbar p span{font-size:12.5px;color:var(--ivmut)}
.askbar a{display:grid;place-items:center;width:44px;height:44px;flex:none;border-radius:50%;background:rgba(216,160,132,.15);color:var(--ivory)}
.askbar a span{display:none}.askbar .svg{width:21px;height:21px}
@media(max-width:1100px){.askbar{display:flex}}
@media(max-width:360px){.askbar{gap:5px;padding-left:15px}.askbar a{width:40px;height:40px}.askbar b{font-size:15.5px}.askbar p span{font-size:11.5px}}
@media(min-width:700px) and (max-width:1100px){.askbar{left:auto;right:20px;bottom:20px;gap:10px}.askbar p{margin-right:18px}}
.p-hero h1{font-size:clamp(38px,5vw,74px);line-height:1}
.p-hero .btn .svg{width:18px;height:18px}
.rel{margin-top:40px}
.rel b{display:block;font:500 21px/1.3 var(--serif);color:var(--head)}
.rel div{display:flex;flex-wrap:wrap;gap:10px 26px;margin-top:14px}
.rel .k-more{margin-top:0}
@media(max-width:560px){.rel div{flex-direction:column}.p-hero .btn .svg{display:none}}
'''
MARK = '/* страницы услуг:'
THEME = '<!--theme--><style>' + re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'theme.css'), encoding='utf-8').read(), flags=re.S)) + '</style><!--/theme-->\n'
FOOT = {
 'ru': dict(about='Помогаю услышать себя и выйти из круга, в котором всё повторяется. Онлайн, на русском и украинском.', ig='Мой Instagram', blog='Блог', all='Все статьи',
   go='Познакомимся?', gop='30 минут онлайн. Просто поговорим, бесплатно и без обязательств.', me='Обо мне', care='Материалы сайта не заменяют консультацию врача или психотерапевта.'),
 'uk': dict(about='Допомагаю почути себе і вийти з кола, у якому все повторюється. Онлайн, українською та російською.', ig='Мій Instagram', blog='Блог', all='Усі статті',
   go='Познайомимося?', gop='30 хвилин онлайн. Просто поговоримо, безкоштовно і без зобов’язань.', me='Про мене', care='Матеріали сайту не замінюють консультацію лікаря чи психотерапевта.'),
}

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

def footer(l, lang, cur, up):
    """Подвал: кто это, соцсети, услуги, статьи, контакты."""
    F = FOOT[lang]
    br = lambda n: f'<svg class="svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><use href="#b-{n}"/></svg>'
    ext = 'target="_blank" rel="noopener"'
    here = lambda a: ' aria-current="page"' if cur == 'blog/' + a['slug'] else ''
    arts = ''.join(f'<a href="{up}blog/{a["slug"]}/"{here(a)}>{blog.FOOT[a["slug"]][lang]}</a>' for a in blog.footer_articles())
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="f-me">
      <a class="f-logo" href="{up or '#top'}"><svg class="flm" viewBox="0 0 512 512" aria-hidden="true"><use href="#lm"/></svg><span>{l["name"]}<small>{l["tag"]}</small></span></a>
      <p>{F["about"]}</p>
      <a class="f-ig" href="https://www.instagram.com/laskava_kate/" {ext}>{br("instagram")}<span><b>@laskava_kate</b>{F["ig"]}</span></a>
      <div class="soc"><a href="https://t.me/laskava_katya" {ext} aria-label="Telegram">{br("telegram")}</a><a href="https://wa.me/380503583550" {ext} aria-label="WhatsApp">{br("whatsapp")}</a></div>
    </div>
    <nav class="f-col" aria-label="{l["services"]}"><b>{l["services"]}</b>{menu(l, cur, up, False)}</nav>
    <nav class="f-col" aria-label="{F["blog"]}"><b>{F["blog"]}</b>{arts}<a class="f-all" href="{up}blog/">{F["all"]} {ic("i-arrow-right")}</a></nav>
    <div class="f-col f-go"><b>{F["go"]}</b><p>{F["gop"]}</p><button class="btn champ" type="button" data-book="{l["freebook"]}">{l["freebook"]}</button><a href="{up}#about">{F["me"]}</a><a href="{up}#faq">{l["faq"]}</a></div>
    <div class="f-end"><span>© 2026 {l["name"]}</span><span>{F["care"]}</span></div>
  </div>
</footer>'''

# «Напишите мне»: карточка под содержанием статьи (компьютер) и плашка внизу экрана (телефон, все страницы)
ASK = {
 'ru': dict(h='Напишите мне лично', p='Можно одной фразой, как есть. Отвечу сама.', bar='Напишите мне', small='Отвечу сама',
            hi='Здравствуйте, Екатерина! Хочу задать вопрос.', art='Здравствуйте, Екатерина! У меня вопрос по статье «{}».'),
 'uk': dict(h='Напишіть мені особисто', p='Можна однією фразою, як є. Відповім сама.', bar='Напишіть мені', small='Відповім сама',
            hi='Вітаю, Катерино! Хочу поставити запитання.', art='Вітаю, Катерино! Маю запитання щодо статті «{}».'),
}
ASK_JS = """<script>
{
  // плашка видна после первого экрана и прячется там, где кнопки связи уже есть на странице
  const bar = document.querySelector('.askbar'), seen = new Set();
  const upd = () => { const on = scrollY > innerHeight * .7 && !seen.size; bar.classList.toggle('on', on); bar.inert = !on; };
  const io = new IntersectionObserver((es) => { es.forEach((e) => seen[e.isIntersecting ? 'add' : 'delete'](e.target)); upd(); });
  document.querySelectorAll('#contact,.ftr,.b-cta').forEach((e) => io.observe(e));
  addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
}
</script>"""
def ask_links(lang, cur):
    k = ASK[lang]; art = blog.BY.get((cur or '').replace('blog/', '', 1)) if (cur or '').startswith('blog/') else None
    text = k['art'].format(plain(art[lang]['h1'])) if art else k['hi']
    urls = (('WhatsApp', 'https://wa.me/380503583550?text=' + quote(text, safe='')), ('Telegram', 'https://t.me/laskava_katya'), ('Instagram', 'https://ig.me/m/laskava_kate'))
    return ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg class="svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><use href="#b-{n.lower()}"/></svg><span>{n}</span></a>' for n, u in urls)
def ask_card(lang, cur):
    k = ASK[lang]
    return f'<div class="askcard"><b>{k["h"]}</b><p>{k["p"]}</p><div>{ask_links(lang, cur)}</div></div>'
def ask_bar(lang, cur):
    k = ASK[lang]
    return f'<!--ask--><aside class="askbar" aria-label="{k["bar"]}" inert><p><b>{k["bar"]}</b><span>{k["small"]}</span></p>{ask_links(lang, cur)}</aside>\n{ASK_JS}<!--/ask-->'

def common(t, l, cur, up):
    """Меню, подвал и стили: одинаково на всех страницах. Оформление лежит в theme.css, его блок ставит speed.py последним."""
    t = re.sub(r'<!--theme-->.*?<!--/theme-->\n?', '', t, flags=re.S)
    t = re.sub(r'(<div class="dd-m">)\s*.*?\s*(</div>)', lambda m: m[1] + menu(l, cur, up) + m[2], t, count=1, flags=re.S)
    t = re.sub(r'(<div class="mnav-sub">).*?(</div>)', lambda m: m[1] + menu(l, cur, up) + m[2], t, count=1, flags=re.S)
    # превью ссылки: снимок главного экрана этой страницы (deploy/pages/og.py)
    t, n = re.subn(r'(<meta property="og:image" content=")[^"]*', lambda m: f'{m[1]}{SITE}og/{"ua" if l["pre"] else "ru"}-{(cur or "glavnaya").replace("/", "-")}.jpg', t)
    assert n == 1, n
    # в меню «Блог» вместо «Вопросов» (решение владельца 24.12.2026); сам блок вопросов на страницах остаётся
    lang = 'uk' if l['pre'] else 'ru'
    now = ' aria-current="page"' if cur == 'blog' else ''
    link = f'<a class="blog-l" href="{up}blog/"{now}>{blog.BLOG[lang]["menu"]}</a>'
    k = t.index('<main id="top">'); h = t[:k]
    if '#faq">' in h: h = re.sub(r'\s*<a class="blog-l"[^>]*>.*?</a>', '', h)
    h, n = re.subn(r'<a class="blog-l"[^>]*>.*?</a>|<a href="[^"]*#faq">.*?</a>', lambda m: link, h)
    assert n == 2, n
    t = h + t[k:]
    t, n = re.subn(r'<footer class="ftr">.*?</footer>', lambda m: footer(l, lang, cur, up), t, flags=re.S)
    assert n == 1, n
    t = re.sub(r'\n?<!--ask-->.*?<!--/ask-->', '', t, flags=re.S)
    i = t.rfind('</body>'); t = t[:i].rstrip() + '\n' + ask_bar(lang, cur) + '\n' + t[i:]
    i = t.find(MARK)
    if i > 0: t = t[:i] + t[t.find('</style>', i):]
    i = t.rfind('</style>')  # последний блок: основной; раньше стоит блок шрифтов (speed.py)
    return t[:i] + CSS + t[i:]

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
    t = re.sub(r'\s*<div class="rel b-rel">.*?</div></div>', '', t, flags=re.S)
    i = t.index('</details>\n    </div>', t.index('id="faq"')) + len('</details>')
    wr(p, t[:i] + '\n      ' + blog.rel_block(lang, 'konsultaciya', '../') + t[i:])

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

# что на фото: подпись alt (рус., укр.), имя = файл img/<имя>.jpg
ALT = {
    'psiholog-ekaterina-kuznecova-konsultaciya': ('Психолог Екатерина Кузнецова на диване с блокнотом и ручкой', 'Психолог Катерина Кузнецова на дивані з блокнотом і ручкою'),
    'psiholog-ekaterina-kuznecova-onlajn': ('Екатерина Кузнецова ведёт онлайн-консультацию за ноутбуком', 'Катерина Кузнецова веде онлайн-консультацію за ноутбуком'),
    'psiholog-ekaterina-kuznecova-kreslo': ('Психолог Екатерина Кузнецова делает записи в блокноте', 'Психолог Катерина Кузнецова робить записи в блокноті'),
    'psiholog-ekaterina-kuznecova-za-stolom': ('Психолог Екатерина Кузнецова за столом с блокнотом и кофе', 'Психолог Катерина Кузнецова за столом із блокнотом і кавою'),
    'psiholog-ekaterina-kuznecova-razgovor': ('Екатерина Кузнецова, психолог, внимательно слушает', 'Катерина Кузнецова, психолог, уважно слухає'),
    'psiholog-ekaterina-kuznecova-kofejnya': ('Психолог Екатерина Кузнецова в кафе с блокнотом', 'Психолог Катерина Кузнецова в кафе з блокнотом'),
    'psiholog-ekaterina-kuznecova-kniga': ('Екатерина Кузнецова читает книгу за столиком кафе', 'Катерина Кузнецова читає книжку за столиком кафе'),
    'psiholog-ekaterina-kuznecova-latte': ('Психолог Екатерина Кузнецова за столиком с чашкой латте', 'Психолог Катерина Кузнецова за столиком із чашкою лате'),
    'psiholog-ekaterina-kuznecova-terrasa': ('Екатерина Кузнецова, психолог и наставник, на террасе кафе', 'Катерина Кузнецова, психолог і наставниця, на терасі кафе'),
    'psiholog-ekaterina-kuznecova-divan': ('Психолог Екатерина Кузнецова с ноутбуком на диване', 'Психолог Катерина Кузнецова з ноутбуком на дивані'),
    'psiholog-ekaterina-kuznecova-vzglyad': ('Психолог Екатерина Кузнецова за рабочим столом с ноутбуком', 'Психолог Катерина Кузнецова за робочим столом із ноутбуком'),
    'psiholog-ekaterina-kuznecova-solnce': ('Психолог Екатерина Кузнецова в солнечном свете', 'Психолог Катерина Кузнецова в сонячному світлі'),
    'psiholog-ekaterina-kuznecova-zapisi': ('Екатерина Кузнецова готовится к консультации и пишет в блокноте', 'Катерина Кузнецова готується до консультації та пише в блокноті'),
    'retrit-majami-meditaciya': ('Ретрит в Майами: медитация на природе', 'Ретрит у Маямі: медитація на природі'),
    'retrit-majami-praktika': ('Участницы ретрита в Майами на практике у воды', 'Учасниці ретриту в Маямі на практиці біля води'),
}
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
    alt2 = ALT[d['pic2'][0]][l['pre'] != '']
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
      <div class="rel"><b>{l["rel"]}</b><div>{"".join(f'<a class="k-more" href="../{r}/">{label(l, r)} {ic("i-arrow-right")}</a>' for r in d["rel"])}</div></div>{blog.rel_block("uk" if l["pre"] else "ru", s, "../")}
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
    pics = lambda p: ''.join(f'    <image:image><image:loc>{SITE}{x}</image:loc></image:image>\n' for x in dict.fromkeys(re.findall(r'<img[^>]* src="(?:\.\./)*(img/w/(?:psiholog|retrit)[^"]+)"', rd(p + 'index.html'))))
    for s, day in [('', DATE)] + [(x + '/', DATE) for x in ORDER if x != 'meditacii'] + blog.sitemap_items():
        alt = ''.join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{p}{s}"/>\n' for h, p in (('ru', ''), ('uk', 'ua/'), ('x-default', '')))
        for p in ('', 'ua/'): u.append(f'  <url>\n    <loc>{SITE}{p}{s}</loc>\n    <lastmod>{day}</lastmod>\n{alt}{pics(p + s)}  </url>\n')
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(u) + '</urlset>\n')

for lang in ('ru', 'uk'): old_pages(lang)
for lang in ('ru', 'uk'): build(lang)
for lang in ('ru', 'uk'): blog.build(sys.modules[__name__], lang)
blog.llms(sys.modules[__name__])
import speed; speed.THEME = THEME; speed.run()  # лёгкие картинки и шрифты (deploy/pages/speed.py)
sitemap()  # после speed: в карте адреса фото со страниц
print('готово')
