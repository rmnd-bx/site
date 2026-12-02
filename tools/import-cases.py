"""Importa o conteúdo dos projetos (cases) do site antigo no Duda para content/cases/<slug>.json
e baixa as imagens para assets/img/projetos/<img>/NN.webp.

    python3 tools/import-cases.py              # todos os cases da lista CASES (menos os de KEEP)
    python3 tools/import-cases.py case-corx    # só alguns
    python3 tools/import-cases.py --imagens    # só rebaixa as imagens (mantém textos e moodboard)

O moodboard não existe no Duda: quando houver, preencha "moodboard" no JSON à mão
(lista de [esquerda, direita, valor 0–1]); sem ele, a página mostra só atributos e personalidade.
"""
import io, json, pathlib, re, sys, urllib.request
from html.parser import HTMLParser
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from posts_data import CASES                          # noqa: E402

SITE = 'https://www.rmnd.com.br/'
KEEP = {'case-home-xperts'}                             # montado à mão (moodboard do anexo)
UA = {'User-Agent': 'Mozilla/5.0 (site-migration)'}
VOID = {'img', 'br', 'meta', 'input', 'source', 'link', 'hr', 'area', 'base', 'col', 'embed', 'param', 'track', 'wbr'}
BLOCK = {'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'br', 'section'}
SERVICOS = {'Verbal': 'Id. Verbal', 'Visual': 'Id. Visual'}
DIM = {'Divertida': 'Diversão', 'Divertido': 'Diversão', 'Audaciosa': 'Audácia', 'Sofisticada': 'Sofisticação',
       'Sensível': 'Sensibilidade', 'Credível': 'Credibilidade'}


class Parser(HTMLParser):
    """Achata a página em tokens: ('t', texto) · ('br',) no fim de cada bloco · ('img', url)."""
    def __init__(self):
        super().__init__(); self.tok = []; self.stack = []; self.skip = 0

    def hidden(self):
        return any('hide-for-large' in c for _, c in self.stack)

    def handle_starttag(self, t, a):
        a = dict(a)
        if t in ('script', 'style', 'noscript'): self.skip += 1
        if t == 'img':
            src = a.get('data-src') or a.get('src') or ''
            if src.startswith('http') and not self.hidden(): self.tok.append(('img', src))
            return
        if t in BLOCK: self.tok.append(('br',))
        if t not in VOID: self.stack.append((t, a.get('class') or ''))

    def handle_endtag(self, t):
        if t in ('script', 'style', 'noscript'): self.skip -= 1
        if t in BLOCK: self.tok.append(('br',))
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == t: del self.stack[k:]; break

    def handle_data(self, d):
        if self.skip or self.hidden(): return
        d = ' '.join(d.replace('﻿', '').split())
        if d: self.tok.append(('t', d))


def blocks(tokens):
    """Agrupa os textos em blocos (parágrafos) separados pelos fins de bloco."""
    out, cur = [], []
    for tk in tokens:
        if tk[0] == 't': cur.append(tk[1])
        elif cur: out.append(fix(' '.join(cur))); cur = []
    if cur: out.append(fix(' '.join(cur)))
    return out


def fix(s):
    s = re.sub(r'\s+([,.;:!?)])', r'\1', s)
    s = re.sub(r'([“(])\s+', r'\1', s)
    s = re.sub(r'(^|\s)"', r'\1“', s).replace('"', '”')
    return s.strip()


def sentence(s):
    s = s.strip()
    return s[:1].upper() + s[1:].lower() if s else s


def extract(page):
    p = Parser(); p.feed(page)
    tok = p.tok
    # conteúdo: entre o 2º "área de membros" (menu) e "mais PROJETOS"
    idx = [i for i, t in enumerate(tok) if t == ('t', 'área de membros')]
    end = next(i for i, t in enumerate(tok) if t[0] == 't' and t[1].lower().startswith('mais projetos'))
    tok = tok[idx[1] + 1:end]
    texts = [t[1] for t in tok if t[0] == 't']
    at = lambda s: texts.index(s)
    i_proj, i_attr, i_pers, i_br = at('Projeto'), at('Principais atributos'), at('Personalidade'), at('Brand Reminder')

    # descrição: blocos entre o nome e "Projeto" (une num parágrafo só)
    first_img = next(k for k, t in enumerate(tok) if t[0] == 'img')
    tpos = [k for k, t in enumerate(tok) if t[0] == 't']
    k_proj, k_info_end = tpos[i_proj], tpos[i_br]
    desc_blocks = blocks(tok[tpos[1]:k_proj])
    description = ' '.join(desc_blocks)

    services = [SERVICOS.get(s, s) for s in texts[i_proj + 1:i_attr]]
    attributes = texts[i_attr + 1:i_pers]
    pers = texts[i_pers + 1:i_br]
    personality = {}
    for v, d in zip(pers[0::2], pers[1::2]):
        personality[DIM.get(d, d)] = float(v.rstrip('%').replace(',', '.'))

    # Brand Reminder: depois de "( o que é? )": título + parágrafos até a 1ª imagem
    k = tpos[i_br]
    rest = [t for t in tok[k + 1:first_img]]
    while rest and (rest[0][0] != 't' or rest[0][1] in ('(', 'o que é?', ')')): rest.pop(0)
    br_blocks = blocks(rest)
    title, text = br_blocks[0], br_blocks[1:]

    imgs = []
    for t in tok[first_img:]:
        if t[0] != 'img': continue
        u = re.sub(r'\?.*$', '', t[1])
        if u not in imgs: imgs.append(u)
    return description, services, attributes, personality, sentence(title), text, imgs


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def save_img(url, dest):
    """Melhor qualidade possível: sem redimensionar abaixo do original (máx. 2560 px de largura);
    WebP sem perda quando não fica muito maior que o WebP qualidade 95, senão qualidade 95."""
    data = fetch(url)
    im = Image.open(io.BytesIO(data))
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    if im.mode == 'RGBA' and im.getextrema()[3][0] == 255: im = im.convert('RGB')
    if im.width > 2560: im = im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS)
    lossy, lossless = io.BytesIO(), io.BytesIO()
    im.save(lossy, 'WEBP', quality=95, method=6)
    im.save(lossless, 'WEBP', lossless=True, quality=100, method=6)
    best = lossless if len(lossless.getvalue()) <= 2 * len(lossy.getvalue()) else lossy
    dest.write_bytes(best.getvalue())
    return im.width, im.height


def run(slug, only_images=False):
    case = next(c for c in CASES if c[0] == slug)
    _s, nome, _e, key, _w = case
    page = fetch(SITE + slug).decode('utf-8')
    description, services, attributes, personality, title, text, imgs = extract(page)
    folder = ROOT / 'assets/img/projetos' / key
    folder.mkdir(parents=True, exist_ok=True)
    files = []
    for n, u in enumerate(imgs, 1):
        dest = folder / f'{n:02d}.webp'
        w, h = save_img(u, dest)
        files.append([str(dest.relative_to(ROOT)), w, h])
    out = ROOT / 'content/cases' / f'{slug}.json'
    if only_images:                                    # mantém o texto/moodboard do JSON e troca só as imagens
        data = json.loads(out.read_text(encoding='utf-8'))
        data['cover'], data['images'] = files[0], files[1:]
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'{slug}: {len(files)} imagens atualizadas')
        return
    data = {
        'slug': slug, 'name': nome, 'description': description, 'services': services,
        'attributes': attributes, 'personality': personality, 'moodboard': [],
        'brand_reminder': {'title': title, 'text': text},
        'cover': files[0], 'images': files[1:],
    }
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{slug}: {len(files)} imagens, serviços={services}, personalidade={personality}')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--imagens' in sys.argv:                         # só rebaixa as imagens (todos os cases, inclusive os de KEEP)
        for s in args or [c[0] for c in CASES]: run(s, only_images=True)
    else:
        for s in args or [c[0] for c in CASES if c[0] not in KEEP]: run(s)
