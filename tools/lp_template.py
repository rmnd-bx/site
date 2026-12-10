"""Motor do template de landing page de vendas (estrutura do Branding & Vendas, em 10 sessões).

Cada LP é um script curto que define os textos e chama gerar(globals()):
    tools/build-lp-modelo.py  → lp-modelo/  (textos-guia)
    tools/build-lp-mapa.py    → lp-mapa/    (Mapa Jornada do Cliente)

Campos (os marcados com * são opcionais):
  DESTINO, CHECKOUT, WHATSAPP, BOTAO, PRECO, PARCELAS, PRECO_DE*, TITLE*, DESCRIPTION*, INDEXAR* (False)
  GRATIS* (True: preço vira "Grátis", sem formas de pagamento; com GARANTIA = None some o selo de 7 dias)
  1 HERO        TAG, TITULO (aceita <em>), SUBTITULO, FEATURES
  2 ARGUMENTOS  [(título, texto ou lista de parágrafos), ...] — alterna texto|imagem e imagem|texto
  3 PRODUTO     PRODUTO_TITULO, PRODUTO_TEXTO
  4 NÚMEROS     NUMEROS_TITULO, NUMEROS [(número, texto)]
  5 RECEBE      RECEBE_TITULO, ITENS [(título, texto)], BONUS* (título, texto)
  6 OFERTA      OFERTA_TITULO, OFERTA [itens], GARANTIA*, ENTREGA*
  7 DEPOIMENTOS DEPOIMENTOS [(texto, nome)], DEPO_TITULO* — lista vazia tira a sessão
  8 AUTOR       AUTOR_KICKER* ('Quem escreve'), AUTOR, AUTOR_BIO (texto ou lista de parágrafos)
                ou AUTORES [(kicker, nome, bio)] pra mais de uma pessoa (um card por pessoa, alternando o lado da foto)
  9 FAQ         FAQ [(pergunta, resposta)] — resposta: texto, ou lista de partes (texto | lista de itens em HTML)
  10 FECHAMENTO LOGO_HTML* (senão, marcação "Logo do produto"), FINAL_TITULO, FINAL_TEXTO
Visual: jornada.css + branding-vendas.css (classes bv-*), os mesmos da página do Branding & Vendas.
"""
import html, pathlib

from lp_perf import otimizar

ROOT = pathlib.Path(__file__).resolve().parent.parent

# LPs fora do ar enquanto são revisadas: os geradores escrevem em _previa/<pasta>/ (não publicada;
# veja em localhost:8765/_previa/lp-mapa/ etc.) e os endereços públicos redirecionam pra home
# (tools/build-redirects.py). Pra publicar: True aqui, tire as LPs de REDIRECTS e rode os geradores.
LPS_NO_AR = False


def destino(rel):
    return ROOT / (rel if LPS_NO_AR else '_previa/' + rel)
e = lambda s: html.escape(s, quote=True)
CHECK = '<svg class="jz-check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
GARANTIA = 'Abra o material e faça os primeiros exercícios. Se não servir pra você, peça o reembolso em até 7 dias.'
ENTREGA = 'O acesso chega por e-mail, com o link da área de membros, depois da confirmação do pagamento.'


def ph(cls, label, nota=''):
    small = f'<br><small>{nota}</small>' if nota else ''
    return f'<div class="bv-ph {cls}" role="img" aria-label="{label}"><span>Imagem{small}</span></div>'


def gerar(c):
    g = lambda k, d=None: c.get(k, d)
    externo = c['CHECKOUT'].startswith('http')
    alvo = ' target="_blank" rel="noopener"' if externo else ''

    def cta(cls=''):
        return (f'<a class="jz-btn {cls}" href="{c["CHECKOUT"]}"{alvo} data-cta>'
                f'{e(c["BOTAO"])}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>')

    def head_block(kicker, titulo, extra=''):
        return f'''<header class="jz-head">
          <p class="jz-kicker">{kicker}</p>
          <h2 class="jz-title"{extra}>{titulo}</h2>
        </header>'''

    def resposta(a):
        if isinstance(a, str):
            return f'<p>{e(a)}</p>'
        return ''.join('<ul>' + ''.join(f'<li>{x}</li>' for x in p) + '</ul>' if isinstance(p, list) else f'<p>{e(p)}</p>'
                       for p in a)

    features = ''.join(f'<li>{e(p)}</li>' for p in c['FEATURES'])
    rows = []
    for i, (t, d) in enumerate(c['ARGUMENTOS']):
        media = ph('bv-row__media', 'Imagem da seção')
        paras = ''.join(f'\n          <p class="jz-p">{e(x)}</p>' for x in ([d] if isinstance(d, str) else d))
        texto = f'''<div class="bv-row__text">
          <h2 class="jz-title">{e(t)}</h2>{paras}
        </div>'''
        a, b = (media, texto) if i % 2 else (texto, media)
        rows.append(f'''      <div class="bv-row{' bv-row--rev' if i % 2 else ''} reveal">
        {a}
        {b}
      </div>''')
    rows = '\n'.join(rows)
    numeros = '\n'.join(f'        <li class="reveal"><b>{e(n)}</b><span>{e(t)}</span></li>' for n, t in c['NUMEROS'])
    itens = '\n'.join(f'''        <article class="jz-inc bv-inc reveal">
          {ph('bv-inc__ph', f'Imagem do item {i}')}
          <div class="bv-inc__body"><h3>{e(t)}</h3><p>{e(d)}</p></div>
        </article>''' for i, (t, d) in enumerate(c['ITENS'], 1))
    if g('BONUS'):
        bt, bd = c['BONUS']
        itens += f'''
        <article class="jz-inc bv-inc bv-inc--bonus reveal">
          {ph('bv-inc__ph', 'Imagem do bônus')}
          <div class="bv-inc__body"><p class="bv-inc__tag">Bônus</p><h3>{e(bt)}</h3><p>{e(bd)}</p></div>
        </article>'''

    def _depo(oculto):
        extra = ' aria-hidden="true"' if oculto else ''
        return '\n'.join(f'''          <figure class="jz-quote bv-quote"{extra}>
            <blockquote><p>{e(q)}</p></blockquote>
            <figcaption>{e(a)}</figcaption>
          </figure>''' for q, a in c['DEPOIMENTOS'])
    depo = _depo(False) + '\n' + _depo(True)
    oferta = ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in c['OFERTA'])
    faq = '\n'.join(f'''          <details class="jz-faq__item">
            <summary><span class="jz-faq__n">{i:02d}</span><span class="jz-faq__q">{e(q)}</span><span class="jz-faq__icon" aria-hidden="true"></span></summary>
            <div class="jz-faq__a">{resposta(a)}</div>
          </details>''' for i, (q, a) in enumerate(c['FAQ'], 1))
    autores = g('AUTORES') or [(g('AUTOR_KICKER', 'Quem escreve'), c['AUTOR'], c['AUTOR_BIO'])]
    cards = []
    for i, (kick, nome, bio) in enumerate(autores):
        bio = ''.join(f'\n          <p class="jz-p">{e(p)}</p>' for p in ([bio] if isinstance(bio, str) else bio))
        texto = f'''<div class="bv-row__text">
          <p class="jz-kicker">{e(kick)}</p>
          <h2 class="jz-title">{e(nome)}</h2>{bio}
        </div>'''
        foto = ph('bv-row__media bv-row__photo', 'Foto' if len(autores) == 1 else f'Foto de {e(nome)}')
        x, y = (foto, texto) if i % 2 else (texto, foto)
        cards.append(f'''      <div class="bv-row bv-author-card{' bv-row--rev' if i % 2 else ''} reveal">
        {x}
        {y}
      </div>''')
    autores_html = '\n'.join(cards)
    garantia = g('GARANTIA', GARANTIA)
    garantia_html = f'''
          <div class="bv-guarantee">
            <span class="jz-guarantee__seal" aria-hidden="true">7<small>dias</small></span>
            <div>
              <h3>7 dias pra decidir</h3>
              <p>{e(garantia)}</p>
            </div>
          </div>''' if garantia else ''
    if g('GRATIS', False):
        de, valor, pay = '100% gratuito', 'Grátis', ''
    else:
        de = f'De <s>R$ {c["PRECO_DE"]}</s> por' if g('PRECO_DE') else 'Pagamento único'
        valor = f'<span class="jz-offer__cur">R$</span>{c["PRECO"]}'
        pay = '\n          <p class="jz-offer__pay">Pix · Boleto · Débito · Crédito</p>'
    depo_html = f'''    <!-- SESSÃO 7 - DEPOIMENTOS (carrossel em loop; a lista é repetida pra emendar sem salto) -->
    <section class="jz-section bv-depo">
      <div class="container">{head_block('Depoimentos', e(g('DEPO_TITULO', 'O que os clientes disseram')))}</div>
      <div class="container"><div class="bv-marquee" role="region" aria-label="Depoimentos">
        <div class="bv-marquee__track">
{depo}
        </div>
      </div></div>
      <p class="container jz-center bv-mt">{cta()}</p>
    </section>
''' if c['DEPOIMENTOS'] else ''
    logo = g('LOGO_HTML') or '<div class="bv-ph bv-final__logo" role="img" aria-label="Logo do produto"><span>Logo do produto</span></div>'

    title = g('TITLE', 'Landing page | REMIND®')
    head = f'  <title>{e(title)}</title>\n'
    if g('DESCRIPTION'):
        head += f'  <meta name="description" content="{e(c["DESCRIPTION"])}">\n'
    if not g('INDEXAR', False):
        head += '  <meta name="robots" content="noindex, nofollow">\n'
    else:   # página pública: endereço oficial e prévia de compartilhamento
        url = 'https://www.rmnd.com.br/' + c['DESTINO'].split('/')[0]
        head += (f'  <link rel="canonical" href="{url}">\n'
                 '  <meta property="og:type" content="product">\n  <meta property="og:site_name" content="REMIND®">\n'
                 f'  <meta property="og:title" content="{e(title)}">\n'
                 + (f'  <meta property="og:description" content="{e(c["DESCRIPTION"])}">\n' if g('DESCRIPTION') else '')
                 + f'  <meta property="og:url" content="{url}">\n'
                 '  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/og-image.jpg">\n'
                 '  <meta name="twitter:card" content="summary_large_image">\n')
    head += '  <link rel="icon" href="../favicon.ico">\n  <meta name="theme-color" content="#000000">\n\n'

    main_html = f'''  <main class="jz bv">
    <!-- SESSÃO 1 - HERO -->
    <section class="bv-hero" aria-labelledby="bv-h1">
      <div class="container bv-hero__inner">
        <div class="bv-hero__text">
          <p class="jz-badge">{e(c['TAG'])}</p>
          <h1 id="bv-h1" class="bv-hero__title">{c['TITULO']}</h1>
          <p class="bv-hero__sub">{e(c['SUBTITULO'])}</p>
          <div class="bv-hero__actions" id="jz-hero-cta">{cta()}</div>
        </div>
        {ph('', 'Imagem principal do produto', 'imagem principal do produto')}
      </div>
      <div class="container"><ul class="bv-facts" aria-label="Destaques do produto">{features}</ul></div>
    </section>

    <!-- SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR -->
    <section class="container bv-split">
{rows}
    </section>

    <!-- SESSÃO 3 - O PRODUTO -->
    <section class="container bv-product" aria-labelledby="bv-product-title">
      <div class="bv-product__box reveal">
        <h2 class="bv-product__title" id="bv-product-title">{e(c['PRODUTO_TITULO'])}</h2>
        <p class="bv-product__text">{e(c['PRODUTO_TEXTO'])}</p>
        {cta()}
      </div>
    </section>

    <!-- SESSÃO 4 - EM NÚMEROS -->
    <section class="container bv-stats" aria-labelledby="bv-stats-title">
      {head_block('Em números', e(c['NUMEROS_TITULO']), ' id="bv-stats-title"')}
      <ul>
{numeros}
      </ul>
    </section>

    <!-- SESSÃO 5 - O QUE VOCÊ RECEBE -->
    <section class="jz-section container" id="capitulos">
      {head_block('O que você recebe', e(c['RECEBE_TITULO']))}
      <div class="jz-incs bv-incs">
{itens}
      </div>
    </section>

    <!-- SESSÃO 6 - OFERTA -->
    <section class="jz-section container jz-offer-wrap" id="oferta" aria-labelledby="bv-offer-title">
      <div class="jz-offer reveal">
        <div class="jz-offer__list">
          <h2 class="jz-title" id="bv-offer-title">{e(c['OFERTA_TITULO'])}</h2>
          <ul class="jz-list jz-list--offer bv-offer-list">{oferta}</ul>{garantia_html}
        </div>
        <div class="jz-offer__price">
          <p class="jz-offer__from">{de}</p>
          <p class="jz-offer__value">{valor}</p>
          <p class="jz-offer__terms">{e(c['PARCELAS'])}</p>
          {cta('jz-btn--light jz-btn--block')}{pay}
          <p class="bv-delivery">{e(g('ENTREGA', ENTREGA))}</p>
        </div>
      </div>
    </section>

{depo_html}
    <!-- SESSÃO 8 - QUEM ESCREVE -->
    <section class="container bv-split bv-author-row">
{autores_html}
    </section>

    <!-- SESSÃO 9 - FAQ -->
    <section class="jz-section container jz-faq" id="faq">
      {head_block('FAQ', 'Perguntas frequentes')}
      <div class="jz-faq__list">
{faq}
      </div>
    </section>

    <!-- SESSÃO 10 - SOBRE (fechamento) -->
    <section class="jz-final bv-final">
      <div class="container">
        {logo}
        <h2 class="jz-final__title">{e(c['FINAL_TITULO'])}</h2>
        <p class="bv-final__text">{e(c['FINAL_TEXTO'])}</p>
        {cta()}
        <p class="jz-final__zap">Ficou alguma dúvida? <a href="{c['WHATSAPP']}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg>Manda um alô no WhatsApp</a></p>
        <p class="bv-legal">REMIND® | The BX Agency · <a href="mailto:contato@rmnd.com.br">contato@rmnd.com.br</a></p>
      </div>
    </section>

    <!-- botões flutuantes: comprar e WhatsApp -->
    <div class="bv-float">
      <a class="bv-float__zap" href="{c['WHATSAPP']}" target="_blank" rel="noopener" aria-label="Chamar no WhatsApp"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg></a>
      <a class="jz-btn bv-float__buy" href="{c['CHECKOUT']}"{alvo} data-cta>{e(c['BOTAO'])}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>
    </div>
  </main>'''

    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    out = tpl.replace(tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')], head)
    out = out.replace('<link rel="stylesheet" href="../assets/css/style.css">',
                      '<link rel="stylesheet" href="../assets/css/style.css">\n  <link rel="stylesheet" href="../assets/css/jornada.css">'
                      '\n  <link rel="stylesheet" href="../assets/css/branding-vendas.css">')
    out = out.replace(out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')], main_html)
    out = out.replace('<body class="page-inner">', '<body class="page-inner page-jornada page-bv">')
    # landing page: sem menu; botão de compra no topo à direita
    h0 = out.index('      <button class="nav-toggle"'); h1 = out.index('      </nav>') + len('      </nav>')
    out = out[:h0] + f'      <a class="jz-btn jz-btn--sm bv-head-cta" href="{c["CHECKOUT"]}"{alvo} data-cta>{e(c["BOTAO"])}</a>' + out[h1:]
    out = otimizar(out)  # CSS inline, fontes WOFF2, sem Google Fonts, rastreadores adiados
    dest = destino(c['DESTINO'])
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)   # CSS inline, imagens responsivas, alts etc.
    print(dest.relative_to(ROOT))
