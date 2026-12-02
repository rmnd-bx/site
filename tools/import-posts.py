"""Importa os posts (artigos e ferramentas) do site antigo no Duda para content/posts/<slug>.json
e baixa as imagens para assets/img/posts/.

Uso (uma vez, ou para reimportar um post específico):
    python3 tools/import-posts.py [slug ...]

Depois de importado, o conteúdo é editado direto no JSON e as páginas são geradas com
    python3 tools/build-posts.py
"""
import html, io, json, math, pathlib, re, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from posts_data import ARTIGOS                      # noqa: E402
from extract_duda import extract                    # noqa: E402

SITE = 'https://www.rmnd.com.br/'
SLUGS = [a[0] for a in ARTIGOS]
KEEP = {'branding-com-cadeira-cativa-na-mesa-das-decisoes'}   # montado à mão; não reimportar

# Chamadas finais (CTA) que no post original eram parágrafos soltos: índices dos blocos
CTA = {
    'seu-negocio-evoluiu-e-a-marca': {'from': 25, 'button': 'Conheça nossa abordagem de Branding'},
    'jornada-do-cliente-do-zero-do-caos-a-conversao': {'from': 13, 'button': 'Acesse o Mapa agora mesmo'},
}



def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (site migration)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save_image(url, dest_noext, max_w=1600):
    """Baixa e salva como .webp (ou .gif se for animado). Retorna o caminho relativo à raiz."""
    url = re.sub(r'(?<!:)//+', '/', url)
    data = fetch(url)
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    if getattr(im, 'is_animated', False):
        out = dest_noext.with_suffix('.gif'); out.write_bytes(data)
    else:
        out = dest_noext.with_suffix('.webp')
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        if im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        im.save(out, quality=84 if max_w < 1920 else 78)
    chk = Image.open(out)
    w, h = chk.size
    transp = chk.mode in ('RGBA', 'LA', 'P') and chk.convert('RGBA').getchannel('A').getextrema()[0] < 250
    return str(out.relative_to(ROOT)), w, h, transp


def tidy(h):
    h = h.replace('\xa0', ' ')
    for _ in range(3):
        h = re.sub(r'<(b|i)>\s*</\1>', ' ', h)
        h = re.sub(r'</(b|i)>(\s*)<\1>', r'\2', h)
    h = re.sub(r'<b>(\s*<br>\s*)</b>', r'\1', h)
    h = re.sub(r'\s+', ' ', h).strip()
    h = re.sub(r'\s+([.,;:!?])', r'\1', h) if False else h
    return h


def local_links(h):
    def rep(m):
        href = html.unescape(m.group(1))
        mm = re.match(r'^(?:https?://(?:www\.)?rmnd\.com\.br)?/([a-z0-9\-]+)/?$', href)
        if mm and mm.group(1) in SLUGS: href = f'../{mm.group(1)}/'
        elif href.startswith('/'): href = SITE + href.lstrip('/')
        ext = '' if href.startswith('../') or href.startswith('mailto:') else ' target="_blank" rel="noopener"'
        return f'<a href="{html.escape(href)}"{ext}>'
    return re.sub(r'<a href="([^"]*)">', rep, h)


def is_full_bold(h):
    inner = re.sub(r'[.:!?]+$', '', re.sub(r'<br>', '', h).strip()).strip()
    return bool(re.fullmatch(r'(<b>.*?</b>\s*)+', inner)) and '<b>' in inner and not re.sub(r'<b>.*?</b>|\s', '', inner)


def strip_tags(h): return re.sub(r'<[^>]+>', '', h)


def import_post(slug):
    raw = fetch(SITE + slug).decode('utf-8')
    d = extract(raw)
    meta = d['meta']
    info = next(a for a in ARTIGOS if a[0] == slug)
    key = info[3]
    imgdir = ROOT / 'assets/img/posts' / key
    imgdir.mkdir(parents=True, exist_ok=True)
    blocks = d['blocks']

    # navegação "< Post mais antigo" etc. no fim
    while blocks and blocks[-1]['t'] == 'p' and re.fullmatch(r'\s*(<|>|Post mais (novo|antigo)\s*[<>]?|[<>]?\s*Post mais (novo|antigo))\s*', html.unescape(blocks[-1]['text'])):
        blocks.pop()

    # autores: foto + nome (com link) + até 2 linhas de função — no fim ou no meio do texto (coautores)
    authors, k = [], 0
    while k < len(blocks):
        b = blocks[k]
        nxt = blocks[k + 1] if k + 1 < len(blocks) else None
        if b['t'] == 'img' and nxt and nxt['t'] == 'p' and re.search(r'linkedin\.com/in/', nxt.get('html', '')) and len(nxt['text']) < 40:
            url = html.unescape(re.search(r'href="([^"]+)"', nxt['html']).group(1))
            roles, j = [], k + 2
            while j < len(blocks) and j < k + 4 and blocks[j]['t'] == 'p' and len(blocks[j]['text']) < 60 and not re.search(r'<b>|<a ', blocks[j]['html']):
                roles.append(html.unescape(blocks[j]['text'])); j += 1
            name = html.unescape(nxt['text']).strip()
            slugname = re.sub(r'[^a-z0-9]+', '-', name.lower().translate(str.maketrans('áàâãéêíóôõúç', 'aaaaeeiooouc'))).strip('-')
            photo = ROOT / 'assets/img/autores' / slugname
            photo.parent.mkdir(parents=True, exist_ok=True)
            ppath = photo.with_suffix('.webp')
            if not ppath.exists(): ppath = pathlib.Path(save_image(b['src'], photo, 400)[0]); ppath = ROOT / ppath
            if name == 'Victória Monteiro': roles = ['Founder REMIND®', 'Mercadóloga e especialista em BX']
            authors.append({'name': name, 'url': url, 'role': ' · '.join(roles), 'photo': str(ppath.relative_to(ROOT))})
            del blocks[k:j]
            continue
        k += 1

    # repetição do título no começo
    norm = lambda s: re.sub(r'[^a-z0-9à-ú]', '', s.lower())
    if blocks and blocks[0].get('text') and norm(blocks[0]['text']) == norm(d['title']):
        blocks.pop(0)

    cta = None
    if slug in CTA:
        c = CTA[slug]; seg = blocks[c['from']:]; del blocks[c['from']:]
        link = None; texts = []
        for b in seg[1:]:
            m = re.search(r'<a href="([^"]+)"', b.get('html', ''))
            if m and not link: link = html.unescape(m.group(1)); continue
            texts.append(tidy(b['html']))
        cta = {'title': strip_tags(tidy(seg[0]['html'])).strip(), 'text': ' '.join(texts), 'button': c['button'], 'href': link}

    # 1) achata os blocos de texto em partes (um parágrafo do Duda pode ter vários, separados por <br><br>)
    flat = []
    for b in blocks:
        if b['t'] in ('p', 'h2', 'h3', 'quote'):
            h = tidy(b['html'])
            for x in re.split(r'(?:<br>\s*){2,}', h):
                part = re.sub(r'^(?:\s*<br>\s*)+|(?:\s*<br>\s*)+$', '', x.strip())
                txt = strip_tags(part).replace('\ufeff', '').strip()
                if not txt: continue
                bold = is_full_bold(part)
                flat.append({'t': 'text', 'src': b['t'], 'part': part, 'txt': txt, 'size': b.get('size', 0),
                             'bold': bold, 'pbold': bold and '<i>' not in part and '<a' not in part})
        else:
            flat.append(b)

    # 2) classifica: título (h2), subtítulo (h3: negrito solto entre parágrafos), destaque ou parágrafo
    def kind(k):
        x = flat[k]; size, txt = x['size'], x['txt']
        if x['src'] in ('h2', 'h3') or (x['bold'] and 24 <= size <= 27 and len(txt) <= 110): return 'h2'
        if size >= 28 or (size >= 25 and not x['bold']) or (size >= 24 and len(txt) > 110): return 'big'
        if x['pbold'] and size in (0, 20) and len(txt) <= 90:
            nb = lambda j: 0 <= j < len(flat) and flat[j]['t'] == 'text' and flat[j]['pbold'] and flat[j]['size'] in (0, 20)
            if (not nb(k - 1) and not nb(k + 1) and not re.match(r'[\d•+\-–—]', txt)
                    and (txt.rstrip().endswith(('?', ':')) or txt.isupper() or '|' in txt)): return 'h3'
        return 'p'

    out, n_img, first = [], 0, True
    for k, b in enumerate(flat):
        t = b['t']
        if t == 'text':
            part, txt = b['part'], b['txt']
            kd = kind(k)
            if kd in ('h2', 'h3', 'big'):
                clean = re.sub(r'^(<br>\s*)+|(\s*<br>)+$', '', re.sub(r'</?b>', '', part).strip())
                out.append(f'<p class="art-big">{local_links(clean)}</p>' if kd == 'big' else f'<{kd}>{local_links(clean)}</{kd}>')
            else:
                cls = ' class="art-lead"' if first and re.match(r'[A-Za-zÀ-ú]', txt) and not b['bold'] else ''
                out.append(f'<p{cls}>{local_links(part)}</p>')
            first = False
        elif t in ('ul', 'ol'):
            items = ''.join(f'<li>{local_links(tidy(x))}</li>' for x in b['items'])
            out.append(f'<{t} class="art-list{" art-list--num" if t == "ol" else ""}">{items}</{t}>')
            first = False
        elif t == 'img':
            n_img += 1
            path, w, h, transp = save_image(b['src'], imgdir / f'{n_img:02d}')
            alt = html.escape(b.get('alt') or '')
            mod = ' art-fig--icon' if w <= 120 else (' art-fig--light' if transp else '')
            out.append(f'<figure class="art-fig{mod}"><img src="../{path}" alt="{alt}" width="{w}" height="{h}" loading="lazy"></figure>')
            first = False
        elif t == 'button':
            href = b['href']; href = SITE + href.lstrip('/') if href.startswith('/') else href
            out.append(f'<p class="art-btn"><a class="btn-pill" href="{html.escape(href)}" target="_blank" rel="noopener">{html.escape(b["text"])}</a></p>')
        elif t == 'video':
            out.append(f'<figure class="art-video"><iframe src="{html.escape(b["src"])}" loading="lazy" allowfullscreen title="Vídeo"></iframe></figure>')

    # capa
    cover = ROOT / 'assets/img/posts' / f'{key}.webp'
    if True:   # sempre regrava a capa ao reimportar
        full = re.sub(r'/opt/|-\d+w(?=\.)', lambda m: '/' if m.group(0) == '/opt/' else '', meta['og:image'])
        try: save_image(full, cover.with_suffix(''), 1920)
        except Exception: save_image(meta['og:image'], cover.with_suffix(''), 1920)

    body = '\n'.join(out)
    words = len(strip_tags(body).split())
    post = {
        'slug': slug,
        'seo_title': html.unescape(meta.get('og:title') or info[1]),
        'description': meta.get('description') or meta.get('og:description') or info[2],
        'published': meta.get('article:published_time', ''),
        'cover': f'assets/img/posts/{key}.webp',
        'cover_alt': '',
        'authors': authors,
        'reading_min': max(1, math.ceil(words / 200)),
        'body_html': body,
        'cta': cta,
    }
    dest = ROOT / 'content/posts' / f'{slug}.json'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(post, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{slug}: {len(out)} blocos, {n_img} imagens, {post["reading_min"]} min, autores: {", ".join(a["name"] for a in authors) or "REMIND®"}')


if __name__ == '__main__':
    for s in (sys.argv[1:] or [s for s in SLUGS if s not in KEEP]):
        import_post(s)
