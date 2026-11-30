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
- [ ] Demais páginas (projetos, biblioteca, shop, cases, artigos…) — os links da home já apontam para as mesmas URLs do site atual.

## Rastreamento mantido do site original

Google Tag Manager `GTM-PKJ7X6M7`, Meta Pixel `1463412245737721`, LinkedIn Insight `8218225`.
