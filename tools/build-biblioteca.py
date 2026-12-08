"""Gera biblioteca/index.html a partir da lista de posts abaixo.
Para adicionar um artigo ou case, inclua um item na lista e rode:
    python3 tools/build-biblioteca.py
"""
from html import escape
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from posts_data import ARTIGOS, FERRAMENTAS, CASES




def artigo(slug, titulo, resumo, img):
    cat, rotulo = ('ferramenta', 'Ferramenta') if slug in FERRAMENTAS else ('artigo', 'Artigo')
    resumo_html = f'\n          <p class="post__excerpt">{escape(resumo)}</p>' if resumo else ''
    return f'''        <article class="post" data-cat="{cat}">
          <div class="post__top"><span class="post__num" aria-hidden="true"></span><span class="pill">{rotulo}</span></div>
          <a class="post__media" href="../{slug}/" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><img src="../assets/img/biblioteca/{img}.webp" alt="" loading="lazy" width="1200" height="675"></a>
          <h2 class="post__title"><a href="../{slug}/" target="_blank" rel="noopener">{escape(titulo)}</a></h2>{resumo_html}
          <a class="link-line post__more" href="../{slug}/" target="_blank" rel="noopener" aria-label="Ver mais: {escape(titulo)}"><span>VER MAIS</span></a>
        </article>'''

def case(slug, nome, entregas, img, logo_w):
    tags = ''.join(f'<li>{escape(t)}</li>' for t in entregas.split())
    return f'''        <article class="post" data-cat="projeto">
          <div class="post__top"><span class="post__num" aria-hidden="true"></span><span class="pill">Projeto</span></div>
          <a class="post__media post__media--case" href="../{slug}/" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><img class="post__bg" src="../assets/img/projetos/{img}-bg.webp" alt="" loading="lazy" width="2200" height="1415"><img class="post__logo" src="../assets/img/projetos/{img}-logo.svg" alt="" loading="lazy" style="--w: {logo_w / 6.86 * .75:.1f}%"></a>
          <h2 class="post__title"><a href="../{slug}/" target="_blank" rel="noopener">{escape(nome)}</a></h2>
          <ul class="post__tags" aria-label="Entregas">{tags}</ul>
          <a class="link-line post__more" href="../{slug}/" target="_blank" rel="noopener" aria-label="Ver mais: {escape(nome)}"><span>VER MAIS</span></a>
        </article>'''

# Ordem em “Tudo”: alterna artigo e case; os artigos restantes vão no fim
itens, a, c = [], list(ARTIGOS), list(CASES)
while a or c:
    if a: itens.append(artigo(*a.pop(0)))
    if c: itens.append(case(*c.pop(0)))

root = pathlib.Path(__file__).resolve().parent.parent
tpl = (root / 'tools' / 'biblioteca.template.html').read_text(encoding='utf-8')
out = tpl.replace('<!-- POSTS -->', '\n'.join(itens))
(root / 'biblioteca' / 'index.html').write_text(out, encoding='utf-8')
__import__('site_perf').otimizar_pagina((root / 'biblioteca' / 'index.html'))   # CSS inline, imagens responsivas, alts etc.
print(f'biblioteca/index.html: {len(ARTIGOS)} artigos + {len(CASES)} cases')
