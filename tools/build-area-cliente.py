"""Área do cliente (area-do-cliente/index.html): login que leva cada cliente ao seu job board.

O site é estático (sem servidor), então não há como checar senha no servidor. Cada link de
job board é guardado CRIPTOGRAFADO em content/clientes.json (AES-GCM, chave PBKDF2-SHA256 de
usuário + senha). Sem a senha certa, o navegador não consegue descobrir o link. O usuário também
não fica visível: o arquivo guarda só um resumo (hash) dele.

    python3 tools/build-area-cliente.py add <usuario> <link-do-job-board> [senha]   # sem senha: gera uma
    python3 tools/build-area-cliente.py remove <usuario>
    python3 tools/build-area-cliente.py                                             # só gera a página

Anote a senha na hora: ela não fica salva em lugar nenhum. Para trocar, rode "add" de novo.
Importante: o job board em si também precisa ter acesso restrito (ou link não listado), porque
quem tiver o link consegue abrir.
"""
import base64, hashlib, html, json, os, pathlib, secrets, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DADOS = ROOT / 'content/clientes.json'
ITER = 250_000
b64 = lambda b: base64.b64encode(b).decode()


def uid(usuario):
    return hashlib.sha256(('remind-area:' + usuario.strip().lower()).encode()).hexdigest()[:24]


def carregar():
    return json.loads(DADOS.read_text(encoding='utf-8')) if DADOS.exists() else {}


def salvar(d):
    DADOS.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def add(usuario, url, senha=None):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    senha = senha or secrets.token_urlsafe(9)
    salt, iv = os.urandom(16), os.urandom(12)
    chave = hashlib.pbkdf2_hmac('sha256', (usuario.strip().lower() + ':' + senha).encode(), salt, ITER, 32)
    ct = AESGCM(chave).encrypt(iv, url.encode(), None)
    d = carregar(); d[uid(usuario)] = {'s': b64(salt), 'i': b64(iv), 'c': b64(ct)}; salvar(d)
    print(f'cliente salvo: usuário "{usuario.strip().lower()}" · senha "{senha}"  (anote a senha agora)')


def remove(usuario):
    d = carregar()
    print('removido' if d.pop(uid(usuario), None) else 'usuário não encontrado'); salvar(d)


JS = r'''
(() => {
  const DADOS = __DADOS__, ITER = __ITER__;
  const f = document.getElementById('login'), msg = document.getElementById('login-msg'), btn = f.querySelector('button');
  const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
  f.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const usuario = f.usuario.value.trim().toLowerCase(), senha = f.senha.value;
    msg.textContent = ''; btn.disabled = true; btn.querySelector('span').textContent = 'Entrando…';
    try {
      const enc = new TextEncoder();
      const id = hex(await crypto.subtle.digest('SHA-256', enc.encode('remind-area:' + usuario))).slice(0, 24);
      const e = DADOS[id]; if (!e) throw 0;
      const base = await crypto.subtle.importKey('raw', enc.encode(usuario + ':' + senha), 'PBKDF2', false, ['deriveKey']);
      const chave = await crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt: bytes(e.s), iterations: ITER },
        base, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
      const url = new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: bytes(e.i) }, chave, bytes(e.c)));
      location.href = url;
    } catch (_) {
      msg.textContent = 'Usuário ou senha incorretos.';
      btn.disabled = false; btn.querySelector('span').textContent = 'Entrar';
    }
  });
})();
'''


def build():
    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    head_old = tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')]
    head_new = '''  <title>Área do cliente | REMIND®</title>
  <meta name="description" content="Acesso dos clientes da REMIND® ao job board do projeto.">
  <meta name="robots" content="noindex, nofollow">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

'''
    out = tpl.replace(head_old, head_new)
    main_old = out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')]
    main_new = '''  <main class="contact-page">
    <section class="ct-hero container" aria-labelledby="ac-title">
      <div class="ct-hero__left">
        <h1 class="ct-title" id="ac-title">Área do<br><em class="morph">cliente.</em></h1>
        <div class="ct-dots" aria-hidden="true"></div>
      </div>
      <form class="ac-form" id="login" autocomplete="on">
        <p class="ac-lead">Entre com o usuário e a senha que a REMIND® enviou pra você e acesse o job board do seu projeto.</p>
        <label class="ac-field"><span>Usuário</span><input name="usuario" autocomplete="username" autocapitalize="none" spellcheck="false" required></label>
        <label class="ac-field"><span>Senha</span><input name="senha" type="password" autocomplete="current-password" required></label>
        <p class="ac-msg" id="login-msg" role="alert" aria-live="polite"></p>
        <button class="btn-pill ac-btn" type="submit"><span>Entrar</span></button>
        <p class="ac-help">Esqueceu a senha? <a href="../contato/">Manda um alô</a>.</p>
      </form>
    </section>
  </main>'''
    out = out.replace(main_old, main_new)
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    js = JS.replace('__DADOS__', json.dumps(carregar(), separators=(',', ':'))).replace('__ITER__', str(ITER))
    out = out.replace('  <script src="../assets/js/main.js" defer></script>', f'  <script src="../assets/js/main.js" defer></script>\n  <script>{js}</script>', 1)
    dest = ROOT / 'area-do-cliente/index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)
    print('area-do-cliente/index.html')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['add'] and len(a) in (3, 4): add(*a[1:])
    elif a[:1] == ['remove'] and len(a) == 2: remove(a[1])
    elif a: sys.exit(__doc__)
    build()
