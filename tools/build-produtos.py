"""Gera a página de Produtos (produtos/index.html) com o mesmo cabeçalho, rodapé e título da Biblioteca.

    python3 tools/build-produtos.py

Para incluir/alterar um produto, edite a lista PRODUTOS abaixo (imagem em assets/img/produtos/<img>.webp, 5:7).
"""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

# (imagem, nome, categoria, texto, link)
PRODUTOS = [
    ('jornada', 'Jornada do Cliente: do Zero à Venda', 'Ferramenta',
     'O passo a passo pra criar a estratégia de comunicação da sua empresa e potencializar seus resultados.',
     '../lp-mapa/'),  # LP no template (tools/build-lp-mapa.py)
    ('hub', 'HUB de Gestão', 'Ferramenta',
     'Uma ferramenta que vai te ajudar a organizar toda a sua vida.',
     '../lp-hub/'),  # LP no template (tools/build-lp-hub.py)
    ('branding-vendas', 'Branding & Vendas', 'Livro digital interativo',
     'Eleve o nível de suas vendas com uma estratégia de marca potente e realmente personalizada.',
     '../livrobrandingevendas/'),  # LP própria (tools/build-branding-vendas.py)
    ('guia-vendas', 'Guia Estratégia de Vendas', 'Guia gratuito',
     'Aumente a eficácia da sua estratégia de vendas com um funil personalizado que encanta e converte clientes 🔥',
     '../lp-guia/'),  # LP no template (tools/build-lp-guia.py)
]


def card(p):
    img, nome, cat, texto, url = p
    alvo = ' target="_blank" rel="noopener"'   # todas as LPs de produto abrem em nova aba
    return f'''        <article class="prod reveal">
          <a class="prod__media" href="{e(url)}"{alvo} tabindex="-1" aria-hidden="true"><img src="../assets/img/produtos/{img}.webp" alt="" loading="lazy" width="500" height="700"></a>
          <h2 class="prod__title"><a href="{e(url)}"{alvo}><span class="visually-hidden">{e(nome)} ({e(cat.lower())}): </span>{e(texto)}</a></h2>
          <a class="link-line prod__more" href="{e(url)}"{alvo} aria-label="Conhecer: {e(nome)}"><span>CONHECER</span></a>
        </article>'''


def build():
    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    head_old = tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')]
    head_new = '''  <title>Produtos | REMIND®</title>
  <meta name="description" content="Produtos da REMIND®: ferramentas, guias e livros digitais para criar a estratégia da sua marca e vender mais.">
  <link rel="canonical" href="https://www.rmnd.com.br/produtos">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="REMIND®">
  <meta property="og:title" content="Produtos | REMIND®">
  <meta property="og:description" content="Ferramentas, guias e livros digitais da REMIND® para a estratégia da sua marca.">
  <meta property="og:url" content="https://www.rmnd.com.br/produtos">
  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/og-image.jpg">
  <meta name="twitter:card" content="summary_large_image">

'''
    out = tpl.replace(head_old, head_new)
    main_old = out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')]
    main_new = f'''  <main class="library-page shop-page">
    <!-- título fixo no lugar: some com fade e os produtos sobem por cima dele -->
    <div class="lib-hero container">
      <h1 class="lib-hero__title shop-hero__title">Produtos</h1>
    </div>

    <div class="lib-content">
    <section class="container" aria-label="Produtos">
      <p class="shop-hero__lead">Conheça nossos produtos:</p>
      <div class="prods">
{chr(10).join(card(p) for p in PRODUTOS)}
      </div>
    </section>
    </div>
  </main>'''
    out = out.replace(main_old, main_new)
    # menu: biblioteca e projetos apontam para a biblioteca; produtos é a página atual
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="../produtos/">produtos</a>', '<a href="./" aria-current="page">produtos</a>', 1)
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    dest = ROOT / "produtos/index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)   # CSS inline, imagens responsivas, alts etc.
    print(f'produtos/index.html: {len(PRODUTOS)} produtos')


PUBLICADO = False   # despublicada por enquanto: produtos/ vira um redirecionamento pra home (tools/build-redirects.py)

if __name__ == '__main__':
    if PUBLICADO:
        build()
    else:
        print('Produtos está despublicada (PUBLICADO = False). Nada gerado.')
