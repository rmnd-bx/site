"""Gera biblioteca/index.html a partir da lista de posts abaixo.
Para adicionar um artigo ou case, inclua um item na lista e rode:
    python3 tools/build-biblioteca.py
"""
from html import escape
import pathlib, re

ARTIGOS = [
  ("branding-com-cadeira-cativa-na-mesa-das-decisoes", "Branding na mesa de decisões.", "Entenda por que o branding deve fazer parte das decisões do negócio e como influencia o posicionamento, a diferenciação e a experiência.", "mesa-das-decisoes"),
  ("seu-negocio-evoluiu-e-a-marca", "Seu negócio evoluiu. E a marca?", "Saiba quando é hora de rever sua estratégia de marca e como alinhar posicionamento, identidade e experiência ao crescimento e à evolução do seu negócio.", "seu-negocio-evoluiu"),
  ("jornada-do-cliente-do-zero-do-caos-a-conversao", "Do caos à conversão: guie seu cliente na decisão de compra", "O mapa “Jornada do cliente: do zero a venda” é uma solução prática que ensina tudo o que você precisa saber sobre funil de vendas, níveis de interesse do consumidor, conteúdos estratégicos e jornada de consumo.", "jornada-do-cliente"),
  ("brand-strategy-e-o-destino-das-pme-s-no-brasil", "6 em cada 10 empresas fecham antes dos 5 anos. A sua vai virar estatística?", "Sobreviver por mais de 5 anos no Brasil é um desafio e tanto como empresa. Principalmente para as pequenas e médias.", "brand-strategy"),
  ("como-ser-atrativo-onde-tudo-e-atrativo-o-tempo-todo", "Como ser atrativo onde tudo é atrativo o tempo todo?", "Entre tudo e tantas coisas, é preciso saber se diferenciar na era digital.", "como-ser-atrativo"),
  ("organizacao-planejamento-e-rotina-profissional", "Organização, planejamento e rotina profissional", "O papo de hoje é sobre organização, planejamento e rotina profissional.", "organizacao"),
  ("estudo-de-caso-ate-onde-sua-marca-pode-ir", "Estudo de caso | Até onde sua marca pode ir?", "", "estudo-de-caso"),
  ("domine-a-sua-estrategia-de-marca-para-ganhar-o-jogo", "Domine a sua estratégia de marca para ganhar o jogo", "Assim como no mundo dos jogos, a sua marca deve dominar a estratégia para ganhar mercado e estar sempre um passo à frente.", "domine-estrategia"),
  ("humanizacao-de-marcas", "Humanização de marcas", "Em algum momento, os negócios esqueceram que, no fim do dia, quem consome são as pessoas. Humanizar a marca não deveria ser uma tendência, mas sim um requisito básico de posicionamento e comunicação dentro e fora das organizações.", "humanizacao"),
  ("ocio-criativo", "Ócio criativo", "O termo “ócio” está quase sempre associado a algo ruim, como preguiça e falta de vontade. Mas isso não precisa ser algo negativo. Vem entender como aproveitar o ócio para produzir mais e melhor.", "ocio-criativo"),
  ("burnout", "De onde vem esse burnout?", "É sobre isso, mas não tá tudo bem.", "burnout"),
  ("marcas-globais", "Global branding", "O que levar em consideração para construir ou posicionar uma marca global?", "marcas-globais"),
  ("cenario-pos-pandemico-consumidor-do-futuro", "Cenário pós-pandêmico & consumidor do futuro", "Conheça as mudanças de mercado e o impacto disso para as marcas.", "pos-pandemia"),
  ("jornada-do-usuario-do-zero-a-fidelizacao", "Jornada do usuário: do zero a fidelização", "Apenas 3% dos seus potenciais clientes estão prontos para comprar. É por isso que você deve olhar para a experiência da sua marca.", "jornada-do-usuario"),
  ("impacto-da-experiencia-de-marca", "Impacto da experiência de marca", "A criação de marcas bem posicionadas no mercado tem inúmeros objetivos, mas o principal deles é gerar valor.", "impacto-experiencia"),
]

# (slug, nome, entregas, imagem, largura do logo no Figma)
CASES = [
  ("case-home-xperts", "Home Xperts", "Estratégia Verbal Visual Pitch Site", "homexperts", 450),
  ("case-dgenny", "Dgenny AI", "Estratégia Verbal Visual Site", "dgenny", 400),
  ("case-feni", "FE/NI Consulting", "Estratégia Naming Verbal Visual Pitch Site", "feni", 237),
  ("case-eqo", "EQO. Clínica de Saúde", "Estratégia Naming Verbal Visual Pitch Site Produtos", "eqo", 271),
  ("case-enchanter", "Enchanter Seguros de Luxo", "Estratégia Verbal Visual Pitch Site", "enchanter", 460),
  ("case-peti", "Péti Wellness", "Verbal Visual Site", "peti", 201),
  ("case-zact", "Z-ACT® Cloud Solutions", "Estratégia Naming Verbal Visual Pitch Site", "zact", 296),
  ("case-bria-saude", "Bria Saúde", "Estratégia Naming Verbal Visual Pitch Site Produtos", "bria", 250),
  ("case-corx", "CORX", "Estratégia Naming Verbal Visual Pitch Site Produtos", "corx", 278),
  ("nion", "Nion Network", "Estratégia Naming Verbal Visual Pitch Site", "nion", 253),
  ("case-dr-gustavo-amarante", "Dr. Gustavo Amarante", "Estratégia Verbal Visual Site", "gustavo", 450),
]

# Posts da categoria “Ferramentas” (materiais práticos); os demais são artigos
FERRAMENTAS = {"jornada-do-cliente-do-zero-do-caos-a-conversao", "organizacao-planejamento-e-rotina-profissional"}

def artigo(slug, titulo, resumo, img):
    cat, rotulo = ('ferramenta', 'Ferramenta') if slug in FERRAMENTAS else ('artigo', 'Artigo')
    resumo_html = f'\n          <p class="post__excerpt">{escape(resumo)}</p>' if resumo else ''
    return f'''        <article class="post" data-cat="{cat}">
          <div class="post__top"><span class="post__num" aria-hidden="true"></span><span class="pill">{rotulo}</span></div>
          <a class="post__media" href="../{slug}/" tabindex="-1" aria-hidden="true"><img src="../assets/img/biblioteca/{img}.webp" alt="" loading="lazy" width="1200" height="675"></a>
          <h2 class="post__title"><a href="../{slug}/">{escape(titulo)}</a></h2>{resumo_html}
          <a class="link-line post__more" href="../{slug}/" aria-label="Ver mais: {escape(titulo)}"><span>VER MAIS</span></a>
        </article>'''

def case(slug, nome, entregas, img, logo_w):
    tags = ''.join(f'<li>{escape(t)}</li>' for t in entregas.split())
    return f'''        <article class="post" data-cat="projeto">
          <div class="post__top"><span class="post__num" aria-hidden="true"></span><span class="pill">Projeto</span></div>
          <a class="post__media post__media--case" href="../{slug}/" tabindex="-1" aria-hidden="true"><img class="post__bg" src="../assets/img/projetos/{img}-bg.webp" alt="" loading="lazy" width="2200" height="1415"><img class="post__logo" src="../assets/img/projetos/{img}-logo.svg" alt="" loading="lazy" style="--w: {logo_w / 6.86 * .75:.1f}%"></a>
          <h2 class="post__title"><a href="../{slug}/">{escape(nome)}</a></h2>
          <ul class="post__tags" aria-label="Entregas">{tags}</ul>
          <a class="link-line post__more" href="../{slug}/" aria-label="Ver mais: {escape(nome)}"><span>VER MAIS</span></a>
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
print(f'biblioteca/index.html: {len(ARTIGOS)} artigos + {len(CASES)} cases')
