"""Extrai o conteúdo de um post de blog do Duda (rmnd.com.br) em blocos simples.

Uso: python3 -I tools/extract_duda.py arquivo.html  → imprime JSON com os blocos.
Blocos: {"t": "h2"|"h3"|"p"|"ul"|"ol"|"img"|"video"|"button"|"quote", ...}
"""
import html, json, re, sys
from html.parser import HTMLParser

INLINE = {'strong': 'b', 'b': 'b', 'em': 'i', 'i': 'i', 'a': 'a', 'br': 'br', 'u': None, 'span': None, 'font': None, 'sup': 'sup', 'sub': 'sub'}

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.depth, self.cur, self.stack, self.list = [], 0, None, [], None
        self.skip = 0
    def flush(self):
        if self.cur is None: return
        tag, buf = self.cur
        txt = re.sub(r'\s+', ' ', ''.join(buf)).strip()
        txt = re.sub(r'(<br>\s*)+$', '', txt).strip()
        txt = re.sub(r'^(\s*<br>)+', '', txt).strip()
        plain = re.sub(r'<[^>]+>', '', txt).strip()
        if plain:
            if self.list is not None and tag == 'li': self.list['items'].append(txt)
            else: self.blocks.append({'t': tag, 'html': txt, 'text': plain, 'size': getattr(self, 'size', 0)})
        self.cur = None
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag in ('script', 'style', 'noscript'): self.skip += 1; return
        if self.skip: return
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'blockquote'):
            self.flush(); self.cur = ('p' if tag == 'blockquote' else tag, []); self.stack = []
            if tag == 'blockquote': self.cur = ('quote', [])
            m = re.search(r'(?<!m-)size-(\d+)', a.get('class') or '')
            self.size = int(m.group(1)) if m else 0
            return
        if tag in ('ul', 'ol'):
            self.flush(); self.list = {'t': tag, 'items': []}; return
        if tag == 'img':
            src = a.get('data-src') or a.get('src') or ''
            if 'cdn-website' in src and not src.endswith('.svg'):
                self.flush(); self.blocks.append({'t': 'img', 'src': src, 'alt': a.get('alt', '')})
            return
        if tag == 'iframe':
            src = a.get('src') or a.get('data-src') or ''
            if src: self.flush(); self.blocks.append({'t': 'video', 'src': src})
            return
        if tag == 'a' and 'dmButtonLink' in (a.get('class') or ''):
            self.flush(); self.cur = ('button', []); self.btn = a.get('href', ''); return
        if self.cur is not None and tag == 'span':
            st = (a.get('style') or '').replace(' ', '').lower()
            bold = re.search(r'font-weight:(bold|[6-9]00)', st) is not None
            ital = 'font-style:italic' in st
            opened = [t for t, on in (('b', bold), ('i', ital)) if on]
            for t in opened: self.cur[1].append(f'<{t}>')
            self.stack.append(opened or None); return
        if self.cur is not None and tag in INLINE and INLINE[tag]:
            t = INLINE[tag]
            if t == 'br': self.cur[1].append('<br>'); return
            if t == 'a':
                href = a.get('href', '')
                self.cur[1].append(f'<a href="{html.escape(href)}">'); self.stack.append('a'); return
            self.cur[1].append(f'<{t}>'); self.stack.append(t); return
        if self.cur is not None and tag in INLINE: self.stack.append(None)
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript'): self.skip -= 1; return
        if self.skip: return
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'blockquote'):
            self.flush(); return
        if tag in ('ul', 'ol') and self.list is not None:
            self.flush()
            if self.list['items']: self.blocks.append(self.list)
            self.list = None; return
        if tag == 'a' and self.cur is not None and self.cur[0] == 'button':
            txt = re.sub(r'<[^>]+>', '', ''.join(self.cur[1])).strip()
            if txt: self.blocks.append({'t': 'button', 'text': ' '.join(txt.split()), 'href': self.btn})
            self.cur = None; return
        if self.cur is not None and tag == 'span':
            if self.stack:
                t = self.stack.pop()
                for x in reversed(t or []): self.cur[1].append(f'</{x}>')
            return
        if self.cur is not None and tag in INLINE and INLINE[tag] and INLINE[tag] != 'br':
            if self.stack:
                t = self.stack.pop()
                if t: self.cur[1].append(f'</{t}>')
        elif self.cur is not None and tag in INLINE and self.stack and self.stack[-1] is None:
            self.stack.pop()
    def handle_data(self, d):
        if self.skip: return
        if self.cur is not None: self.cur[1].append(html.escape(d, quote=False))

def _div_end(raw, start):
    """Fim do <div> que abre em start (contando divs aninhados)."""
    depth, pos = 0, start
    for m in re.finditer(r'<(/?)div\b[^>]*>', raw[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0: return start + m.end()
    return len(raw)

def _clean(raw):
    """Remove blocos só-mobile (duplicados) e simplifica listas “dmPrettyList”."""
    out, pos = [], 0
    for m in re.finditer(r'<div\b[^>]*class="([^"]*)"[^>]*>', raw):
        if m.start() < pos: continue
        cls = m.group(1)
        if 'hide-for-large' in cls and 'hide-for-medium' in cls:
            out.append(raw[pos:m.start()]); pos = _div_end(raw, m.start()); continue
        if 'dmPrettyList' in cls:
            end = _div_end(raw, m.start()); block = raw[m.start():end]
            items = []
            for li in re.findall(r'<li class="listItem".*?</li>', block, flags=re.S):
                href = re.search(r'href="([^"]*)"', li); name = re.search(r'class="itemName"[^>]*>(.*?)</span>', li, flags=re.S)
                text = re.search(r'class="itemText"[^>]*>(.*?)</div>', li, flags=re.S)
                body = re.sub(r'</?p[^>]*>', '', text.group(1)) if text else ''
                label = ' '.join(re.sub(r'<[^>]+>', '', name.group(1)).split()) if name else ''
                if label.startswith('(') and not label.endswith(')'): label += ')'
                link = f' <a href="{href.group(1)}">{label}</a>' if href and label else ''
                items.append(f'<li>{body}{link}</li>')
            out.append(raw[pos:m.start()] + '<ul>' + ''.join(items) + '</ul>'); pos = end; continue
    out.append(raw[pos:])
    return ''.join(out)

def extract(raw):
    raw = _clean(raw)
    i = raw.find('data-auto="blog-post-row"')
    j = min([k for k in (raw.find('Post mais antigo', i), raw.find('Post mais recente', i), raw.find('Gostou? Compartilhe', i)) if k > 0] or [len(raw)])
    seg = raw[raw.rfind('<div', 0, i):j]
    p = P(); p.feed(seg); p.flush()
    meta = {}
    for k in ('og:title', 'og:description', 'og:image', 'article:published_time', 'description'):
        m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]*)"' % k, raw)
        meta[k] = html.unescape(m.group(1)) if m else ''
    # título (h1/h3 do cabeçalho do post, antes da blog-post-row)
    head = raw[:i]
    hs = re.findall(r'<h[1-3][^>]*>(.*?)</h[1-3]>', head, flags=re.S)
    title = html.unescape(' '.join(re.sub(r'<[^>]+>', ' ', hs[-1]).split())) if hs else ''
    return {'title': title, 'meta': meta, 'blocks': p.blocks}

if __name__ == '__main__':
    print(json.dumps(extract(open(sys.argv[1], encoding='utf-8').read()), ensure_ascii=False, indent=1))
