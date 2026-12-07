"""Gera o MODELO de landing page de vendas (lp-modelo/index.html), duplicado da página do Branding & Vendas.

    python3 tools/build-lp-modelo.py

Cada texto da página explica o que deve entrar ali. Pra criar uma LP nova: copie este script
(ex.: tools/build-meu-produto.py), troque os textos, preço, CHECKOUT e o DESTINO, e rode.
Visual: assets/css/jornada.css (base) + assets/css/branding-vendas.css (blocos; classes bv-*),
os mesmos da página do Branding & Vendas — ajustes de layout lá valem pras duas.
A página do modelo não é indexada (noindex) e não aparece em nenhum menu.
"""
import html, pathlib

from lp_perf import otimizar

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

DESTINO = 'lp-modelo/index.html'
CHECKOUT = '#oferta'  # link do checkout do produto
WHATSAPP = 'https://wa.me/5511944439673'
PRECO, PARCELAS = '00,00', '0x de R$ 0,00'
BOTAO = 'Botão CTA'

# SESSÃO 1 - HERO
TAG = 'Coloque aqui o nome do produto'
TITULO = 'Título principal: comunica o benefício central de forma direta'
SUBTITULO = 'Subtítulo: complementa o título explicando como a oferta ajuda o visitante.'
FEATURES = ['Feature 1', 'Feature 2', 'Feature 3', 'Feature 4']

# SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR (título, texto)
ARGUMENTOS = [
    ('Título abordando o problema e a dor do público', 'Texto explicando o problema e a dor do público: o que acontece hoje, o que incomoda e por que isso importa.'),
    ('Título abordando a solução', 'Texto explicando como o produto resolve o problema apresentado acima.'),
]

# SESSÃO 3 - O PRODUTO
PRODUTO_TITULO = 'Título apresentando o produto'
PRODUTO_TEXTO = 'Texto breve explicando o que é o produto.'

# SESSÃO 4 - EM NÚMEROS
NUMEROS_TITULO = 'Título de benefícios'
NUMEROS = [('00', 'Texto explicando o número ou benefício.')] * 4

# SESSÃO 5 - O QUE VOCÊ RECEBE
RECEBE_TITULO = 'Título explicando brevemente o que vem'
ITENS = [('Item do produto', 'Explicação do item.')] * 4
BONUS = ('Item bônus (opcional)', 'Explicação do bônus. Apague este card se o produto não tiver bônus.')

# SESSÃO 6 - OFERTA
OFERTA_TITULO = 'Tudo o que vem com o [nome do produto]'
OFERTA = ['Item incluso 1', 'Item incluso 2', 'Item incluso 3', 'Item incluso 4']

# SESSÃO 7 - DEPOIMENTOS (depoimento, nome)
DEPOIMENTOS = [('Depoimento', 'Nome')] * 6

# SESSÃO 8 - QUEM ESCREVE
AUTOR = 'Nome do autor'
AUTOR_BIO = 'Bio do autor: formação, especialidade e experiências que dão autoridade pra falar do tema.'

# SESSÃO 9 - FAQ (pergunta, resposta)
FAQ = [(f'Pergunta {i}', f'Resposta {i}') for i in range(1, 6)]

# SESSÃO 10 - SOBRE (fechamento)
FINAL_TITULO = 'Título de benefício'
FINAL_TEXTO = 'Texto de benefício: reforça o principal ganho de quem compra e convida pra ação.'

CHECK = '<svg class="jz-check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def cta(cls=''):
    return (f'<a class="jz-btn {cls}" href="{CHECKOUT}" data-cta>'
            f'{BOTAO}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>')


def head_block(kicker, titulo, extra=''):
    return f'''<header class="jz-head">
          <p class="jz-kicker">{kicker}</p>
          <h2 class="jz-title"{extra}>{titulo}</h2>
        </header>'''


def ph(label, nota=''):
    small = f'<br><small>{nota}</small>' if nota else ''
    return f'<div class="bv-ph CLS" role="img" aria-label="{label}"><span>Imagem{small}</span></div>'


def main():
    features = ''.join(f'<li>{e(p)}</li>' for p in FEATURES)
    rows = []
    for i, (t, d) in enumerate(ARGUMENTOS):
        media = ph('Imagem da seção').replace('CLS', 'bv-row__media')
        texto = f'''<div class="bv-row__text">
          <h2 class="jz-title">{e(t)}</h2>
          <p class="jz-p">{e(d)}</p>
        </div>'''
        rev = ' bv-row--rev' if i % 2 else ''
        a, b = (media, texto) if i % 2 else (texto, media)
        rows.append(f'''      <div class="bv-row{rev} reveal">
        {a}
        {b}
      </div>''')
    rows = '\n'.join(rows)
    numeros = '\n'.join(f'        <li class="reveal"><b>{e(n)}</b><span>{e(t)}</span></li>' for n, t in NUMEROS)
    itens = '\n'.join(f'''        <article class="jz-inc bv-inc reveal">
          {ph(f'Imagem do item {i}').replace('CLS', 'bv-inc__ph')}
          <div class="bv-inc__body"><h3>{e(t)}</h3><p>{e(d)}</p></div>
        </article>''' for i, (t, d) in enumerate(ITENS, 1))
    bonus = f'''        <article class="jz-inc bv-inc bv-inc--bonus reveal">
          {ph('Imagem do bônus').replace('CLS', 'bv-inc__ph')}
          <div class="bv-inc__body"><p class="bv-inc__tag">Bônus</p><h3>{e(BONUS[0])}</h3><p>{e(BONUS[1])}</p></div>
        </article>'''

    def _depo(oculto):
        extra = ' aria-hidden="true"' if oculto else ''
        return '\n'.join(f'''          <figure class="jz-quote bv-quote"{extra}>
            <blockquote><p>{e(q)}</p></blockquote>
            <figcaption>{e(a)}</figcaption>
          </figure>''' for q, a in DEPOIMENTOS)
    depo = _depo(False) + '\n' + _depo(True)
    oferta = ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in OFERTA)
    faq = '\n'.join(f'''          <details class="jz-faq__item">
            <summary><span class="jz-faq__n">{i:02d}</span><span class="jz-faq__q">{e(q)}</span><span class="jz-faq__icon" aria-hidden="true"></span></summary>
            <div class="jz-faq__a"><p>{e(a)}</p></div>
          </details>''' for i, (q, a) in enumerate(FAQ, 1))

    head = '''  <title>Modelo de landing page | REMIND®</title>
  <meta name="robots" content="noindex, nofollow">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

'''

    main_html = f'''  <main class="jz bv">
    <!-- SESSÃO 1 - HERO -->
    <section class="bv-hero" aria-labelledby="bv-h1">
      <div class="container bv-hero__inner">
        <div class="bv-hero__text">
          <p class="jz-badge">{e(TAG)}</p>
          <h1 id="bv-h1" class="bv-hero__title">{e(TITULO)}</h1>
          <p class="bv-hero__sub">{e(SUBTITULO)}</p>
          <div class="bv-hero__actions" id="jz-hero-cta">{cta()}</div>
        </div>
        {ph('Imagem principal do produto', 'imagem principal do produto').replace('CLS', '')}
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
        <h2 class="bv-product__title" id="bv-product-title">{e(PRODUTO_TITULO)}</h2>
        <p class="bv-product__text">{e(PRODUTO_TEXTO)}</p>
        {cta()}
      </div>
    </section>

    <!-- SESSÃO 4 - EM NÚMEROS -->
    <section class="container bv-stats" aria-labelledby="bv-stats-title">
      {head_block('Em números', e(NUMEROS_TITULO), ' id="bv-stats-title"')}
      <ul>
{numeros}
      </ul>
    </section>

    <!-- SESSÃO 5 - O QUE VOCÊ RECEBE -->
    <section class="jz-section container" id="capitulos">
      {head_block('O que você recebe', e(RECEBE_TITULO))}
      <div class="jz-incs bv-incs">
{itens}
{bonus}
      </div>
    </section>

    <!-- SESSÃO 6 - OFERTA -->
    <section class="jz-section container jz-offer-wrap" id="oferta" aria-labelledby="bv-offer-title">
      <div class="jz-offer reveal">
        <div class="jz-offer__list">
          <h2 class="jz-title" id="bv-offer-title">{e(OFERTA_TITULO)}</h2>
          <ul class="jz-list jz-list--offer bv-offer-list">{oferta}</ul>
          <div class="bv-guarantee">
            <span class="jz-guarantee__seal" aria-hidden="true">7<small>dias</small></span>
            <div>
              <h3>7 dias pra decidir</h3>
              <p>Abra o material e faça os primeiros exercícios. Se não servir pra você, peça o reembolso em até 7 dias.</p>
            </div>
          </div>
        </div>
        <div class="jz-offer__price">
          <p class="jz-offer__from">Pagamento único</p>
          <p class="jz-offer__value"><span class="jz-offer__cur">R$</span>{PRECO}</p>
          <p class="jz-offer__terms">ou {PARCELAS} sem juros no cartão</p>
          {cta('jz-btn--light jz-btn--block')}
          <p class="jz-offer__pay">Pix · Boleto · Débito · Crédito</p>
          <p class="bv-delivery">O acesso chega por e-mail, com o link da área de membros, depois da confirmação do pagamento.</p>
        </div>
      </div>
    </section>

    <!-- SESSÃO 7 - DEPOIMENTOS (carrossel em loop; a lista é repetida pra emendar sem salto) -->
    <section class="jz-section bv-depo">
      <div class="container">{head_block('Depoimentos', 'O que os clientes disseram')}</div>
      <div class="container"><div class="bv-marquee" role="region" aria-label="Depoimentos">
        <div class="bv-marquee__track">
{depo}
        </div>
      </div></div>
      <p class="container jz-center bv-mt">{cta()}</p>
    </section>

    <!-- SESSÃO 8 - QUEM ESCREVE -->
    <section class="container bv-split bv-author-row">
      <div class="bv-row bv-author-card reveal">
        <div class="bv-row__text">
          <p class="jz-kicker">Quem escreve</p>
          <h2 class="jz-title">{e(AUTOR)}</h2>
          <p class="jz-p">{e(AUTOR_BIO)}</p>
        </div>
        {ph('Foto do autor').replace('CLS', 'bv-row__media bv-row__photo')}
      </div>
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
        <div class="bv-ph bv-final__logo" role="img" aria-label="Logo do produto"><span>Logo do produto</span></div>
        <h2 class="jz-final__title">{e(FINAL_TITULO)}</h2>
        <p class="bv-final__text">{e(FINAL_TEXTO)}</p>
        {cta()}
        <p class="jz-final__zap">Ficou alguma dúvida? <a href="{WHATSAPP}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg>Manda um alô no WhatsApp</a></p>
        <p class="bv-legal">REMIND® | The BX Agency · <a href="mailto:contato@rmnd.com.br">contato@rmnd.com.br</a></p>
      </div>
    </section>

    <!-- botões flutuantes: comprar e WhatsApp -->
    <div class="bv-float">
      <a class="bv-float__zap" href="{WHATSAPP}" target="_blank" rel="noopener" aria-label="Chamar no WhatsApp"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg></a>
      <a class="jz-btn bv-float__buy" href="{CHECKOUT}" data-cta>{BOTAO}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>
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
    out = out[:h0] + f'      <a class="jz-btn jz-btn--sm bv-head-cta" href="{CHECKOUT}" data-cta>{BOTAO}</a>' + out[h1:]
    dest = ROOT / DESTINO
    dest.parent.mkdir(exist_ok=True)
    out = otimizar(out)  # CSS inline, fontes WOFF2, sem Google Fonts, rastreadores adiados
    dest.write_text(out, encoding='utf-8')
    print(DESTINO)


if __name__ == '__main__':
    main()
