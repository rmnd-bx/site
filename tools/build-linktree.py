"""Gera a página Linktree (linktree/index.html): a lista de links da bio do Instagram,
com o cabeçalho e o rodapé da Biblioteca.

    python3 tools/build-linktree.py

Migrada de rmnd.com.br/linktree. Para incluir/alterar um link, edite a lista LINKS abaixo.
Estilos em assets/css/style.css (bloco "Página Linktree").
"""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

ICON = lambda i: f'<svg aria-hidden="true"><use href="#{i}"/></svg>'
LINHA = lambda d: (f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" '
                   f'stroke-linecap="round" stroke-linejoin="round">{d}</svg>')
GLOBO = LINHA('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>')
LIVRO = LINHA('<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>')
GRADE = LINHA('<rect x="3" y="3" width="7.5" height="7.5"/><rect x="13.5" y="3" width="7.5" height="7.5"/>'
              '<rect x="3" y="13.5" width="7.5" height="7.5"/><rect x="13.5" y="13.5" width="7.5" height="7.5"/>')

# (miniatura: nome da imagem em assets/img/produtos ou um ícone svg, categoria, nome, link, externo?)
LINKS = [
    ('jornada', 'Ferramenta', 'Mapa Jornada do Cliente: do Zero à Venda', '../lp-mapa/', False),
    ('hub', 'Ferramenta', 'HUB de Gestão REMIND®', '../lp-hub/', False),
    ('branding-vendas', 'Livro digital interativo', 'Branding & Vendas', '../livrobrandingevendas/', False),
    ('guia-vendas', 'Guia gratuito', 'Guia Estratégia de Vendas', '../lp-guia/', False),
    (LIVRO, 'Conteúdo', 'Biblioteca REMIND®', '../biblioteca/', False),
    (GRADE, 'Cases', 'Projetos', '../biblioteca/#projetos', False),
    (GLOBO, 'Agência', 'Site REMIND®', '../', False),
    (ICON('i-spotify'), 'Pra ouvir', 'Playlist REMIND®', 'https://open.spotify.com/playlist/3WauMzS51lKrFX09kxdNVT', True),
    (ICON('i-whatsapp'), 'Contato', 'Manda um alô', '../contato/', False),
]
REDES = [('Instagram', 'https://www.instagram.com/remind.bx/', 'i-instagram'),
         ('LinkedIn', 'https://www.linkedin.com/company/remindbx/', 'i-linkedin'),
         ('Spotify', 'https://open.spotify.com/playlist/3WauMzS51lKrFX09kxdNVT', 'i-spotify')]


def item(link):
    thumb, cat, nome, url, ext = link
    alvo = ' target="_blank" rel="noopener"' if ext else ''
    if thumb.startswith('<'):
        mini = f'<span class="lt-thumb lt-thumb--icon">{thumb}</span>'
    else:
        mini = (f'<span class="lt-thumb"><img src="../assets/img/produtos/{thumb}.webp" alt="" '
                f'loading="lazy" width="500" height="700"></span>')
    return (f'        <li><a class="lt-item reveal" href="{e(url)}"{alvo}>{mini}'
            f'<span><span class="lt-cat">{e(cat)}</span><span class="lt-name">{e(nome)}</span></span>'
            f'<span class="lt-arrow" aria-hidden="true">→</span></a></li>')


def build():
    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    head_old = tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')]
    head_new = '''  <title>Produtos, cases e conteúdos | REMIND®</title>
  <meta name="description" content="Links da REMIND®: ferramentas, livros e guias, a Biblioteca, os projetos, a playlist e o contato, num só lugar.">
  <link rel="canonical" href="https://www.rmnd.com.br/linktree">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="REMIND®">
  <meta property="og:title" content="Produtos, cases e conteúdos | REMIND®">
  <meta property="og:description" content="Ferramentas, livros, guias, Biblioteca e projetos da REMIND®, num só lugar.">
  <meta property="og:url" content="https://www.rmnd.com.br/linktree">
  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/og-image.jpg">
  <meta name="twitter:card" content="summary_large_image">

'''
    out = tpl.replace(head_old, head_new)
    main_old = out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')]
    itens = '\n'.join(item(l) for l in LINKS)
    redes = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ICON(i)}</a></li>' for n, u, i in REDES)
    main_new = f'''  <main class="lt-page">
    <div class="lt-wrap container">
      <h1 class="lt-title">O que deseja <em class="morph">acessar?</em></h1>
      <p class="lt-sub">Produtos, cases e conteúdos da REMIND®.</p>
      <ul class="lt-list">
{itens}
      </ul>
      <ul class="lt-social">{redes}</ul>
    </div>
  </main>'''
    out = out.replace(main_old, main_new)
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    dest = ROOT / 'linktree/index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)   # CSS inline, imagens responsivas, alts etc.
    print('linktree/index.html')


if __name__ == '__main__':
    build()
