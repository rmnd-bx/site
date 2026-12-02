"""Gera a página de cada projeto (case) a partir de content/cases/<slug>.json.

    python3 tools/build-cases.py

Estrutura da página: abertura (nome, texto, serviços) → capa → cards (atributos, personalidade, moodboard)
→ Brand Reminder → imagens da marca → outros projetos.
"""
import html, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from posts_data import CASES                          # noqa: E402

e = lambda s: html.escape(s or '', quote=True)
CASE_BY = {c[0]: c for c in CASES}

# Personalidade: as 5 dimensões ficam nos lados do pentágono, em sentido horário a partir do lado de cima à esquerda
DIMENSOES = ['Credibilidade', 'Diversão', 'Audácia', 'Sofisticação', 'Sensibilidade']

BR_INFO = ('Brand Reminder é como chamamos a ideia que mantém as marcas memoráveis. O centro da história, o começo da ideia, '
           'o resultado da estratégia. Brand Reminder é uma ferramenta criativa e inspiradora que faz parte da metodologia REMIND®.')


def radar(values):
    """SVG do gráfico de personalidade (pentágono com a fatia de cada dimensão)."""
    cx, cy, R = 300, 290, 220
    V = [(cx + R * math.cos(math.radians(-90 + 72 * k)), cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    # lado de cada dimensão: (vértice a, vértice b)
    sides = [(4, 0), (0, 1), (1, 2), (2, 3), (3, 4)]
    P = lambda pts: ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    sc = lambda k, r: (cx + (V[k][0] - cx) * r, cy + (V[k][1] - cy) * r)
    out = []
    for r in (.25, .5, .75):
        out.append(f'<polygon class="rd-ring" points="{P([sc(k, r) for k in range(5)])}"/>')
    for k in range(5):
        out.append(f'<line class="rd-spoke" x1="{cx}" y1="{cy}" x2="{V[k][0]:.1f}" y2="{V[k][1]:.1f}"/>')
    out.append(f'<polygon class="rd-frame" points="{P(V)}"/>')
    labels = []
    for i, dim in enumerate(DIMENSOES):
        v = float(values.get(dim, 0) or 0)
        a, b = sides[i]
        mx, my = (V[a][0] + V[b][0]) / 2, (V[a][1] + V[b][1]) / 2
        ang = math.degrees(math.atan2(V[b][1] - V[a][1], V[b][0] - V[a][0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        nx, ny = (mx - cx), (my - cy); n = math.hypot(nx, ny); nx, ny = nx / n, ny / n
        lx, ly = mx + nx * 30, my + ny * 30
        on = v > 0
        labels.append(f'<text class="rd-label{" is-on" if on else ""}" x="{lx:.1f}" y="{ly:.1f}" transform="rotate({ang:.1f} {lx:.1f} {ly:.1f})">{e(dim.upper())}</text>')
        if on:
            r = min(1, .2 + v / 100 * .9)
            out.append(f'<polygon class="rd-area" style="--d: {len(labels) * 90}ms" points="{P([(cx, cy), sc(a, r), sc(b, r)])}"/>')
            inside = r > .62                       # fatia grande: número dentro dela, em branco
            d = n * r * .6 if inside else n * r + 34
            px, py = cx + nx * d, cy + ny * d
            pct = f'{v:.1f}'.replace('.', ',').replace(',0', '') + '%'
            labels.append(f'<text class="rd-pct{" rd-pct--in" if inside else ""}" data-v="{v}" x="{px:.1f}" y="{py:.1f}" transform="rotate({ang:.1f} {px:.1f} {py:.1f})">{pct}</text>')
    return (f'<svg class="radar" viewBox="44 36 512 492" role="img" aria-label="Personalidade da marca: '
            + e(', '.join(f'{d} {values.get(d, 0)}%' for d in DIMENSOES if values.get(d))) + '">'
            + ''.join(out) + ''.join(labels) + '</svg>')


def slider(left, right, v):
    side = 'r' if v > .5 else ('l' if v < .5 else 'lr')          # no meio: os dois lados em destaque
    lo, hi = sorted((.5, v))
    return f'''          <li class="mood__row" style="--v: {v:.3f}; --lo: {lo:.3f}; --hi: {hi:.3f}">
            <p class="mood__labels"><span class="{"is-on" if "l" in side else ""}">{e(left)}</span><span class="{"is-on" if "r" in side else ""}">{e(right)}</span></p>
            <span class="mood__track" aria-hidden="true"><span class="mood__bar"></span><span class="mood__knob"></span></span>
            <span class="visually-hidden">{round(v * 100)}% em direção a {e(right)}</span>
          </li>'''


def case_media(c, cls=''):
    slug, nome, _ent, img, logo_w = c
    return (f'<img class="more-card__bg" src="../assets/img/projetos/{img}-bg.webp" alt="" loading="lazy" width="2200" height="1415">')


def more_section(i):
    n = len(CASES)
    order = [CASES[(i + k) % n] for k in range(1, n)]
    prev, img, other, big = order[0], order[1], order[2], order[3]
    also = order[4:6]
    tags = lambda c: ' · '.join(c[2].split())
    leia = '\n'.join(f'''        <a class="more-related__item" href="../{c[0]}/">
          <span class="more-card__title">{e(c[1])}</span>
          <span class="more-card__by">{e(tags(c))}</span>
        </a>''' for c in also)
    return f'''    <section class="art-more container" aria-label="Outros projetos">
      <div class="art-more__grid">
      <a class="more-card more-card--img more-card--case" href="../{img[0]}/">
        {case_media(img)}
        <span class="more-card__body">
          <span class="pill">Projeto</span>
          <span class="more-card__title">{e(img[1])}</span>
          <span class="more-card__by">{e(tags(img))}</span>
        </span>
      </a>
      <div class="more-stack">
        <a class="more-card more-card--text" href="../{prev[0]}/">
          <span class="more-card__kicker">&larr; Projeto anterior</span>
          <span class="more-card__title">{e(prev[1])}</span>
        </a>
        <a class="more-card more-card--text" href="../{other[0]}/">
          <span class="more-card__kicker">Projeto</span>
          <span class="more-card__title">{e(other[1])}</span>
        </a>
      </div>
      <a class="more-card more-card--center more-card--all" href="../biblioteca/#projetos">
        <span class="more-card__body">
          <span class="more-card__big">#Projetos</span>
          <span class="more-card__by">Ver todos os projetos</span>
        </span>
      </a>
      <div class="more-related">
        <p class="more-related__label">Veja também</p>
{leia}
      </div>
      </div>
    </section>'''


def build(i):
    slug = CASES[i][0]
    src = ROOT / 'content/cases' / f'{slug}.json'
    if not src.exists(): return None
    c = json.loads(src.read_text(encoding='utf-8'))
    services = ''.join(f'<li class="tag">{e(s)}</li>' for s in c['services'])
    attrs = ''.join(f'<li class="tag tag--lg">{e(s)}</li>' for s in c['attributes'])
    mood = '\n'.join(slider(*m) for m in c.get('moodboard') or [])
    img = lambda x: x if isinstance(x, list) else [x, 1920, 1080]
    gallery = '\n'.join(f'        <figure class="case-gallery__item"><img src="../{p}" alt="{e(c["name"])} — identidade da marca, imagem {k + 1}" width="{w}" height="{h}" loading="lazy"></figure>'
                        for k, (p, w, h) in enumerate(map(img, c['images'])))
    cover, cw, ch = img(c['cover'])
    br = c['brand_reminder']
    br_text = br['text'] if isinstance(br['text'], list) else [br['text']]
    br_html = '\n'.join(f'      <p class="case-br__text">{e(t)}</p>' for t in br_text)
    mood_card = f'''
      <article class="case-card">
        <h2 class="case-card__label">Moodboard</h2>
        <ul class="mood">
{mood}
        </ul>
      </article>''' if mood else ''

    main = f'''  <main class="article-page case-page">
    <section class="art container case-intro">
      <nav class="art-top" aria-label="Navegação do projeto">
        <a class="art-back" href="../biblioteca/#projetos"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg><span>Voltar<span class="case-back__more"> para os projetos</span></span></a>
      </nav>

      <header class="art-head case-head">
        <a class="pill" href="../biblioteca/#projetos">Projeto</a>
        <h1 class="art-title case-title">{e(c['name'])}</h1>
        <p class="case-lead">{e(c['description'])}</p>
        <ul class="tags case-services" aria-label="Serviços realizados">{services}</ul>
      </header>

      <a class="case-scroll" href="#dna" aria-label="Rolar para o conteúdo"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M6 14l6 6 6-6"/></svg></a>

    </section>

    <section class="container case-cards{"" if mood else " case-cards--2"}" id="dna" aria-label="DNA da marca">
      <article class="case-card case-card--attrs">
        <h2 class="case-card__label">Atributos</h2>
        <ul class="tags">{attrs}</ul>
      </article>
      <article class="case-card">
        <h2 class="case-card__label">Personalidade</h2>
        {radar(c['personality'])}
      </article>
{mood_card}
    </section>

    <section class="container case-cover-wrap">
      <figure class="art-cover case-cover">
        <img src="../{cover}" alt="{e(c['name'])} — painel da identidade da marca" width="{cw}" height="{ch}" fetchpriority="high">
      </figure>
    </section>

    <section class="container case-br" aria-labelledby="br-title">
      <p class="case-br__kicker">Brand Reminder <button type="button" class="case-br__info" data-dialog="br-dialog">(o que é?)</button></p>
      <h2 class="case-br__title" id="br-title">{e(br['title'])}</h2>
{br_html}
    </section>

    <dialog class="modal" id="br-dialog" aria-labelledby="br-dialog-title">
      <form method="dialog" class="modal__box">
        <button class="modal__close" aria-label="Fechar"><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M9 9l14 14M23 9L9 23"/></svg></button>
        <h2 class="modal__title" id="br-dialog-title">Brand Reminder</h2>
        <p class="modal__text">{e(BR_INFO)}</p>
      </form>
    </dialog>

    <section class="container case-gallery" aria-label="Imagens da marca">
{gallery}
    </section>

{more_section(i)}
  </main>
'''
    tpl = (ROOT / 'tools/post.template.html').read_text(encoding='utf-8')
    tpl = tpl.replace('  <meta property="article:published_time" content="{{PUBLISHED}}">\n', '')
    tpl = tpl.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    out = (tpl.replace('{{MAIN}}', main).replace('{{TITLE}}', e(f'Case {c["name"]}')).replace('{{SEO_TITLE}}', e(f'Case {c["name"]} | REMIND®'))
              .replace('{{DESC}}', e(c['description'])).replace('{{SLUG}}', slug).replace('{{COVER}}', cover))
    out = out.replace('<a href="../biblioteca/" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="../biblioteca/#projetos">projetos</a>', '<a href="../biblioteca/#projetos" aria-current="page">projetos</a>')
    # links para outros projetos sempre abrem em nova aba
    slugs = '|'.join(re.escape(x[0]) for x in CASES)
    out = re.sub(r'<a ([^>]*?)href="\.\./(' + slugs + r')/"(?![^>]*target=)', r'<a \1href="../\2/" target="_blank" rel="noopener"', out)
    dest = ROOT / slug / 'index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    return slug


if __name__ == '__main__':
    done = [s for s in (build(i) for i in range(len(CASES))) if s]
    print(f'{len(done)} projeto(s) gerado(s): {", ".join(done)}')
