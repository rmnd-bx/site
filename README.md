# Site REMIND® — rmnd.com.br

Site estático (HTML + CSS + JS puro, sem build), migrado da plataforma Duda.

## Estrutura

```
index.html            Home
favicon.ico
assets/
  css/style.css       Estilos globais (cores e fontes em :root)
  js/main.js          Header ao rolar, menu mobile, animações de entrada
  fonts/              TT Firs Neue, Karbon, Rock Salt
  img/                Logos, fotos (WebP otimizado), clientes/, projetos/, biblioteca/
```

## Rodar localmente

```bash
python3 -m http.server 8080
```

Abra http://localhost:8080. Os caminhos são absolutos (`/assets/...`), então o site precisa ser servido a partir da raiz do domínio.

## Status da migração

- [x] Home
- [x] Biblioteca (`biblioteca/`) — artigos, ferramentas e cases, com filtro Tudo / Projetos / Artigos / Ferramentas
- [x] Página de cada artigo e ferramenta (`<slug>/`) — 15 posts
- [x] Página de cada projeto (`case-<nome>/`, `nion/`) — 11 cases
- [ ] Produtos (`produtos/`) — **despublicada por enquanto** (LPs em ajuste): `produtos/` e `shop/` redirecionam pra home e o link saiu do menu/rodapé. Pra voltar: veja o comentário em `tools/build-redirects.py` e `PUBLICADO` em `tools/build-produtos.py`.
- [x] Página de vendas do mapa Jornada do Cliente (`jornada_empreendedor/`) — `python3 tools/build-jornada.py` (textos, preço e link de checkout no próprio script; estilos em `assets/css/jornada.css`)
- [x] Página de vendas do livro Branding & Vendas (`livrobrandingevendas/`) — `python3 tools/build-branding-vendas.py` (usa `jornada.css` + `branding-vendas.css`)
- [x] Modelo de landing page de vendas (`lp-modelo/`, noindex) — `python3 tools/build-lp-modelo.py`; cada texto explica o que vai ali. Pra uma LP nova, copie o script, troque textos/preço/checkout/destino e rode
- [x] Template de LP como motor (`tools/lp_template.py`): cada LP é um script com os textos que chama `gerar(globals())`. Nova LP do Mapa Jornada do Cliente no template (`lp-mapa/`, noindex enquanto não substitui `jornada_empreendedor/`) — `python3 tools/build-lp-mapa.py`
- [x] Nova LP do Guia Estratégia de Vendas (gratuito) no template (`lp-guia/`, noindex enquanto não substitui `guia_geral`) — `python3 tools/build-lp-guia.py`. O motor aceita produto gratuito (`GRATIS`, `GARANTIA = None`), LP sem depoimentos (`DEPOIMENTOS = []`) e vários autores (`AUTORES`)
- [x] Velocidade das LPs de vendas (`tools/lp_perf.py`, chamado pelos dois scripts): CSS inline e minificado, sem Google Fonts, preload só das fontes da 1ª dobra, GTM/Meta/LinkedIn adiados até a 1ª interação (ou 3,5 s). Fontes Firs em WOFF2 (recorte latino, ~26 KB cada; OTF fica de reserva) em todo o site
- [ ] Página de cada projeto (case)
- [ ] Páginas de cada artigo e de cada case (os botões “Ver mais” já apontam para `/<slug>/`)
- [ ] Shop

## Biblioteca: como adicionar um artigo ou case

1. Coloque a imagem em `assets/img/biblioteca/` (artigo) ou o fundo + logo em `assets/img/projetos/` (case).
2. Inclua o item na lista `ARTIGOS` (em `tools/posts_data.py`) ou `CASES` (em `tools/build-biblioteca.py`).
   Posts da categoria Ferramentas também entram em `FERRAMENTAS`, no mesmo arquivo.
3. Rode `python3 tools/build-biblioteca.py` para gerar `biblioteca/index.html`
   (o layout fica em `tools/biblioteca.template.html`).

## Rastreamento mantido do site original

Google Tag Manager `GTM-PKJ7X6M7`, Meta Pixel `1463412245737721`, LinkedIn Insight `8218225`.

## Páginas dos posts (artigos e ferramentas)

- O conteúdo de cada post fica em `content/posts/<slug>.json`: título para SEO, descrição, data,
  capa, autores, tempo de leitura, o texto (`body_html`) e a chamada final (`cta`, opcional).
- O layout fica em `tools/post.template.html` (cabeçalho/rodapé) e em `tools/build-posts.py` (corpo do post).
- Para gerar/atualizar todas as páginas: `python3 tools/build-posts.py`
- Os posts saem com fundo branco (classe `tema-claro` no body; rodapé continua preto). Pra deixar um post preto, coloque `"tema": "escuro"` no JSON dele. Os cases não mudam.
- Os posts foram importados do site antigo com `python3 tools/import-posts.py [slug]`

### Projetos (cases)

- Conteúdo de cada case em `content/cases/<slug>.json` (texto, serviços, atributos, personalidade, moodboard, Brand Reminder, imagens).
- Para gerar/atualizar as páginas: `python3 tools/build-cases.py`
- Importados do site antigo com `python3 tools/import-cases.py [slug]` (o Home Xperts foi montado à mão e não é reimportado).
- O moodboard não existe no site antigo: para exibir o card, preencha `"moodboard"` no JSON com `[["Esquerda", "Direita", 0.0–1.0], …]` e rode o build.
  (baixa texto e imagens; reimportar sobrescreve o JSON do post). O post
  `branding-com-cadeira-cativa-na-mesa-das-decisoes` foi montado à mão e não é reimportado.

### Página de Contato (`contato/`)
- Gerada por `python3 tools/build-contato.py` (estilos `.ct-*` no fim de `assets/css/style.css`).
- Canais (local, WhatsApp, e-mail, redes).
- O link "contato" do menu e do rodapé, em todo o site, aponta pra essa página.

### LP do HUB de Gestão (`lp-hub/`)
- Gerada por `python3 tools/build-lp-hub.py` no template de LP (`tools/lp_template.py`), com textos da página atual (rmnd.com.br/HUBGESTAO).
- Sem depoimentos e sem garantia (a página atual não tem). Imagens ainda são marcações. Fica fora do Google (noindex).
- Voltou pra página de Produtos (4 produtos: 4 colunas no desktop, 2 no tablet, 1 no celular).

## Desempenho, acessibilidade e SEO (`tools/site_perf.py`)
- Todo gerador (`build-*.py` e o template de LP) chama o otimizador no fim; depois de editar uma página à mão
  ou mudar `assets/css/*.css`, rode `python3 tools/site_perf.py` (pode rodar quantas vezes quiser).
- O que ele faz: CSS minificado inline (sem bloqueio de renderização); Open Sans e Poppins servidas pelo site
  (sem Google Fonts); GTM, Meta Pixel e LinkedIn carregam na 1ª interação ou 3,5 s após o load; versões menores
  das imagens (`-480w`, `-800w`, `-1200w`, `-1600w`) com `srcset`/`sizes`; pré-carregamento da imagem principal;
  `alt` descritivo em todas as imagens; dados estruturados (Organization e WebSite na home, Article +
  BreadcrumbList nos artigos, CreativeWork nos cases, CollectionPage na biblioteca, ContactPage no contato);
  links do domínio sempre com barra final (`/pasta/`); `sitemap.xml`, `robots.txt` e `llms.txt` na raiz.
- `llms.txt`: resumo do site pra buscadores de IA (GEO), gerado com serviços, projetos e artigos.
- Indexação: páginas de redirecionamento ficam fora (noindex) e `lp-modelo` também.
- Página 404: `python3 tools/build-404.py` gera `404.html` (o GitHub Pages serve pra qualquer endereço inexistente).
- Efeitos em WebGL da home ficam desligados em navegadores sem aceleração de vídeo (robôs de teste do Google).

## Linktree (`tools/build-linktree.py`)

`linktree/` é a página de links da bio, migrada de rmnd.com.br/linktree: produtos (Mapa, HUB, Livro, Guia),
Biblioteca, Projetos, site, Instagram, LinkedIn, playlist e contato. A página não tem barra de navegação nem rodapé. Para mudar os links, edite a lista `LINKS` e rode
`python3 tools/build-linktree.py`. O link "Memorable Brand Journey" (/mbj) não foi migrado.

## Redirecionamentos do site antigo (`tools/build-redirects.py`)
- Endereços antigos que mudaram ganham uma página que leva pro novo (fora do Google):
  `shop` → home (enquanto Produtos está despublicada), `HUBGESTAO` → lp-hub, `guia_geral` → lp-guia, `jornada_empreendedor` → lp-mapa,
  `case-bria` → case-bria-saude, `case-nion-network` → nion, `da-um-alo` → contato, `projetos` → biblioteca.
- Pra incluir outro, edite `REDIRECTS` e rode `python3 tools/build-redirects.py`.

## LPs fora do ar (revisão)

Enquanto as LPs (Mapa, HUB, Guia, Livro e o modelo) são revisadas, `LPS_NO_AR = False` em `tools/lp_template.py`:
os geradores escrevem em `_previa/<pasta>/` (pasta não publicada; veja em `localhost:8765/_previa/lp-mapa/`),
os endereços públicos e os antigos (`HUBGESTAO`, `guia_geral`, `jornada_empreendedor`) levam pra home, e os
cards de produtos saem do linktree. Pra publicar: `LPS_NO_AR = True`, ajuste `REDIRECTS` em `tools/build-redirects.py`
(comentário no arquivo), apague os redirecionamentos das pastas das LPs e rode os geradores.

Enquanto isso, os botões dos artigos "Jornada do cliente: do zero, do caos à conversão" (Mapa) e "Organização, planejamento e rotina profissional" (HUB) levam pro WhatsApp. Ao publicar as LPs, volte os links pra `../lp-mapa/` e `../lp-hub/` nos JSONs de `content/posts/`.
