"""Gera a página de cada post da Biblioteca (artigos e ferramentas) a partir de content/posts/<slug>.json,
usando o layout aprovado (tools/post.template.html).

    python3 tools/build-posts.py

Para editar um post: altere o JSON dele (body_html, cta, autor…) e rode o comando acima.
"""
import datetime, html, json, pathlib, re, sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from posts_data import ARTIGOS, FERRAMENTAS          # noqa: E402

SITE = 'https://www.rmnd.com.br/'
MESES = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
e = lambda s: html.escape(s or '', quote=True)


def cat(slug):
    return ('ferramenta', 'Ferramenta', 'ferramentas') if slug in FERRAMENTAS else ('artigo', 'Artigo', 'artigos')


def fmt_date(iso):
    d = datetime.date.fromisoformat(iso[:10])
    return d.isoformat(), f'{d.day} {MESES[d.month - 1]} {d.year}'


def related(i):
    """Escolhe os posts da faixa final: post anterior (mais antigo), um com imagem (de preferência
    uma ferramenta), um artigo e dois em “Leia também”. Sem repetir e sem o próprio post."""
    n = len(ARTIGOS)
    order = [ARTIGOS[(i + k) % n] for k in range(1, n)]          # a partir do mais antigo seguinte
    prev = order[0]
    rest = [a for a in order[1:]]
    img = next((a for a in rest if a[0] in FERRAMENTAS), rest[0]); rest.remove(img)
    other, also = rest[0], rest[1:3]
    return prev, img, other, also


def more_section(i):
    prev, img, other, also = related(i)
    big = ARTIGOS[(i + 4) % len(ARTIGOS)]
    if big[0] in (prev[0], img[0], other[0], also[0][0], also[1][0]) or big[0] == ARTIGOS[i][0]:
        big = next(a for a in ARTIGOS if a[0] not in (prev[0], img[0], other[0], also[0][0], also[1][0], ARTIGOS[i][0]))
    leia = '\n'.join(f'''        <a class="more-related__item" href="../{a[0]}/">
          <span class="more-card__title">{e(a[1])}</span>
          <span class="more-card__by">{cat(a[0])[1]}</span>
        </a>''' for a in also)
    return f'''    <section class="art-more container" aria-label="Outras postagens">
      <div class="art-more__grid">
      <a class="more-card more-card--img" href="../{img[0]}/">
        <img src="../assets/img/biblioteca/{img[3]}.webp" alt="" loading="lazy" width="1200" height="675">
        <span class="more-card__body">
          <span class="pill">{cat(img[0])[1]}</span>
          <span class="more-card__title">{e(img[1])}</span>
          <span class="more-card__by">REMIND®</span>
        </span>
      </a>
      <div class="more-stack">
        <a class="more-card more-card--text" href="../{prev[0]}/">
          <span class="more-card__kicker">&larr; Post anterior</span>
          <span class="more-card__title">{e(prev[1])}</span>
        </a>
        <a class="more-card more-card--text" href="../{other[0]}/">
          <span class="more-card__kicker">{cat(other[0])[1]}</span>
          <span class="more-card__title">{e(other[1])}</span>
        </a>
      </div>
      <a class="more-card more-card--img more-card--center" href="../biblioteca/">
        <img src="../assets/img/biblioteca/{big[3]}.webp" alt="" loading="lazy" width="1200" height="675">
        <span class="more-card__body">
          <span class="more-card__big">#Biblioteca</span>
          <span class="more-card__by">Ver todos os posts</span>
        </span>
      </a>
      <div class="more-related">
        <p class="more-related__label">Leia também</p>
{leia}
      </div>
      </div>
    </section>'''


def build(i):
    slug, title, resumo, _img = ARTIGOS[i]
    p = json.loads((ROOT / 'content/posts' / f'{slug}.json').read_text(encoding='utf-8'))
    _c, label, hashname = cat(slug)
    iso, date_txt = fmt_date(p['published'])
    authors = p.get('authors') or []
    names = [e(x['name']) for x in authors]
    by = (', '.join(names[:-1]) + ' e ' + names[-1]) if len(names) > 1 else (names[0] if names else 'REMIND®')
    url = SITE + slug
    u = quote(url, safe='')
    t = quote(title, safe='')

    body = '\n'.join('        ' + l if l.strip() else l for l in p['body_html'].split('\n'))
    cta = ''
    if p.get('cta'):
        c = p['cta']
        ext = '' if c['href'].startswith('../') else ' target="_blank" rel="noopener"'
        cta = f'''
      <aside class="art-cta">
        <h2>{c['title']}</h2>
        <p>{c['text']}</p>
        <a class="btn-pill" href="{e(c['href'])}"{ext}>{c['button']}</a>
      </aside>
'''
    if authors:
        author = '\n'.join(f'''        <div class="art-author">
          <span class="art-author__avatar art-author__avatar--photo"><img src="../{x['photo']}" alt="" width="64" height="64" loading="lazy"></span>
          <p class="art-author__name"><a href="{e(x['url'])}" target="_blank" rel="noopener">{e(x['name'])}</a></p>
          <p class="art-author__role">{e(x['role'])}</p>
        </div>''' for x in authors)
        if len(authors) > 1: author = '        <div class="art-authors">\n' + author + '\n        </div>'
    else:
        author = '''        <div class="art-author">
          <span class="art-author__avatar"><img src="../assets/img/logo-remind-branco.svg" alt="" width="132" height="44"></span>
          <p class="art-author__name">REMIND®</p>
          <p class="art-author__role">The BX Agency</p>
        </div>'''

    main = f'''  <main class="article-page">
    <article class="art container">
      <nav class="art-top" aria-label="Navegação do post">
        <a class="art-back" href="../biblioteca/"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg><span>Voltar para a biblioteca</span></a>
      </nav>

      <header class="art-head">
        <a class="pill" href="../biblioteca/#{hashname}">{label}</a>
        <h1 class="art-title">{e(title)}</h1>
        <p class="art-meta"><span>Por <b>{by}</b></span><span aria-hidden="true">/</span><time datetime="{iso}">{date_txt}</time><span aria-hidden="true">/</span><span>{p['reading_min']} min de leitura</span></p>
      </header>

      <figure class="art-cover">
        <img src="../{p['cover']}" alt="{e(p.get('cover_alt'))}" width="1920" height="1080" fetchpriority="high">
      </figure>

      <div class="art-body">
{body}
      </div>
{cta}
      <div class="art-end">
        <div class="art-share">
          <p class="art-share__label">Gostou? Compartilhe</p>
          <ul class="art-share__list">
            <li><a href="https://www.linkedin.com/sharing/share-offsite/?url={u}" target="_blank" rel="noopener" aria-label="Compartilhar no LinkedIn"><svg><use href="#i-linkedin"/></svg></a></li>
            <li><a href="https://api.whatsapp.com/send?text={t}%20{u}" target="_blank" rel="noopener" aria-label="Compartilhar no WhatsApp"><svg><use href="#i-whatsapp"/></svg></a></li>
            <li><a href="mailto:?subject={t}&amp;body={u}" aria-label="Compartilhar por e-mail"><svg><use href="#i-mail"/></svg></a></li>
            <li><button type="button" class="art-share__copy" data-copy aria-label="Copiar link"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/></svg></button></li>
          </ul>
        </div>
{author}
      </div>
    </article>

{more_section(i)}
  </main>
'''
    tpl = (ROOT / 'tools/post.template.html').read_text(encoding='utf-8')
    out = (tpl.replace('{{MAIN}}', main).replace('{{TITLE}}', e(title.rstrip('.'))).replace('{{SEO_TITLE}}', e(p['seo_title']))
              .replace('{{DESC}}', e(p['description'])).replace('{{SLUG}}', slug).replace('{{PUBLISHED}}', p['published'])
              .replace('{{COVER}}', p['cover']))
    # links para posts (artigos e ferramentas) sempre abrem em nova aba
    slugs = '|'.join(re.escape(x[0]) for x in ARTIGOS)
    out = re.sub(r'<a ([^>]*?)href="\.\./(' + slugs + r')/"(?![^>]*target=)', r'<a \1href="../\2/" target="_blank" rel="noopener"', out)
    dest = ROOT / slug / 'index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    return slug


if __name__ == '__main__':
    done = [build(i) for i in range(len(ARTIGOS)) if (ROOT / 'content/posts' / f'{ARTIGOS[i][0]}.json').exists()]
    print(f'{len(done)} posts gerados')
