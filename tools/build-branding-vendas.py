"""Gera a página de vendas do livro digital interativo "Branding & Vendas" (livrobrandingevendas/index.html).

    python3 tools/build-branding-vendas.py

Cabeçalho e rodapé vêm de tools/biblioteca.template.html. Os textos ficam neste script; preço,
parcelas e checkout em PRECO, PARCELAS e CHECKOUT. Estilos: assets/css/jornada.css (base das páginas
de vendas: botões, oferta, FAQ, barra fixa) + assets/css/branding-vendas.css (blocos desta página).
Todo botão de compra tem o mesmo texto ("Quero o livro") e leva ao checkout.
"""
import html, json, pathlib

from lp_perf import otimizar

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

CHECKOUT = 'https://seguro.rmnd.com.br/r/17YUQA10DZ'
WHATSAPP = ('https://wa.me/5511944439673?text=Ol%C3%A1,%20gostaria%20de%20saber%20mais%20sobre%20o%20livro%20'
            'Branding%20%26%20Vendas.')
PRECO, PARCELAS = '27,90', '3x de R$ 9,30'
IMG = '../assets/img/produtos/branding-vendas/'
URL = 'https://www.rmnd.com.br/livrobrandingevendas'
BOTAO = 'Quero o livro'

PROVA = ['Livro da REMIND®', '4 capítulos', 'Exercícios no PDF e Miro', 'Checklist bônus']

# pirâmide de Chet Holmes (do topo, mais estreito, para a base)
PIRAMIDE = [('3%', 'Prontos pra comprar agora'), ('7%', 'Abertos à ideia'), ('30%', 'Não estão pensando nisso'),
            ('30%', 'Acham que não têm interesse'), ('30%', 'Sabem que não têm interesse')]

# benefícios em números (faixa depois do bloco do produto)
NUMEROS = [
    ('04', 'Capítulos do conceito ao exercício, cada um com o exemplo de uma marca conhecida.'),
    ('03', 'Pilares pra organizar a narrativa antes de escrever: marca, público e comunicação.'),
    ('05', 'Níveis de interesse pra saber o que dizer a quem ainda não te conhece, a quem compara e a quem já quer comprar.'),
    ('01', 'Ano de acesso ao PDF, aos exercícios no Miro e ao checklist bônus na área de membros.'),
]

CAPITULOS = [
    ('O que é uma boa história?', 'Como colocar o cliente no centro da narrativa, com o exemplo do Airbnb.'),
    ('Marca, público e comunicação: qual o impacto disso na minha narrativa?', 'Perguntas pra mapear promessa, público e canais, com o exemplo da Nike.'),
    ('Como criar uma narrativa potente?', 'O que dizer em cada nível de interesse e etapa do funil, com o exemplo da Amazon.'),
    ('O que é identidade verbal e como aplicá-la na prática?', 'Tom de voz, vocabulário, estilo e leitura de concorrentes, com o exemplo da Havaianas.'),
]

# (imagem, largura, altura, texto alternativo) — trocar por páginas reais do livro quando houver
TRECHOS = [
    ('livro', 1500, 1500, 'Capa e páginas de conteúdo e exercício'),
    ('sumario', 800, 800, 'Sumário e abertura de capítulo'),
    ('area-membros', 800, 800, 'Área de membros: livro, exercícios no Miro e checklist'),
    ('banner', 1600, 750, 'Livro Branding & Vendas aberto'),
]

DEPOIMENTOS = [
    ('Muito bom o material! Estou em transição de carreira e esse material será de grande valia no meu caso.', 'José F.'),
    ('Conteúdo didático, direto e bem elaborado. Parabéns.', 'Isabela'),
    ('Ótimo conteúdo, doida pra colocar em prática o que aprendi.', 'Bruna N.'),
    # marcações provisórias: trocar por depoimentos reais
    ('[Depoimento 4: texto do leitor]', '[Nome]'),
    ('[Depoimento 5: texto do leitor]', '[Nome]'),
    ('[Depoimento 6: texto do leitor]', '[Nome]'),
]

PARA_QUEM = ['Trabalha com marketing ou vendas e quer decidir a pauta com critério.',
             'Tem uma pequena agência e quer um roteiro pra construir narrativas com clientes.',
             'Empreende e cuida da própria comunicação.']

OFERTA = ['Livro digital em PDF', 'Versão digital dos exercícios no Miro',
          'Bônus: checklist de planejamento de narrativa', '1 ano de acesso']

FAQ = [
    ('O que é um livro digital interativo?', 'Um material que você lê em PDF e pratica no Miro, sozinho ou com outras pessoas.'),
    ('Preciso conhecer branding ou vendas?', 'Não. As explicações são simples e diretas, pra qualquer nível.'),
    ('Preciso pagar pelo Miro?', 'Não, os exercícios funcionam no plano gratuito.'),
    ('O que muda em relação a outros materiais?', 'O livro combina conceito, exemplos de marcas conhecidas e perguntas pra responder sobre o seu negócio.'),
    ('Em quanto tempo consigo aplicar?', 'Você pode começar os exercícios assim que receber o acesso. O tempo pra completar depende do quanto já sabe sobre sua marca e seu público.'),
    ('Como e quando recebo?', 'Por e-mail, depois da confirmação do pagamento, com acesso à área de membros. No boleto, a confirmação pode levar mais tempo.'),
    ('E se eu não gostar?', 'Você tem 7 dias pra pedir o reembolso.'),
]

CHECK = '<svg class="jz-check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def cta(cls=''):
    return (f'<a class="jz-btn {cls}" href="{CHECKOUT}" target="_blank" rel="noopener" data-cta>'
            f'{BOTAO}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>')


def head_block(kicker, titulo, cls=''):
    kick = f'<p class="jz-kicker">{kicker}</p>' if kicker else ''
    return f'''<header class="jz-head {cls}">
          {kick}
          <h2 class="jz-title">{titulo}</h2>
        </header>'''


def logo(cls=''):
    """Marca tipográfica BRAND / ING& / VEN / DAS (como na capa)."""
    return (f'<p class="bv-logo {cls}" aria-hidden="true"><span>BRAND</span><span>ING<i>&amp;</i></span>'
            '<span>VEN</span><span>DAS</span></p>')


def main():
    prova = ''.join(f'<li>{e(p)}</li>' for p in PROVA)
    numeros = '\n'.join(f'''        <li class="reveal"><b>{e(n)}</b><span>{e(t)}</span></li>''' for n, t in NUMEROS)
    # cards no formato do "O que está incluso?" da Jornada (imagem em cima, título e texto)
    capitulos = '\n'.join(f'''        <article class="jz-inc bv-inc reveal">
          <div class="bv-ph bv-inc__ph" role="img" aria-label="Imagem do capítulo {i}"><span>Imagem</span></div>
          <div class="bv-inc__body"><h3>{e(t)}</h3><p>{e(d)}</p></div>
        </article>''' for i, (t, d) in enumerate(CAPITULOS, 1))
    trechos = '\n'.join(f'''          <figure class="bv-peek__item reveal">
            <img src="{IMG}{f}.webp" alt="{e(c)}" width="{w}" height="{h}" loading="lazy">
            <button class="bv-peek__zoom" type="button" data-zoom="{IMG}{f}.webp" data-alt="{e(c)}" aria-label="Ver imagem maior: {e(c)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>Ver maior</button>
          </figure>''' for f, w, h, c in TRECHOS)
    # carrossel em loop: a lista é repetida uma vez (cópia escondida de leitores de tela) pra emendar sem salto
    def _depo(oculto):
        extra = ' aria-hidden="true"' if oculto else ''
        return '\n'.join(f'''          <figure class="jz-quote bv-quote"{extra}>
            <blockquote><p>{e(q)}</p></blockquote>
            <figcaption>{e(a)}</figcaption>
          </figure>''' for q, a in DEPOIMENTOS)
    depo = _depo(False) + '\n' + _depo(True)
    para_quem = ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in PARA_QUEM)
    oferta = ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in OFERTA)
    faq = '\n'.join(f'''          <details class="jz-faq__item">
            <summary><span class="jz-faq__n">{i:02d}</span><span class="jz-faq__q">{e(q)}</span><span class="jz-faq__icon" aria-hidden="true"></span></summary>
            <div class="jz-faq__a"><p>{e(a)}</p></div>
          </details>''' for i, (q, a) in enumerate(FAQ, 1))

    ld = [
        {'@context': 'https://schema.org', '@type': 'Book', 'name': 'Branding & Vendas', 'bookFormat': 'https://schema.org/EBook',
         'inLanguage': 'pt-BR', 'author': {'@type': 'Person', 'name': 'Victória Monteiro'},
         'publisher': {'@type': 'Organization', 'name': 'REMIND®'},
         'image': 'https://www.rmnd.com.br/assets/img/produtos/branding-vendas/og.jpg',
         'offers': {'@type': 'Offer', 'price': PRECO.replace(',', '.'), 'priceCurrency': 'BRL', 'url': URL,
                    'availability': 'https://schema.org/InStock'}},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
    ]
    ld_html = '\n'.join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)

    head = f'''  <title>Branding &amp; Vendas: livro digital interativo | REMIND®</title>
  <meta name="description" content="Aprenda a construir uma narrativa que muda conforme o momento do cliente e continua com a cara da sua marca. 4 capítulos, exemplos de marcas conhecidas e exercícios em PDF e Miro. R$ {PRECO}.">
  <link rel="canonical" href="{URL}">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="REMIND®">
  <meta property="og:title" content="Branding &amp; Vendas: livro digital interativo | REMIND®">
  <meta property="og:description" content="O que sua marca diz pra quem ainda não quer comprar?">
  <meta property="og:url" content="{URL}">
  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/produtos/branding-vendas/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
{ld_html}

'''

    main_html = f'''  <main class="jz bv">
    <!-- 1. PRIMEIRA DOBRA: fundo cinza em degradê ocupando a tela inteira; texto + espaço da imagem -->
    <section class="bv-hero" aria-labelledby="bv-h1">
      <div class="container bv-hero__inner">
        <div class="bv-hero__text">
          <p class="jz-badge">Livro digital interativo · Branding &amp; Vendas</p>
          <h1 id="bv-h1" class="bv-hero__title">O que sua marca diz pra quem <em>ainda não quer comprar?</em></h1>
          <p class="bv-hero__sub">Aprenda a construir uma narrativa que muda conforme o momento do cliente e continua com a cara da sua marca. São 4 capítulos, com exemplos de marcas conhecidas e exercícios em PDF e Miro.</p>
          <div class="bv-hero__actions" id="jz-hero-cta">{cta()}</div>
        </div>
        <!-- marcação provisória: trocar pela imagem da capa + duas páginas abertas (conteúdo e exercício) -->
        <div class="bv-ph" role="img" aria-label="Capa do livro Branding &amp; Vendas e páginas abertas de conteúdo e exercício">
          <span>Imagem<br><small>capa + página de conteúdo + página de exercício</small></span>
        </div>
      </div>
      <!-- 2. PROVA RÁPIDA (no pé do hero, sobre o fundo cinza) -->
      <div class="container"><ul class="bv-facts" aria-label="Resumo do livro">{prova}</ul></div>
    </section>

    <!-- 3. PROBLEMA (texto | imagem), 4. MÉTODO (imagem | texto) e NÍVEIS DE INTERESSE (texto | imagem) -->
    <section class="container bv-split">
      <div class="bv-row reveal">
        <div class="bv-row__text">
          <h2 class="jz-title">Quando todo mundo recebe a mesma mensagem</h2>
          <p class="jz-p">A semana pede post novo e um argumento pro comercial.<br><b>Na pressa, quase tudo vira oferta de produto.</b></p>
          <p class="jz-p">Quem acabou de te conhecer recebe o mesmo convite de quem já está comparando preço. Uma pessoa ainda não sabe por que deveria prestar atenção; a outra queria entender por que escolher você. E fica difícil saber o que ajustar.</p>
        </div>
        <div class="bv-ph bv-row__media" role="img" aria-label="Imagem da seção"><span>Imagem</span></div>
      </div>
      <div class="bv-row bv-row--rev reveal">
        <div class="bv-ph bv-row__media" role="img" aria-label="Imagem da seção"><span>Imagem</span></div>
        <div class="bv-row__text">
          <h2 class="jz-title">Antes de escrever, olhe pra marca, pro público e pro momento</h2>
          <p class="jz-p">O livro organiza a narrativa em três pilares: marca, público e comunicação. Você registra o que a marca promete, entende quem compra e decide como e por onde falar.</p>
        </div>
      </div>
      <div class="bv-row reveal">
        <div class="bv-row__text">
          <h2 class="jz-title">Só 3% das pessoas estão prontas pra comprar agora</h2>
          <p class="jz-p">Pra comunicação, o livro usa os cinco níveis de interesse descritos por Chet Holmes. Nesse modelo de abordagem, só 3% das pessoas estão prontas pra comprar agora. As demais pedem outras conversas, que você planeja no topo, no meio e no fundo do funil.</p>
        </div>
        <div class="bv-ph bv-row__media" role="img" aria-label="Imagem da seção"><span>Imagem<br><small>pirâmide dos níveis de interesse</small></span></div>
      </div>
    </section>

    <!-- 4b. O PRODUTO: título, texto rápido e botão de compra, centralizados num bloco -->
    <section class="container bv-product" aria-labelledby="bv-product-title">
      <div class="bv-product__box reveal">
        <h2 class="bv-product__title" id="bv-product-title">Uma narrativa pra cada momento do cliente.<br>Com a cara da sua marca.</h2>
        <p class="bv-product__text">Branding &amp; Vendas é o livro digital interativo da REMIND®: 4 capítulos com exemplos de marcas conhecidas e exercícios em PDF e Miro pra aplicar no seu negócio.</p>
        {cta()}
      </div>
    </section>

    <!-- 4b2. BENEFÍCIOS EM NÚMEROS -->
    <section class="container bv-stats" aria-labelledby="bv-stats-title">
      {head_block('Em números', 'O livro por dentro').replace('<h2 class="jz-title">', '<h2 class="jz-title" id="bv-stats-title">')}
      <ul>
{numeros}
      </ul>
    </section>

    <!-- 5. O QUE VOCÊ RECEBE (formato do "O que está incluso?" da Jornada) -->
    <section class="jz-section container" id="capitulos">
      {head_block('O que você recebe', 'Do conceito ao exercício, em 4 capítulos')}
      <div class="jz-incs bv-incs">
{capitulos}
        <article class="jz-inc bv-inc bv-inc--bonus reveal">
          <div class="bv-ph bv-inc__ph" role="img" aria-label="Imagem do bônus"><span>Imagem</span></div>
          <div class="bv-inc__body"><p class="bv-inc__tag">Bônus</p><h3>Checklist de planejamento de narrativa</h3><p>Cinco etapas pra revisar cliente, marca e comunicação, funil, identidade verbal e resultados.</p></div>
        </article>
      </div>
    </section>

    <!-- 5b. IMAGENS DO PRODUTO: fora da página por enquanto (TRECHOS + branding-vendas.js continuam prontos) -->

    <!-- 8. OFERTA + 9. GARANTIA -->
    <section class="jz-section container jz-offer-wrap" id="oferta" aria-labelledby="bv-offer-title">
      <div class="jz-offer reveal">
        <div class="jz-offer__list">
          <h2 class="jz-title" id="bv-offer-title">Tudo o que vem com o Branding &amp; Vendas</h2>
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

    <!-- 6. DEPOIMENTOS -->
    <section class="jz-section bv-depo">
      <div class="container">{head_block('Depoimentos', 'O que os leitores disseram')}</div>
      <div class="container"><div class="bv-marquee" role="region" aria-label="Depoimentos dos leitores">
        <div class="bv-marquee__track">
{depo}
        </div>
      </div></div>
      <p class="container jz-center bv-mt">{cta()}</p>
    </section>

    <!-- 7. QUEM ESCREVE (mesmo formato da seção 2: texto à esquerda, foto à direita) -->
    <section class="container bv-split bv-author-row">
      <div class="bv-row bv-author-card reveal">
        <div class="bv-row__text">
          <p class="jz-kicker">Quem escreve</p>
          <h2 class="jz-title">Victória Monteiro</h2>
          <p class="jz-p">Mercadóloga, especialista em Brand Experience e sócia-fundadora da REMIND®.</p>
          <p class="jz-p">Ao longo da carreira, contribuiu pra construção de produtos e experiências em empresas como RD Station, Microsoft e Magalu.</p>
        </div>
        <div class="bv-ph bv-row__media bv-row__photo" role="img" aria-label="Foto de Victória Monteiro"><span>Imagem</span></div>
      </div>
    </section>

    <!-- 10. PERGUNTAS FREQUENTES -->
    <section class="jz-section container jz-faq" id="faq">
      {head_block('FAQ', 'Perguntas frequentes')}
      <div class="jz-faq__list">
{faq}
      </div>
    </section>

    <!-- FECHAMENTO -->
    <section class="jz-final bv-final">
      <div class="container">
        {logo()}
        <h2 class="jz-final__title">Antes do próximo post, veja com quem você tá falando</h2>
        <p class="bv-final__text">Abra seus últimos cinco conteúdos e marque pra quem cada um fala: quem ainda não te conhece, quem está comparando ou quem já quer comprar. Se quase todos caírem no mesmo grupo, o capítulo 3 ajuda a distribuir essa conversa.</p>
        {cta()}
        <p class="jz-final__zap">Ficou alguma dúvida? <a href="{WHATSAPP}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg>Manda um alô no WhatsApp</a></p>
        <p class="bv-legal">REMIND® | The BX Agency · <a href="mailto:contato@rmnd.com.br">contato@rmnd.com.br</a></p>
      </div>
    </section>

    <!-- botões flutuantes: comprar e WhatsApp -->
    <div class="bv-float">
      <a class="bv-float__zap" href="{WHATSAPP}" target="_blank" rel="noopener" aria-label="Chamar no WhatsApp"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg></a>
      <a class="jz-btn bv-float__buy" href="{CHECKOUT}" target="_blank" rel="noopener" data-cta>{BOTAO}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>
    </div>
  </main>'''

    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    out = tpl.replace(tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')], head)
    out = out.replace('<link rel="stylesheet" href="../assets/css/style.css">',
                      '<link rel="stylesheet" href="../assets/css/style.css">\n  <link rel="stylesheet" href="../assets/css/jornada.css">'
                      '\n  <link rel="stylesheet" href="../assets/css/branding-vendas.css">')
    out = out.replace(out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')], main_html)
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<body class="page-inner">', '<body class="page-inner page-jornada page-bv">')
    # landing page: sem menu; logo alinhado ao retângulo da primeira dobra e botão de compra à direita
    h0 = out.index('      <button class="nav-toggle"'); h1 = out.index('      </nav>') + len('      </nav>')
    out = out[:h0] + f'      <a class="jz-btn jz-btn--sm bv-head-cta" href="{CHECKOUT}" target="_blank" rel="noopener" data-cta>{BOTAO}</a>' + out[h1:]
    out = out.replace('<script src="../assets/js/main.js" defer></script>',
                      '<script src="../assets/js/main.js" defer></script>\n  <script src="../assets/js/jornada.js" defer></script>'
                      '\n  <script src="../assets/js/branding-vendas.js" defer></script>')
    dest = ROOT / 'livrobrandingevendas/index.html'
    dest.parent.mkdir(exist_ok=True)
    out = otimizar(out)  # CSS inline, fontes WOFF2, sem Google Fonts, rastreadores adiados
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)   # CSS inline, imagens responsivas, alts etc.
    print('livrobrandingevendas/index.html')


if __name__ == '__main__':
    main()
