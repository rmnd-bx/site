"""Otimizações de carregamento das landing pages de vendas (Branding & Vendas e modelo de LP).

Usado no fim de tools/build-branding-vendas.py e tools/build-lp-modelo.py:
- tira a Poppins do Google Fonts (não é usada nessas páginas) e as conexões antecipadas pra ela;
- pré-carrega só as fontes da primeira dobra (Firs Bold e Regular, em WOFF2);
- junta style.css + jornada.css + branding-vendas.css, minifica e coloca inline no <head>
  (nenhum CSS bloqueando a renderização);
- adia GTM, Meta Pixel e LinkedIn Insight até a primeira interação (rolar, tocar, clicar, teclar)
  ou 3,5 s depois do carregamento, o que vier primeiro.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ['style.css', 'jornada.css', 'branding-vendas.css']


def minify_css(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\s*([{};,>])\s*', r'\1', s)
    s = s.replace(';}', '}')
    return s.strip()


def inline_css():
    css = '\n'.join((ROOT / 'assets/css' / f).read_text(encoding='utf-8') for f in CSS)
    # caminhos relativos ao CSS (assets/css/) viram relativos à página (pasta de 1º nível)
    css = css.replace('url("../fonts/', 'url("../assets/fonts/').replace('url("../img/', 'url("../assets/img/')
    return minify_css(css)


def otimizar(out):
    # 1. sem Google Fonts
    out = re.sub(r'  <link rel="preconnect" href="https://fonts\.g(oogleapis|static)\.com"[^>]*>\n', '', out)
    out = re.sub(r'  <link rel="stylesheet" href="https://fonts\.googleapis\.com[^"]*">\n', '', out)
    # 2. pré-carrega as fontes da primeira dobra
    out = re.sub(r'  <link rel="preload" href="\.\./assets/fonts/[^"]+" as="font"[^>]*>\n', '', out)
    pre = ''.join(f'  <link rel="preload" href="../assets/fonts/TTFirsNeue-{w}.woff2" as="font" type="font/woff2" crossorigin>\n'
                  for w in ('Bold', 'Regular'))
    i = out.index('  <link rel="stylesheet" href="../assets/css/style.css">')
    out = out[:i] + pre + out[i:]
    # 3. CSS inline
    links = ''.join(f'  <link rel="stylesheet" href="../assets/css/{f}">\n' for f in CSS)
    assert links in out, 'links de CSS fora do esperado'
    out = out.replace(links, f'  <style data-css="{",".join(CSS)}">{inline_css()}</style>\n')
    # 4. rastreadores adiados
    a = out.index('  <!-- Google Tag Manager -->'); b = out.index('</head>')
    corpos = re.findall(r'<script>(.*?)</script>', out[a:b], flags=re.S)
    assert len(corpos) == 3, 'esperava GTM, Meta Pixel e LinkedIn'
    loader = ('  <!-- GTM, Meta Pixel e LinkedIn Insight: carregam na 1ª interação ou 3,5 s após o load -->\n'
              '  <script>(function(){var ok=0,ev=["scroll","pointerdown","keydown","touchstart","mousemove"];'
              'function go(){if(ok)return;ok=1;ev.forEach(function(e){removeEventListener(e,go)});'
              + ''.join(f'try{{{c}}}catch(x){{}}' for c in corpos) +
              '}ev.forEach(function(e){addEventListener(e,go,{passive:true})});'
              'addEventListener("load",function(){setTimeout(go,3500)});})();</script>\n')
    return out[:a] + loader + out[b:]
