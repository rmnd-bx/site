"""Otimização de carregamento, acessibilidade e SEO do site inteiro (todas as páginas index.html).

    python3 tools/site_perf.py

Rode depois de gerar ou editar qualquer página ou de mudar assets/css/*.css: o script é idempotente
(pode rodar quantas vezes quiser) e atualiza tudo no lugar. O que ele faz em cada página:

1. Fontes: tira o Google Fonts (Open Sans e Poppins agora são servidas pelo site, em assets/fonts/).
2. CSS: junta os .css locais da página, minifica e coloca inline no <head> num bloco
   <style data-css="...">, que é refeito a cada execução (nenhum CSS bloqueando a renderização).
3. Rastreadores: GTM, Meta Pixel e LinkedIn Insight carregam na 1ª interação ou 3,5 s após o load.
4. Imagens: cria versões menores (nome-480w.webp, -800w, -1200w, -1600w) das imagens grandes e
   coloca srcset/sizes, pro celular baixar só o tamanho que usa; recomprime as muito pesadas.
   A primeira imagem das grades de Biblioteca e Produtos carrega com prioridade (é o LCP no celular).
5. Textos alternativos: preenche alt vazio com uma descrição (capa do artigo, projeto, foto do autor...).
6. Dados estruturados (schema.org): Organization na home e Article em artigos e cases.
7. Indexação: só lp-modelo (modelo com textos-guia) e shop (redirecionamento) ficam com noindex.
   Também gera sitemap.xml e robots.txt na raiz.
"""
import html, json, pathlib, re
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://www.rmnd.com.br'
NOINDEX = {'lp-modelo', 'area-do-cliente'}   # redirecionamentos (tools/build-redirects.py) já saem sozinhos
# páginas que repetem outra: apontam o canonical para a versão principal e saem do sitemap
CANONICAL = {}   # ex.: {'pagina-repetida': 'pagina-principal'}
WIDTHS = (480, 800, 1200, 1600)
MARK_TRACK = 'carregam na 1ª interação'
# nomes dos produtos (para o alt das capas que levam às LPs)
PRODUTOS = {'lp-mapa': 'Mapa Jornada do Cliente: do Zero à Venda', 'lp-hub': 'HUB de Gestão',
            'lp-guia': 'Guia Estratégia de Vendas', 'livrobrandingevendas': 'livro Branding & Vendas',
            'jornada_empreendedor': 'Mapa Jornada do Cliente: do Zero à Venda'}
# largura que cada tipo de imagem ocupa na tela (medida no desktop 1440, tablet 1024 e celular 390)
SIZES = [
    (('project__bg', 'post__bg', 'more-card__bg', 'post__media', 'more-card', 'article__img'),
     '(max-width: 820px) 90vw, (max-width: 1100px) 40vw, 34vw'),
    (('art-cover', 'case-gallery__item', 'case-cover'), '(max-width: 820px) 90vw, 90vw'),
    (('art-fig',), '(max-width: 820px) 90vw, 720px'),
    (('art-author__avatar',), '40px'),
]


def minify_css(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\s*([{};,>])\s*', r'\1', s)
    return s.replace(';}', '}').strip()


def inline_css(files, up):
    css = '\n'.join((ROOT / 'assets/css' / f).read_text(encoding='utf-8') for f in files)
    css = css.replace('url("../fonts/', f'url("{up}assets/fonts/').replace('url("../img/', f'url("{up}assets/img/')
    return f'<style data-css="{",".join(files)}">{minify_css(css)}</style>'


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


TITULOS = {}


def ler_titulos():
    TITULOS.clear()
    for f in ROOT.glob('*/index.html'):
        m = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text(encoding='utf-8'), re.S)
        if m:
            TITULOS[f.parent.name] = plain(m.group(1))


# ---------- imagens ----------
def variantes(path, widths=WIDTHS):
    """Cria as versões menores de uma imagem local e devolve [(arquivo, largura)] (inclui a original)."""
    try:
        im = Image.open(path)
    except Exception:
        return []
    w0 = im.width
    out = []
    for w in widths:
        if w >= w0 * .85:
            continue
        v = path.with_name(f'{path.stem}-{w}w.webp')
        if not v.exists():
            h = round(im.height * w / w0)
            im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').resize((w, h), Image.LANCZOS) \
              .save(v, 'WEBP', quality=78, method=6)
        out.append((v, w))
    return out + [(path, w0)] if out else []


def sizes_for(tag, ctx):
    for classes, sz in SIZES:
        if any(re.search(rf'class="[^"]*\b{c}\b', tag + ctx) for c in classes):
            return sz
    return '(max-width: 820px) 90vw, 50vw'


def alt_for(page, s, pos, tag, src):
    before = s[max(0, pos - 600):pos]
    after = s[pos:pos + 600]
    # dentro de um link para outra página do site
    a = before.rfind('<a ')
    if a != -1 and '</a>' not in before[a:]:
        m = re.search(r'href="(?:\.\./)?([^"/#?]+)/?"', before[a:])
        if m:
            alvo = m.group(1)
            if alvo in PRODUTOS:
                return f'Capa do {PRODUTOS[alvo]}'
            if alvo.startswith('case-') or alvo == 'nion':
                return f'Projeto {TITULOS.get(alvo, alvo)}: imagem de capa'
            if alvo in TITULOS:
                return f'Capa do artigo: {TITULOS[alvo]}'
    # foto de quem escreve
    if 'art-author__avatar' in before[-200:]:
        m = re.search(r'art-author__name">(.*?)</p>', after, re.S)
        if m:
            n = plain(m.group(1))
            return n if 'logo' in src else f'Foto de {n}'
    # capa do próprio artigo/case
    if '/posts/' in src or 'fetchpriority="high"' in tag:
        return f'Capa: {TITULOS.get(page, "")}'.rstrip(': ')
    # card com título logo depois da imagem
    m = re.match(r'\s*<h[23][^>]*>(.*?)</h[23]>', after[len(tag):], re.S)
    if m:
        return f'Ilustração: {plain(m.group(1))}'
    return TITULOS.get(page, 'REMIND®')


def imagens(page, s, up):
    out, last = [], 0
    first_grid = 'fetchpriority="high"' not in s
    for m in re.finditer(r'<img\b[^>]*>', s):
        tag = m.group(0)
        new = tag
        src = re.search(r'src="([^"]+)"', tag)
        src = src.group(1) if src else ''
        local = src.startswith(up + 'assets/img/') if up else src.startswith('assets/img/')
        # alt
        # alt vazio ganha descrição; os que o próprio script preencheu (data-alt="auto") são refeitos a cada execução
        if local and (re.search(r'\salt=""', new) or 'data-alt="auto"' in new):
            alt = html.escape(alt_for(page, s, m.start(), tag, src), quote=True)
            new = re.sub(r'\salt="[^"]*"( data-alt="auto")?', f' alt="{alt}" data-alt="auto"', new, count=1)
        # srcset
        if local and 'srcset=' not in new and re.search(r'\.(webp|jpe?g|png)$', src):
            path = ROOT / src[len(up):]
            ctx = s[max(0, m.start() - 300):m.start()]
            avatar = 'art-author__avatar' in ctx[-120:]
            vs = variantes(path, (96,) if avatar else WIDTHS) if path.exists() else []
            if vs:
                srcset = ', '.join(f'{src.rsplit("/", 1)[0]}/{v.name} {w}w' for v, w in vs)
                new = new.replace(f'src="{src}"', f'src="{src}" srcset="{srcset}" sizes="{sizes_for(tag, ctx[-200:])}"', 1)
        # LCP: primeira imagem das grades de Biblioteca/Produtos sem lazy e com prioridade
        if first_grid and page in ('biblioteca', 'produtos') and 'loading="lazy"' in new:
            new = new.replace(' loading="lazy"', ' fetchpriority="high"', 1)
            first_grid = False
        out.append(s[last:m.start()] + new)
        last = m.end()
    return ''.join(out) + s[last:]


def recomprimir():
    """Imagens webp muito pesadas (> 150 KB) são regravadas com qualidade 80 se ficarem 25% menores."""
    feito = ROOT / 'tools/.recomprimidas.txt'   # já testadas (não refaz a cada execução)
    vistos = set(feito.read_text().split('\n')) if feito.exists() else set()
    for p in (ROOT / 'assets/img').rglob('*.webp'):
        rel = str(p.relative_to(ROOT))
        if re.search(r'-\d+w$', p.stem) or p.stat().st_size < 150_000 or rel in vistos:
            continue
        vistos.add(rel)
        im = Image.open(p)
        if getattr(im, 'is_animated', False):
            continue
        tmp = p.with_suffix('.tmp.webp')
        im.save(tmp, 'WEBP', quality=80, method=6)
        if tmp.stat().st_size < p.stat().st_size * .75:
            tmp.replace(p)
        else:
            tmp.unlink()
    feito.write_text('\n'.join(sorted(v for v in vistos if v)))


# ---------- página ----------
def rastreadores(s):
    if MARK_TRACK in s or '<!-- Google Tag Manager -->' not in s:
        return s
    a = s.index('  <!-- Google Tag Manager -->'); b = s.index('</head>')
    corpos = re.findall(r'<script>(.*?)</script>', s[a:b], flags=re.S)
    if len(corpos) != 3:
        return s
    loader = ('  <!-- GTM, Meta Pixel e LinkedIn Insight: carregam na 1ª interação ou 3,5 s após o load -->\n'
              '  <script>(function(){var ok=0,ev=["scroll","pointerdown","keydown","touchstart","mousemove"];'
              'function go(){if(ok)return;ok=1;ev.forEach(function(e){removeEventListener(e,go)});'
              + ''.join(f'try{{{c}}}catch(x){{}}' for c in corpos) +
              '}ev.forEach(function(e){addEventListener(e,go,{passive:true})});'
              'addEventListener("load",function(){setTimeout(go,3500)});})();</script>\n')
    return s[:a] + loader + s[b:]


ORG = {'@type': 'Organization', 'name': 'REMIND®', 'alternateName': 'REMIND® | The BX Agency', 'url': SITE + '/',
       'logo': SITE + '/assets/img/logo-remind-branco.svg', 'telephone': '+55 11 94443-9673',
       'address': {'@type': 'PostalAddress', 'streetAddress': 'Avenida Paulista, 302', 'addressLocality': 'São Paulo',
                   'addressRegion': 'SP', 'addressCountry': 'BR'},
       'sameAs': ['https://www.instagram.com/remind.bx/', 'https://www.linkedin.com/company/remindbx/',
                  'https://open.spotify.com/playlist/3WauMzS51lKrFX09kxdNVT']}


def meta(s, prop):
    m = re.search(rf'<meta (?:property|name)="{re.escape(prop)}" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else None


def dados_estruturados(page, s):
    s = re.sub(r'  <script type="application/ld\+json" data-ld="auto">.*?</script>\n', '', s, flags=re.S)
    if page == '':
        ld = [dict(ORG, **{'@context': 'https://schema.org'}),
              {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'REMIND®', 'url': SITE + '/', 'inLanguage': 'pt-BR'}]
    elif meta(s, 'og:type') == 'article':
        autor = re.search(r'class="art-meta"><span>Por <b>(.*?)</b>', s)
        autor = plain(autor.group(1)) if autor else 'REMIND®'
        art = {'@context': 'https://schema.org', '@type': 'Article', 'headline': TITULOS.get(page, meta(s, 'og:title')),
               'description': meta(s, 'description'), 'image': meta(s, 'og:image'), 'inLanguage': 'pt-BR',
               'mainEntityOfPage': meta(s, 'og:url'),
               'author': {'@type': 'Organization', 'name': 'REMIND®', 'url': SITE + '/'} if autor.startswith('REMIND')
               else {'@type': 'Person', 'name': autor},
               'publisher': {'@type': 'Organization', 'name': 'REMIND®', 'logo': {'@type': 'ImageObject', 'url': ORG['logo']}}}
        if meta(s, 'article:published_time'):
            art['datePublished'] = meta(s, 'article:published_time')
        ld = [{k: v for k, v in art.items() if v}]
    else:
        return s
    bloco = ''.join(f'  <script type="application/ld+json" data-ld="auto">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    return s.replace('</head>', bloco + '</head>', 1)


def otimizar_pagina(f):
    ler_titulos()   # títulos atuais das páginas (usados nos alts e no schema)
    page = f.parent.name if f.parent != ROOT else ''
    up = '../' if page else ''
    s = f.read_text(encoding='utf-8')
    if 'http-equiv="refresh"' in s:   # páginas de redirecionamento (tools/build-redirects.py)
        return False
    o = s
    # 1. Google Fonts
    s = re.sub(r'  <link rel="preconnect" href="https://fonts\.g(oogleapis|static)\.com"[^>]*>\n', '', s)
    s = re.sub(r'  <link rel="stylesheet" href="https://fonts\.googleapis\.com[^"]*">\n', '', s)
    # 2. CSS inline (refaz o bloco se já existir)
    m = re.search(r'<style data-css="([^"]+)">.*?</style>', s, re.S)
    if m:
        s = s[:m.start()] + inline_css(m.group(1).split(','), up) + s[m.end():]
    else:
        links = re.findall(rf'  <link rel="stylesheet" href="{re.escape(up)}assets/css/([\w-]+\.css)">\n', s)
        if links:
            bloco = ''.join(f'  <link rel="stylesheet" href="{up}assets/css/{x}">\n' for x in links)
            if bloco in s:
                s = s.replace(bloco, f'  {inline_css(links, up)}\n')
    # 3. rastreadores
    s = rastreadores(s)
    # 4/5. imagens e alts
    s = imagens(page, s, up)
    # LCP: a imagem com prioridade é pré-carregada com o mesmo srcset (sem baixar a versão grande à toa)
    m = re.search(r'<img\b[^>]*fetchpriority="high"[^>]*>', s)
    if m and 'srcset="' in m.group(0):
        t = m.group(0)
        src = re.search(r'src="([^"]+)"', t).group(1)
        pre = (f'  <link rel="preload" href="{src}" as="image" imagesrcset="{re.search(r"srcset=.([^\"]+)", t).group(1)}" '
               f'imagesizes="{re.search(r"sizes=.([^\"]+)", t).group(1)}" fetchpriority="high">\n')
        s = re.sub(rf'  <link rel="preload" href="{re.escape(src)}" as="image"[^>]*>\n', '', s)
        i = s.index('  <link rel="preload"') if '  <link rel="preload"' in s else s.index('  <style data-css')
        s = s[:i] + pre + s[i:]
    s = dados_estruturados(page, s)
    # 7. indexação
    if page not in NOINDEX:
        s = re.sub(r'  <meta name="robots" content="noindex[^"]*">\n', '', s)
    if page in CANONICAL:
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}/{CANONICAL[page]}">', s)
    if s != o:
        f.write_text(s, encoding='utf-8')
        return True
    return False


def sitemap():
    urls = []
    for f in sorted([ROOT / 'index.html'] + list(ROOT.glob('*/index.html'))):
        page = f.parent.name if f.parent != ROOT else ''
        s = f.read_text(encoding='utf-8')
        if page in NOINDEX or page in CANONICAL or 'noindex' in s:
            continue
        m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        urls.append(m.group(1) if m else f'{SITE}/{page}')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    (ROOT / 'sitemap.xml').write_text(xml, encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')
    return len(urls)


def run():
    recomprimir()
    n = sum(otimizar_pagina(f) for f in [ROOT / 'index.html'] + sorted(ROOT.glob('*/index.html')))
    print(f'site_perf: {n} páginas atualizadas, {sitemap()} URLs no sitemap.xml')


if __name__ == '__main__':
    run()
