# -*- coding: utf-8 -*-
"""Короткие видео Кати на главной, перед блоком «Меня зовут Екатерина».

Файлы: video/psiholog-ekaterina-kuznecova-<имя>.mp4 и обложка .webp рядом.
Видео грузится только после нажатия, обложки при прокрутке: скорость страницы не страдает.
Добавить ролик: положить два файла в video/ и дописать строку в LIST. build.py вставит сам.
"""
import html, json, re

SITE = 'https://psykate.com.ua/'
IG = 'https://www.instagram.com/laskava_kate/'
PRE = 'video/psiholog-ekaterina-kuznecova-'
# имя файла, секунды, дата в Instagram, есть ли звук, куда ведёт кнопка, название и описание (RU, UK)
K, P, B = 'konsultaciya', 'psiholog-dlya-pary', 'psiholog-vygoranie'
LIST = [
    ('zakon-zerkal', 57, '2026-10-30', 1, K,
     ('Закон зеркал: почему люди нас так задевают', 'Закон дзеркал: чому люди нас так зачіпають'),
     ('Что делать, если долго злитесь, обижаетесь и прокручиваете ситуацию в голове.', 'Що робити, якщо довго злитеся, ображаєтеся і прокручуєте ситуацію в голові.')),
    ('dengi-svoj-put', 51, '2026-10-06', 1, K,
     ('Деньги: почему у каждого своя история', 'Гроші: чому в кожного своя історія'),
     ('Почему отношения с деньгами стоит разбирать на своём примере, а не на чужих советах.', 'Чому стосунки з грошима варто розбирати на власному прикладі, а не на чужих порадах.')),
    ('kuda-uhodit-energiya', 69, '2026-02-27', 1, B,
     ('Куда уходит ваша энергия', 'Куди йде ваша енергія'),
     ('Почему старые слова и страх перед будущим забирают силы сегодня и как вернуться в настоящий момент.', 'Чому давні слова і страх перед майбутнім забирають сили сьогодні і як повернутися в теперішній момент.')),
    ('idealnyj-muzhchina', 88, '2026-06-17', 1, K,
     ('Как встретить своего мужчину', 'Як зустріти свого чоловіка'),
     ('Почему стоит начать с ясного ответа, какой мужчина вам нужен, а какой не подходит.', 'Чому варто почати з ясної відповіді, який чоловік вам потрібен, а який не підходить.')),
    ('chto-vy-pochuvstvovali', 52, '2026-07-08', 1, K,
     ('С вами плохо поступили: с чего начать', 'З вами погано вчинили: з чого почати'),
     ('Вместо «за что мне это» спросите себя, что вы почувствовали и где это чувство в теле.', 'Замість «за що мені це» запитайте себе, що ви відчули і де це почуття в тілі.')),
    ('nichego-ne-hochetsya', 42, '2026-08-11', 1, B,
     ('Когда ничего не хочется и не радует', 'Коли нічого не хочеться і не тішить'),
     ('Почему в периоды спада не нужно выжимать из себя желания и как прожить их спокойно.', 'Чому в періоди спаду не треба витискати з себе бажання і як прожити їх спокійно.')),
    ('vnutrennij-muzhchina', 194, '2026-10-21', 1, P,
     ('Почему рядом оказывается не тот мужчина', 'Чому поруч опиняється не той чоловік'),
     ('Как отношение к себе, своим силам и желаниям влияет на то, какой мужчина рядом.', 'Як ставлення до себе, своїх сил і бажань впливає на те, який чоловік поруч.')),
    ('pochemu-nelzya-molchat', 88, '2026-04-30', 1, K,
     ('Промолчали, а виноваты остались вы', 'Промовчали, а винні лишилися ви'),
     ('Что происходит, когда вы сглаживаете углы и не говорите, что с вами так нельзя.', 'Що відбувається, коли ви згладжуєте кути і не кажете, що з вами так не можна.')),
    ('zhelaniya', 119, '2026-06-16', 1, K,
     ('Точно ли вам нужно то, чего вы хотите', 'Чи справді вам потрібне те, чого ви хочете'),
     ('Как понять, что стоит за желанием: сама вещь или состояние покоя и уверенности.', 'Як зрозуміти, що стоїть за бажанням: сама річ чи стан спокою й упевненості.')),
    ('strah-proyavlyatsya', 57, '2026-07-23', 1, K,
     ('Страшно проявляться: а что подумают люди?', 'Страшно проявлятися: а що подумають люди?'),
     ('Как перестать прятаться и уменьшать себя из-за чужого мнения.', 'Як перестати ховатися і применшувати себе через чужу думку.')),
    ('zhenshchina-ili-mamochka', 43, '2025-10-11', 1, P,
     ('Женщина, мамочка или доченька: кто вы в паре', 'Жінка, матуся чи донечка: хто ви в парі'),
     ('О ролях, в которых мы живём в отношениях, и как из них вырасти.', 'Про ролі, у яких ми живемо у стосунках, і як із них вирости.')),
]
TX = {
    'ru': dict(h='Коротко о&nbsp;важном', lead='Про отношения, деньги и&nbsp;энергию', prev='Предыдущие видео', next='Следующие видео',
               watch='Смотреть видео', who='Психолог Екатерина Кузнецова', more='Больше видео в&nbsp;Instagram', snd='без звука',
               btn={K: 'Записаться на консультацию', P: 'Как я работаю с парами', B: 'Как я помогаю при выгорании'},
               js=dict(v='Видео', x='Закрыть', p='Предыдущее видео', n='Следующее видео', s='Перемотка', on='Включить звук', off='Выключить звук')),
    'uk': dict(h='Коротко про&nbsp;важливе', lead='Про стосунки, гроші та&nbsp;енергію', prev='Попередні відео', next='Наступні відео',
               watch='Дивитися відео', who='Психологиня Катерина Кузнецова', more='Більше відео в&nbsp;Instagram', snd='без звуку',
               btn={K: 'Записатися на консультацію', P: 'Як я працюю з парами', B: 'Як я допомагаю при вигоранні'},
               js=dict(v='Відео', x='Закрити', p='Попереднє відео', n='Наступне відео', s='Перемотування', on='Увімкнути звук', off='Вимкнути звук')),
}
CSS = '''
.reels{background:var(--sand)}
.reels .r-head{display:flex;align-items:flex-end;justify-content:space-between;gap:24px}
.reels .r-nav{display:flex;gap:12px;flex:none;padding-bottom:4px}
.r-track{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 72px)/5);gap:18px;align-items:start;margin:36px -4px 0;padding:4px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;scroll-padding-inline:4px;scrollbar-width:none}
.r-track::-webkit-scrollbar{display:none}
.reel{display:block;min-width:0;margin:0;padding:0;border:0;background:none;color:var(--head);font:inherit;text-align:left;text-decoration:none;cursor:pointer;scroll-snap-align:start;-webkit-tap-highlight-color:transparent}
.r-pic{position:relative;display:block;aspect-ratio:9/16;border-radius:22px;overflow:hidden;background:#E6DACB}
.r-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .5s}
.reel:hover .r-pic img{transform:scale(1.03)}
.reel:focus-visible{outline:none}.reel:focus-visible .r-pic{outline:3px solid var(--main);outline-offset:3px}
.r-play{position:absolute;left:12px;bottom:12px;width:46px;height:46px;border-radius:50%;display:grid;place-items:center;background:var(--main);color:#fff}
.r-play svg{width:21px;height:21px;margin-left:2px}
.r-dur{position:absolute;right:12px;bottom:22px;padding:3px 9px;border-radius:99px;background:rgba(47,42,38,.72);color:#fff;font-size:13px;font-weight:600;line-height:1.4}
.r-t{display:block;margin-top:14px;font-size:16.5px;font-weight:600;line-height:1.35}
.r-ig .r-pic{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:16px;text-align:center;background:#fff;color:var(--main)}
.r-ig svg{width:42px;height:42px}.r-ig b{font-size:17px;line-height:1.3;color:var(--head)}.r-ig i{font-style:normal;font-size:14px;color:var(--mut);overflow-wrap:anywhere}
@media(max-width:1100px){.r-track{grid-auto-columns:calc((100% - 54px)/4)}}
@media(max-width:820px){.r-track{grid-auto-columns:34%;gap:14px}.reels .r-nav{display:none}}
@media(max-width:640px){.r-track{grid-auto-columns:60%;margin-right:-24px;padding-right:24px}}
.kvp{position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;background:#1E1916;color:#fff;overscroll-behavior:contain;touch-action:none}
.kvp-st{position:relative;flex:1 1 0;min-height:0;width:100%;display:flex;align-items:center;justify-content:center;padding-top:14px}
.kvp video{display:block;height:100%;width:auto;max-width:100%;max-height:100%;aspect-ratio:9/16;object-fit:contain;border-radius:18px;background:#000;cursor:pointer}
.kvp button{margin:0;padding:0;border:0;border-radius:50%;display:grid;place-items:center;background:rgba(60,50,44,.78);color:#fff;cursor:pointer}
.kvp button:hover{background:var(--main)}.kvp button[hidden]{display:none}
.kvp :focus-visible{outline:2px solid #fff;outline-offset:3px}
.kvp button svg{width:24px;height:24px}
.kvp .kvp-x,.kvp .kvp-s{position:absolute;z-index:3;top:22px;width:46px;height:46px}.kvp-x{right:12px}.kvp-s{left:12px}
.kvp .kvp-p,.kvp .kvp-n{position:absolute;z-index:3;top:50%;width:54px;height:54px;margin-top:-27px}.kvp-p{left:calc(50% - 340px)}.kvp-n{right:calc(50% - 340px)}
.kvp-big{position:absolute;z-index:2;left:50%;top:50%;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%;display:none;place-items:center;background:var(--main);pointer-events:none}
.kvp-big svg{width:36px;height:36px;margin-left:4px}.kvp.off .kvp-big{display:grid}
.kvp-bar{flex:none;width:100%;max-width:460px;box-sizing:border-box;padding:10px 18px calc(16px + env(safe-area-inset-bottom));text-align:center}
.kvp-bar input{display:block;width:100%;height:18px;margin:0 0 6px;accent-color:#D9B99B;cursor:pointer}
.kvp-bar p{margin:0 0 10px;font-size:16px;font-weight:600;line-height:1.3;color:#fff}
.kvp-bar a{display:flex;align-items:center;justify-content:center;min-height:50px;padding:8px 20px;border-radius:99px;background:var(--main);color:#fff;font-weight:600;line-height:1.2;text-decoration:none}
@media(max-width:820px){.kvp .kvp-p,.kvp .kvp-n{display:none}.kvp-st{padding-top:0}.kvp video{border-radius:0}.kvp .kvp-x,.kvp .kvp-s{top:12px}}
'''
JS = r'''
(() => {
  const T = __T__, D = document, sec = D.getElementById('video'), track = sec.querySelector('.r-track'), nav = [...sec.querySelectorAll('.r-nav button')], list = [...sec.querySelectorAll('button.reel')];
  const upd = () => { const m = track.scrollWidth - track.clientWidth - 4; nav[0].disabled = track.scrollLeft <= 4; nav[1].disabled = track.scrollLeft >= m; };
  nav.forEach((b, k) => b.addEventListener('click', () => track.scrollBy({ left: (list[0].offsetWidth + 18) * (k ? 2 : -2), behavior: 'smooth' })));
  track.addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  const ic = (d) => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
  const SP = '<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/>', ON = ic(SP + '<path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/>'), OFF = ic(SP + '<path d="M16 9.5l5 5M21 9.5l-5 5"/>');
  let box = null;
  function open(k) {
    if (box) return;
    let i = k, seek = false, s0 = null; const n = list.length, back = D.activeElement;
    box = D.createElement('div'); box.className = 'kvp'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', T.v);
    box.innerHTML = '<div class="kvp-st"><video playsinline preload="auto"></video><span class="kvp-big">' + list[0].querySelector('.r-play').innerHTML + '</span><button class="kvp-s" type="button"></button><button class="kvp-x" type="button" aria-label="' + T.x + '">' + ic('<path d="M6 6l12 12M18 6L6 18"/>') + '</button><button class="kvp-p" type="button" aria-label="' + T.p + '">' + ic('<path d="M15 5l-7 7 7 7"/>') + '</button><button class="kvp-n" type="button" aria-label="' + T.n + '">' + ic('<path d="M9 5l7 7-7 7"/>') + '</button></div><div class="kvp-bar"><input type="range" min="0" max="1000" value="0" aria-label="' + T.s + '"><p aria-live="polite"></p><a></a></div>';
    const q = (c) => box.querySelector(c), v = q('video'), rng = q('input'), cta = q('a'), snd = q('.kvp-s'), st = q('.kvp-st');
    const play = () => { const p = v.play(); if (p) p.catch(() => box && box.classList.add('off')); };
    const toggle = () => { if (v.paused) play(); else v.pause(); };
    const sound = () => { snd.innerHTML = v.muted ? OFF : ON; snd.setAttribute('aria-label', v.muted ? T.on : T.off); };
    const show = (j) => {
      i = (j + n) % n; const r = list[i];
      v.poster = r.querySelector('img').src; v.src = r.dataset.src; rng.value = 0; snd.hidden = 'mute' in r.dataset;
      q('p').textContent = r.querySelector('.r-t').textContent; cta.textContent = r.dataset.b; cta.href = r.dataset.href; play();
    };
    const shut = () => {
      if (!box) return; v.pause(); v.removeAttribute('src'); v.load();
      D.removeEventListener('keydown', key); removeEventListener('popstate', shut); D.documentElement.style.overflow = ''; box.remove(); box = null;
      if (back && back.focus) back.focus({ preventScroll: true });
    };
    // «Назад» на телефоне закрывает видео, а не страницу
    const close = () => { if (history.state && history.state.kvp) history.back(); else shut(); };
    const key = (e) => {
      if (e.key === 'Escape') close();
      else if (e.key === 'Tab') { const f = [...box.querySelectorAll('button,a,input')].filter((x) => x.offsetParent), a = f.indexOf(D.activeElement); e.preventDefault(); f[(a + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); }
      else if (e.target === rng) return;
      else if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); show(i + 1); }
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); show(i - 1); }
      else if (e.key === ' ' && !/^(BUTTON|A)$/.test(e.target.tagName)) { e.preventDefault(); toggle(); }
    };
    v.addEventListener('click', toggle);
    v.addEventListener('play', () => box && box.classList.remove('off'));
    v.addEventListener('pause', () => box && box.classList.add('off'));
    v.addEventListener('timeupdate', () => { if (!seek && v.duration) rng.value = v.currentTime / v.duration * 1000; });
    rng.addEventListener('input', () => { seek = true; if (v.duration) v.currentTime = rng.value / 1000 * v.duration; });
    rng.addEventListener('change', () => { seek = false; });
    snd.addEventListener('click', () => { v.muted = !v.muted; sound(); });
    q('.kvp-x').addEventListener('click', close);
    q('.kvp-p').addEventListener('click', () => show(i - 1));
    q('.kvp-n').addEventListener('click', () => show(i + 1));
    st.addEventListener('click', (e) => { if (e.target === st) close(); });
    cta.addEventListener('click', () => v.pause());
    // свайп вверх или влево: следующее видео, вниз или вправо: предыдущее
    st.addEventListener('touchstart', (e) => { s0 = e.touches.length === 1 ? [e.touches[0].clientX, e.touches[0].clientY] : null; }, { passive: true });
    st.addEventListener('touchend', (e) => {
      if (!s0) return; const x = e.changedTouches[0].clientX - s0[0], y = e.changedTouches[0].clientY - s0[1], d = Math.abs(x) > Math.abs(y) ? x : y; s0 = null;
      if (Math.abs(d) > 50) { e.preventDefault(); show(d < 0 ? i + 1 : i - 1); }
    });
    D.addEventListener('keydown', key); addEventListener('popstate', shut);
    D.documentElement.style.overflow = 'hidden'; D.body.appendChild(box);
    try { history.pushState({ kvp: 1 }, ''); } catch (x) {}
    sound(); show(k); q('.kvp-x').focus({ preventScroll: true });
  }
  list.forEach((r, k) => r.addEventListener('click', () => open(k)));
})();
'''
PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l11-6.5a1 1 0 0 0 0-1.72l-11-6.5A1 1 0 0 0 8 5.5z"/></svg>'
IGI = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8h.01"/></svg>'


def block(lang, ic):
    x, n, up = TX[lang], int(lang == 'uk'), '../' if lang == 'uk' else ''
    e = html.escape
    cards = ''.join(
        f'''      <button class="reel" type="button" data-src="{up}{PRE}{f}.mp4" data-href="{to}/" data-b="{e(x['btn'][to])}"{'' if s else ' data-mute'} aria-label="{x['watch']}: {e(t[n])}">
        <span class="r-pic"><img src="{up}{PRE}{f}.webp" alt="{x['who']}. {e(t[n])}" width="400" height="712" loading="lazy" decoding="async"><span class="r-play">{PLAY}</span><span class="r-dur">{sec // 60}:{sec % 60:02d}</span></span>
        <span class="r-t">{e(t[n])}</span>
      </button>
''' for f, sec, d, s, to, t, ds in LIST)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'VideoObject', 'name': t[n], 'description': ds[n], 'thumbnailUrl': f'{SITE}{PRE}{f}.webp', 'contentUrl': f'{SITE}{PRE}{f}.mp4',
         'uploadDate': d + 'T12:00:00+03:00', 'duration': f'PT{sec // 60}M{sec % 60}S' if sec > 59 else f'PT{sec}S', 'inLanguage': 'ru', 'author': {'@id': SITE + '#person'}}
        for f, sec, d, s, to, t, ds in LIST]}
    mini = lambda c: re.sub(r'\s*\n\s*', '', c)
    js = '\n'.join(l.strip() for l in JS.replace('__T__', json.dumps(x['js'], ensure_ascii=False)).splitlines() if l.strip() and not l.strip().startswith('//'))
    return f'''<!--reels--><style>{mini(CSS)}</style>
<section class="band reels light" id="video">
  <div class="wrap">
    <div class="r-head">
      <div><h2>{x['h']}</h2><p class="lead">{x['lead']}</p></div>
      <div class="r-nav"><button class="sbtn" type="button" aria-label="{x['prev']}">{ic('i-chevron-left')}</button><button class="sbtn" type="button" aria-label="{x['next']}">{ic('i-chevron-right')}</button></div>
    </div>
    <div class="r-track">
{cards}      <a class="reel r-ig" href="{IG}" target="_blank" rel="noopener"><span class="r-pic">{IGI}<b>{x['more']}</b><i>@laskava_kate</i></span></a>
    </div>
  </div>
</section>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
<script>{js}</script>
<!--/reels-->
'''


def strip(t): return re.sub(r'<!--reels-->.*?<!--/reels-->\n?\n?', '', t, flags=re.S)


def put(t, lang, ic):
    a = '<section class="band about light" id="about">'
    assert t.count(a) == 1
    return t.replace(a, block(lang, ic) + '\n' + a)
