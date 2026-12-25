# -*- coding: utf-8 -*-
"""Блог: списки /blog/ и /ua/blog/ и страницы статей. Вызывает build.py, тексты в texts_blog.py."""
import json, re
from datetime import date
from urllib.parse import quote
import texts_blog

ARTICLES, BLOG, TOPICS = texts_blog.ARTICLES, texts_blog.BLOG, texts_blog.TOPICS
BY = {a['slug']: a for a in ARTICLES}
# статьи в подвале каждой страницы, короткие названия
FOOT = {
 'emocionalnoe-vygoranie': dict(ru='Эмоциональное выгорание', uk='Емоційне вигорання'),
 'separaciya-ot-roditelej': dict(ru='Сепарация от родителей', uk='Сепарація від батьків'),
 'kak-povysit-samoocenku': dict(ru='Как повысить самооценку', uk='Як підвищити самооцінку'),
 'lichnye-granicy': dict(ru='Личные границы', uk='Особисті кордони'),
 'sozavisimye-otnosheniya': dict(ru='Созависимые отношения', uk='Співзалежні стосунки'),
 'rasstanovki-po-hellingeru': dict(ru='Расстановки по Хеллингеру', uk='Розстановки за Хеллінгером'),
}
MONTHS = {'ru': 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split(),
          'uk': 'січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня'.split()}
# широкое фото на первом экране блога
WIDE = {'ru': 'Практика в кругу на ретрите Екатерины Кузнецовой', 'uk': 'Практика в колі на ретриті Катерини Кузнецової'}
CSS = '''/* блог (deploy/pages/blog.py) */
.b-hero .wrap{grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr)}
.b-hero h1{font-size:clamp(34px,4.3vw,60px);line-height:1.06}
.b-hero .pic{max-width:360px}

.b-list-hero h1{font-size:clamp(40px,5.4vw,76px)}
.b-list-hero .wrap{grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr)}
.b-list-hero .pic{max-width:none}
.b-hero .wrap{padding-bottom:clamp(36px,4vw,56px)}
.b-hero+.band{padding-top:clamp(36px,4vw,56px)}
@media(min-width:901px){.b-hero .pic{align-self:stretch}.b-hero .photo{height:100%;min-height:430px;aspect-ratio:auto}.b-hero .photo img{height:100%;object-fit:cover}.b-hero .hero-name{padding-top:0}}
.b-list-hero .lead{text-wrap:pretty}
.b-wide{margin-top:34px;border-radius:28px;overflow:hidden}
.b-wide img{display:block;width:100%;height:auto;aspect-ratio:35/18;object-fit:cover}
.b-meta{display:flex;flex-wrap:wrap;align-items:center;gap:14px 22px;margin-top:28px}
.b-meta img{display:none;width:60px;height:60px;border-radius:50%;object-fit:cover;margin-right:-8px}
.b-by b{display:block;font:500 21px/1.25 var(--serif);color:var(--head)}
.b-by span{display:block;margin-top:3px;font-size:16px;line-height:1.4;font-weight:500;color:var(--main)}
.b-min{display:inline-flex;align-items:center;gap:7px;flex:none;padding:8px 14px 8px 11px;border-radius:99px;background:#EADCCB;color:var(--main);font-size:15px;line-height:1.2;font-weight:600;white-space:nowrap}
.b-min svg{width:17px;height:17px;flex:none}
@media(max-width:900px){.b-meta img{display:block}}
.kicker a{color:inherit;text-decoration:none}.kicker a:hover{text-decoration:underline;text-underline-offset:5px}
.b-art .wrap{max-width:820px}
.b-short{padding:28px 30px;border-radius:24px;border:1px solid var(--line);background:var(--card);box-shadow:var(--shadow);font-size:19px;line-height:1.6}
.b-short b{display:block;font:500 22px/1.25 var(--serif);color:var(--head);margin-bottom:8px}
.b-toc{margin:34px 0 0;padding:0 0 0 2px}
.b-toc b{font:600 13px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.b-toc a{display:block;padding:9px 0;color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line)}
.b-toc a:hover{color:var(--wine)}
.b-txt{font-size:18px;line-height:1.72;margin-top:34px}
.b-txt h2{font-size:clamp(27px,3vw,37px);line-height:1.15;margin-top:56px}
.b-txt h2::after{margin-top:16px}
.b-txt p,.b-txt ul,.b-txt ol{margin:18px 0 0}
.b-txt ul,.b-txt ol{padding:0;list-style:none;display:grid;gap:12px}
.b-txt li{position:relative;padding-left:34px}
.b-txt ul li::before{content:"";position:absolute;left:6px;top:.68em;width:9px;height:9px;transform:rotate(45deg);border:1px solid var(--gold)}
.b-txt ol{counter-reset:b}
.b-txt ol li{counter-increment:b}
.b-txt ol li::before{content:counter(b);position:absolute;left:4px;top:.08em;font:500 21px/1.4 var(--serif);color:var(--gold)}
.b-txt li b{color:var(--head)}
.b-txt .calm{margin-top:34px}.b-txt .calm p{margin-top:0}
.b-cta{margin-top:38px;padding:28px 30px;border-radius:24px;background:var(--dark);color:var(--ivory);display:flex;flex-wrap:wrap;align-items:center;gap:20px 28px}
.b-cta p{margin:0;flex:1 1 300px;font:500 21px/1.4 var(--serif)}
.b-src{margin-top:56px;padding-top:26px;border-top:1px solid var(--line);font-size:15px;line-height:1.6;color:var(--mut)}
.b-tags{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.b-tags a{padding:11px 20px;border-radius:999px;border:1px solid rgba(216,160,132,.36);color:var(--ivory);text-decoration:none;font-size:15px;transition:background .25s,border-color .25s}
.b-tags a:hover{background:rgba(216,160,132,.14);border-color:var(--champ)}
.b-topic+.b-topic{margin-top:72px}
.b-topic{scroll-margin-top:110px}
.b-topic>h2{display:flex;align-items:center;gap:16px;font-size:clamp(28px,3.2vw,42px)}.b-topic>h2::after{display:none}
.b-topic>h2 .svg{width:34px;height:34px;color:var(--gold);flex:none}
.b-list{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:22px;margin-top:28px}
.b-card{grid-column:span 2;display:flex;flex-direction:column;padding:30px 30px 28px;border-radius:26px;border:1px solid var(--line);background:var(--card);box-shadow:var(--shadow);text-decoration:none;color:var(--ink);transition:transform .35s,border-color .35s}
@media(min-width:1021px){.b-card:nth-child(4):nth-last-child(2),.b-card:nth-child(5):last-child{grid-column:span 3}}
.b-card:hover{transform:translateY(-4px);border-color:var(--gold)}
.b-card h3{font:500 clamp(21px,1.8vw,25px)/1.25 var(--serif);color:var(--head);margin:0}
.b-card p{margin:14px 0 0;color:var(--mut);line-height:1.55}
.b-card .k-more{margin-top:auto;padding-top:22px;justify-content:space-between;width:100%}
.b-card .b-min{order:-1;align-self:flex-start;margin-bottom:18px;font-size:14px;background:var(--sand);padding:7px 12px 7px 10px}
.b-card .k-more span{display:inline-flex;align-items:center;gap:8px}
.askcard{display:none}
@media(min-width:1101px){.b-art{overflow:clip}.b-art .wrap{max-width:1210px;display:grid;grid-template-columns:290px minmax(0,1fr);gap:0 64px}
.b-short,.b-main{grid-column:2;max-width:780px}
.b-side{grid-column:1;grid-row:1/span 2;align-self:start;position:sticky;top:104px;display:flex;flex-direction:column;max-height:calc(100vh - 124px)}
.b-side .b-toc{margin:0;padding:0;min-height:90px;overflow-y:auto;scrollbar-width:thin}
.b-side .b-toc b{display:block;padding-bottom:12px}
.b-side .b-toc a{padding:7px 0 7px 14px;border:0;border-left:2px solid var(--line);font-size:14.5px;line-height:1.35;color:var(--mut)}
.b-side .b-toc a:hover{color:var(--wine)}
.b-side .b-toc a[aria-current]{border-left-color:var(--gold);color:var(--head);font-weight:600}
.askcard{display:block;flex:none;margin-top:24px;padding:22px 20px 20px;border-radius:22px;background:var(--dark);color:var(--ivory)}
.askcard b{display:block;font:500 21px/1.2 var(--serif)}
.askcard p{margin:8px 0 0;font-size:14.5px;line-height:1.45;color:var(--ivmut)}
.askcard div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:16px}
.askcard a{display:grid;justify-items:center;gap:6px;padding:11px 2px 9px;border-radius:14px;border:1px solid rgba(216,160,132,.32);color:var(--ivory);text-decoration:none;font-size:12px;line-height:1.2;transition:background .25s,border-color .25s}
.askcard a:hover{background:rgba(216,160,132,.16);border-color:var(--champ)}
.askcard .svg{width:22px;height:22px;color:var(--champ)}}
@media(max-width:900px){.b-hero .wrap,.b-list-hero .wrap{grid-template-columns:minmax(0,1fr)}.b-hero .pic{display:none}.b-hero .wrap{gap:0}.b-list-hero .lead{margin-top:18px}}
@media(max-width:1020px){.b-card{grid-column:span 3}}
@media(max-width:720px){.b-card{grid-column:1/-1;padding:26px 24px}.b-topic+.b-topic{margin-top:54px}.b-short,.b-cta{padding:24px 22px}.b-txt{font-size:17px}.b-cta .btn{width:100%}}
'''


# в боковом содержании подсвечен раздел, который сейчас читают
SPY = """<script>
{
  const links = [...document.querySelectorAll('.b-toc a')], heads = links.map((a) => document.getElementById(a.hash.slice(1)));
  const box = document.querySelector('.b-toc'); let last = -2;
  const spy = () => {
    let k = -1; heads.forEach((h, i) => { if (h.getBoundingClientRect().top < innerHeight * .35) k = i; });
    if (k === last) return; last = k;
    links.forEach((a, i) => { if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    if (k >= 0 && box.scrollHeight > box.clientHeight) box.scrollTop = links[k].offsetTop - box.offsetTop - box.clientHeight / 2;
  };
  addEventListener('scroll', spy, { passive: true }); spy();
}
</script>"""

def day(lang, iso):
    d = date.fromisoformat(iso)
    return f'{d.day} {MONTHS[lang][d.month - 1]} {d.year}'

def words(B, a):
    parts = [a['short']] + [y for x in a['body'] for z in x[1:] for y in (z if isinstance(z, list) else [z])] + [y for x in a['faq'] for y in x]
    return len(B.plain(' '.join(parts)).split())

def minutes(B, a): return max(1, round(words(B, a) / 170))

def mins(B, a, b):
    """Плашка «4 мин чтения» с часами."""
    return ('<small class="b-min"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>{minutes(B, a)} {b["minutes"]}</small>')

def deeper(t, n):
    """Сдвигает относительные пути шаблона konsultaciya на n папок глубже."""
    return re.sub(r'(?<![./\w])\.\./', '../' * (n + 1), t)

def block(B, l, a, x):
    k = x[0]
    if k == 'h': return f'<h2 id="{x[1]}">{x[2]}</h2>'
    if k == 'p': return f'<p>{x[1]}</p>'
    if k in ('ul', 'ol'): return f'<{k}>' + ''.join(f'<li>{i}</li>' for i in x[1]) + f'</{k}>'
    if k == 'note': return f'<div class="calm"><b>{x[1]}</b><p>{x[2]}</p></div>'
    if k == 'cta': return f'<div class="b-cta"><p>{x[1]}</p><button class="btn champ" type="button" data-book="{a["book"]}">{x[2]}</button></div>'
    raise ValueError(k)

def article_body(B, lang, l, art):
    a, b, up = art[lang], BLOG[lang], '../../'
    pic = B.img(dict(l, img='../' + l['img']), art['pic'], B.ALT[art['pic'][0]][lang == 'uk'], B.size(art['pic'][0]), 'fetchpriority="high"')
    wa = 'https://wa.me/380503583550?text=' + quote(l['hello'] + a['book'][0].lower() + a['book'][1:], safe='')
    br = lambda n: f'<svg class="svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><use href="#b-{n.lower()}"/></svg> {n}'
    toc = ''.join(f'<a href="#{x[1]}">{x[2]}</a>' for x in a['body'] if x[0] == 'h')
    n = ARTICLES.index(art); order = ARTICLES[n + 1:] + ARTICLES[:n]
    same = sorted(order, key=lambda o: -len(set(o['services']) & set(art['services'])))[:3]
    rel = ''.join(f'<a class="k-more" href="../{o["slug"]}/">{o[lang]["h1"]} {B.ic("i-arrow-right")}</a>' for o in same)
    rel = f'<div class="rel"><b>{b["rel"]}</b><div>{rel}</div></div>' if same else ''
    J = '\n'.join
    return f'''<main id="top">
<section class="hero p-hero b-hero">
  <div class="wrap">
    <div class="hero-name">
      <p class="kicker"><a href="../">{b["menu"]}</a></p>
      <h1>{a["h1"]}</h1>
    </div>
    <div class="pic">
      <div class="glow"></div>
      <div class="frame"></div>
      <div class="photo">{pic}</div>
    </div>
    <div class="hero-text">
      <div class="b-meta"><img src="../{l["img"]}w/kate-face.webp" alt="" width="60" height="60" loading="lazy" decoding="async"><span class="b-by"><b>{b["author"]}</b> <span>{b["role"][0].upper() + b["role"][1:]}</span></span>{mins(B, a, b)}</div>
      <div class="b-short"><b>{b["short"]}</b>{a["short"]}</div>
    </div>
  </div>
</section>

<article class="band light b-art">
  <div class="wrap">
    <aside class="b-side">
      <nav class="b-toc" aria-label="{b["toc"]}"><b>{b["toc"]}</b>{toc}</nav>
      {B.ask_card(lang, "blog/" + art["slug"])}
    </aside>
    <div class="b-main">
    <div class="b-txt">
{J('      ' + block(B, l, a, x) for x in a["body"])}
    </div>
    <div class="rel"><b>{b["svc"]}</b><div>{"".join(f'<a class="k-more" href="{up}{x}/">{B.label(l, x)} {B.ic("i-arrow-right")}</a>' for x in art["services"])}</div></div>
    <div class="b-cta b-inv"><p>{b["invite"]}</p><button class="btn champ" type="button" data-book="{l["freebook"]}">{b["invite_btn"]}</button></div>
    <p class="b-src">{b["published"]} <time datetime="{art["date"]}">{day(lang, art["date"])}</time></p>
    </div>
  </div>
</article>

<section class="band faq light alt" id="faq">
  <div class="wrap">
    <h2>{b["faq"]}</h2>
    <div>
{J(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{t}</p></details>' for i, (q, t) in enumerate(a["faq"]))}
      {rel}
    </div>
  </div>
</section>

<section class="band end dark" id="contact">
  <div class="wrap">
    <h2>{a["end_h"]}</h2>
    <p class="lead">{a["end"]}</p>
    <div class="msg">
      <a href="{wa}" target="_blank" rel="noopener">{br("WhatsApp")}</a>
      <a href="https://t.me/laskava_katya" target="_blank" rel="noopener">{br("Telegram")}</a>
      <a href="https://ig.me/m/laskava_kate" target="_blank" rel="noopener">{br("Instagram")}</a>
    </div>
  </div>
</section>

</main>
{SPY}'''

def list_body(B, lang, l):
    b = BLOG[lang]; nl = '\n'
    pic = B.img(l, ('psiholog-ekaterina-kuznecova-kniga', '50% 30%'), B.ALT['psiholog-ekaterina-kuznecova-kniga'][lang == 'uk'], B.size('psiholog-ekaterina-kuznecova-kniga'), 'fetchpriority="high"')
    def card(s):
        a = BY[s][lang]
        return f'      <a class="b-card" href="{s}/"><h3>{a["h1"]}</h3><p>{a["card"]}</p><span class="k-more"><span>{b["read"]} {B.ic("i-arrow-right")}</span></span>{mins(B, a, b)}</a>'
    tags = ''.join(f'<a href="#t{i + 1}">{n[lang]}</a>' for i, (_, n, _) in enumerate(TOPICS))
    wide = B.img(l, ('retrit-majami-krug', '50% 60%'), WIDE[lang], B.size('retrit-majami-krug'), 'decoding="async"')
    groups = nl.join(f'''    <section class="b-topic" id="t{i + 1}">
      <h2>{B.ic(icon)}{n[lang]}</h2>
      <div class="b-list">
{nl.join(card(s) for s in ss)}
      </div>
    </section>''' for i, (icon, n, ss) in enumerate(TOPICS))
    return f'''<main id="top">
<section class="hero p-hero b-hero b-list-hero">
  <div class="wrap">
    <div class="hero-name">
      <h1>{b["h1"]}</h1>
    </div>
    <div class="pic">
      <div class="glow"></div>
      <div class="frame"></div>
      <div class="photo">{pic}</div>
    </div>
    <div class="hero-text">
      <p class="lead">{b["lead"]}</p>
      <nav class="b-tags" aria-label="{b["topics"]}">{tags}</nav>
      <div class="b-wide">{wide}</div>
    </div>
  </div>
</section>

<div class="band light">
  <div class="wrap">
{groups}
  </div>
</div>

</main>'''

def schema(B, tpl, l, lang, art=None):
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S)[1])['@graph']
    person = next(x for x in g if x['@type'] == 'Person'); person.pop('makesOffer', None)
    site = next(x for x in g if x['@type'] == 'WebSite'); me = {'@id': person['@id']}
    b = BLOG[lang]; home = B.SITE + l['pre']; url = home + 'blog/'
    crumbs = [(l['home'], home), (b['menu'], url)]
    if art:
        a = art[lang]; u = f'{url}{art["slug"]}/'; crumbs.append((a['h1'], u))
        node = [{'@type': 'BlogPosting', '@id': u + '#article', 'mainEntityOfPage': u, 'url': u, 'headline': a['h1'], 'description': a['desc'],
                 'image': f'{B.SITE}img/{art["pic"][0]}.jpg', 'inLanguage': lang, 'datePublished': art['date'], 'dateModified': art.get('updated', art['date']),
                 'author': me, 'publisher': me, 'wordCount': words(B, a), 'about': {'@id': f'{home}{art["services"][0]}/#service'}},
                {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': B.plain(t)}} for q, t in a['faq']]}]
    else:
        node = [{'@type': 'Blog', '@id': url + '#blog', 'url': url, 'name': b['title'], 'description': b['desc'], 'inLanguage': lang, 'author': me,
                 'blogPost': [{'@type': 'BlogPosting', '@id': f'{url}{x["slug"]}/#article', 'url': f'{url}{x["slug"]}/', 'headline': x[lang]['h1'], 'datePublished': x['date'], 'author': me} for x in ARTICLES]}]
    node.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    return json.dumps({'@context': 'https://schema.org', '@graph': [site, person] + node}, ensure_ascii=False, separators=(',', ':'))

def build(B, lang):
    l, b = B.L[lang], BLOG[lang]
    tpl = B.rd(l['pre'] + 'konsultaciya/index.html')
    title0 = re.search(r'<title>(.*?)</title>', tpl)[1]; desc0 = re.search(r'name="description" content="(.*?)"', tpl)[1]
    sch = re.search(r'<script type="application/ld\+json">.*?</script>', tpl, re.S)[0]
    for art in [None] + ARTICLES:
        path = 'blog/' + (art['slug'] + '/' if art else ''); d = art[lang] if art else b
        head, rest = tpl.split('</head>', 1)
        head = head.replace(title0, d['title']).replace(desc0, d['desc'])
        head = re.sub(r'((?:href|content)="https://psykate\.com\.ua/(?:ua/)?)konsultaciya/', lambda m: m[1] + path, head)
        head = B.one(head, sch, f'<script type="application/ld+json">{schema(B, tpl, l, lang, art)}</script>')
        if art:
            head = re.sub(r'(<meta property="og:type" content=")[^"]*', r'\1article', head)
            head, rest = deeper(head, 1), deeper(rest, 1)
        rest = re.sub(r'<main id="top">.*?</main>', lambda m: article_body(B, lang, l, art) if art else list_body(B, lang, l), rest, flags=re.S)
        rest = re.sub(r'(<div class="lang".*?</div>)', lambda m: m[1].replace('konsultaciya/', path), rest, count=1, flags=re.S)
        rest = re.sub(r"\n  // отзывы: карусель.*?(?=\n  // плавное появление)|\n  // відгуки: карусель.*?(?=\n  // плав)", '', rest, flags=re.S)
        t = B.common(head + '</head>' + rest, l, path.strip('/'), '../../' if art else '../')
        t = B.one(t, B.CSS + '</style>', B.CSS + CSS + '</style>')
        B.wr(f'{l["pre"]}{path}index.html', t)

def footer_articles(): return [BY[s] for s in FOOT]

def rel_block(lang, s, up, n=4):
    """Статьи по теме на странице услуги s: сначала те, где эта услуга главная."""
    x = sorted((a for a in ARTICLES if s in a['services']), key=lambda a: a['services'].index(s))[:n]
    links = ''.join(f'<a class="k-more" href="{up}blog/{a["slug"]}/">{a[lang]["title"]}</a>' for a in x)
    return f'<div class="rel b-rel"><b>{BLOG[lang]["rel"]}</b><div>{links}</div></div>' if x else ''

def llms(B):
    """Раздел блога в llms.txt, перед контактами."""
    t = re.sub(r'\n## Блог.*?(?=\n## Контакты)', '', B.rd('llms.txt'), flags=re.S)
    out = ''
    for lang, head in (('ru', 'Блог'), ('uk', 'Блог українською')):
        u = B.SITE + B.L[lang]['pre'] + 'blog/'
        out += f'\n## {head}\n- [{BLOG[lang]["h1"]}]({u})\n' + ''.join(f'- [{a[lang]["h1"]}]({u}{a["slug"]}/): {a[lang]["card"]}\n' for a in ARTICLES)
    B.wr('llms.txt', B.one(t, '\n## Контакты', out + '\n## Контакты'))

def sitemap_items():
    return [('blog/', max(a.get('updated', a['date']) for a in ARTICLES))] + [(f'blog/{a["slug"]}/', a.get('updated', a['date'])) for a in ARTICLES]
