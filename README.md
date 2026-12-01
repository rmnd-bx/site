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
- [x] Biblioteca (`biblioteca/`) — artigos + cases, com filtro Tudo / Projeto / Artigo
- [ ] Páginas de cada artigo e de cada case (os botões “Ver mais” já apontam para `/<slug>/`)
- [ ] Shop

## Biblioteca: como adicionar um artigo ou case

1. Coloque a imagem em `assets/img/biblioteca/` (artigo) ou o fundo + logo em `assets/img/projetos/` (case).
2. Inclua o item na lista `ARTIGOS` ou `CASES` em `tools/build-biblioteca.py`.
3. Rode `python3 tools/build-biblioteca.py` para gerar `biblioteca/index.html`
   (o layout fica em `tools/biblioteca.template.html`).

## Rastreamento mantido do site original

Google Tag Manager `GTM-PKJ7X6M7`, Meta Pixel `1463412245737721`, LinkedIn Insight `8218225`.
