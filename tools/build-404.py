"""Página 404 (404.html na raiz): o GitHub Pages mostra ela pra qualquer endereço que não existe.

    python3 tools/build-404.py

Como pode aparecer em qualquer profundidade de pasta, usa caminhos absolutos (/assets/...), que funcionam
no domínio próprio (www.rmnd.com.br). Fica fora do Google (noindex).
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build():
    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    head_old = tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')]
    head_new = '''  <title>Página não encontrada | REMIND®</title>
  <meta name="description" content="Esta página não existe ou mudou de endereço.">
  <meta name="robots" content="noindex">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

'''
    out = tpl.replace(head_old, head_new)
    main_old = out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')]
    main_new = '''  <main class="contact-page">
    <section class="ct-hero container" aria-labelledby="nf-title">
      <div class="ct-hero__left">
        <h1 class="ct-title nf-title" id="nf-title">Página<br>não <em class="morph">encontrada.</em></h1>
        <div class="ct-dots" aria-hidden="true"></div>
      </div>
      <div class="nf-box">
        <p class="ac-lead">O endereço que você abriu não existe ou mudou de lugar. Dá pra seguir por aqui:</p>
        <ul class="nf-links">
          <li><a class="btn-pill" href="../">Ir para o início</a></li>
          <li><a class="link-line" href="../biblioteca/"><span>Biblioteca</span></a></li>
          <li><a class="link-line" href="../biblioteca/#projetos"><span>Projetos</span></a></li>
          <li><a class="link-line" href="../contato/"><span>Contato</span></a></li>
        </ul>
      </div>
    </section>
  </main>'''
    out = out.replace(main_old, main_new)
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('"../', '"/').replace("'../", "'/").replace('url(../', 'url(/')   # caminhos absolutos
    (ROOT / '404.html').write_text(out, encoding='utf-8')
    print('404.html')


if __name__ == '__main__':
    build()
