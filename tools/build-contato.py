"""Gera a página de Contato (contato/index.html) com o cabeçalho e o rodapé da Biblioteca.

    python3 tools/build-contato.py

Estrutura: 1) título grande + canais (onde estamos, WhatsApp, e-mail, redes);
2) "Vamos conversar sobre o seu desafio" + formulário. O site é estático, então o formulário
monta a mensagem e abre o WhatsApp da REMIND® já preenchido (sem JavaScript, envia só a mensagem).
Estilos em assets/css/style.css (bloco "Página Contato").
"""
import html, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

WHATSAPP_NUM = '5511944439673'
WHATSAPP_TXT = '+55 11 94443-9673'
EMAIL = 'contato@rmnd.com.br'
REDES = [('Instagram', 'https://www.instagram.com/remind.bx/', 'i-instagram'),
         ('LinkedIn', 'https://www.linkedin.com/company/remindbx/', 'i-linkedin'),
         ('Spotify', 'https://open.spotify.com/playlist/3WauMzS51lKrFX09kxdNVT', 'i-spotify')]

PIN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6.5-6.2-6.5-11.2a6.5 6.5 0 0 1 13 0C18.5 14.8 12 21 12 21z"/>'
       '<circle cx="12" cy="9.8" r="2.4"/></svg>')
SOCIAL = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/>'
          '<circle cx="18" cy="18" r="2.5"/><path d="M8.2 10.8l7.6-3.6M8.2 13.2l7.6 3.6"/></svg>')
ICON = lambda i: f'<svg aria-hidden="true"><use href="#{i}"/></svg>'


def build():
    wa = f'https://wa.me/{WHATSAPP_NUM}'
    redes = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ICON(i)}</a></li>' for n, u, i in REDES)
    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    head_old = tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')]
    head_new = '''  <title>Contato | REMIND®</title>
  <meta name="description" content="Fale com a REMIND®: WhatsApp, e-mail e redes sociais. Conte o seu desafio de marca, produto ou experiência e vamos conversar.">
  <link rel="canonical" href="https://www.rmnd.com.br/contato">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="REMIND®">
  <meta property="og:title" content="Contato | REMIND®">
  <meta property="og:description" content="Manda um alô: WhatsApp, e-mail e redes sociais da REMIND®.">
  <meta property="og:url" content="https://www.rmnd.com.br/contato">
  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/og-image.jpg">
  <meta name="twitter:card" content="summary_large_image">

'''
    out = tpl.replace(head_old, head_new)
    main_old = out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')]
    main_new = f'''  <main class="contact-page">
    <!-- 1. TÍTULO + CANAIS -->
    <section class="ct-hero container" aria-labelledby="ct-title">
      <div class="ct-hero__left">
        <h1 class="ct-title" id="ct-title">Manda<br>um alô.</h1>
        <div class="ct-dots" aria-hidden="true"></div>
      </div>
      <ul class="ct-list">
        <li class="ct-item reveal">
          {PIN}
          <div><h2>Onde estamos</h2><p>São Paulo, Brasil</p></div>
        </li>
        <li class="ct-item reveal">
          {ICON('i-whatsapp')}
          <div><h2>WhatsApp</h2><p><a href="{wa}" target="_blank" rel="noopener">{WHATSAPP_TXT}</a></p></div>
        </li>
        <li class="ct-item reveal">
          {ICON('i-mail')}
          <div><h2>E-mail</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
        </li>
        <li class="ct-item reveal">
          {SOCIAL}
          <div><h2>Siga a gente</h2><ul class="ct-social">{redes}</ul></div>
        </li>
      </ul>
    </section>

    <!-- 2. CONVERSA: formulário que abre o WhatsApp com a mensagem pronta -->
    <section class="ct-talk container" aria-labelledby="ct-talk-title">
      <h2 class="ct-title ct-title--sm" id="ct-talk-title">Vamos conversar sobre o seu desafio.</h2>
      <form class="ct-form reveal" action="{wa}" method="get" target="_blank" data-wa="{wa}">
        <label class="ct-field"><span>Nome</span><input name="nome" autocomplete="name" required></label>
        <label class="ct-field"><span>E-mail</span><input name="email" type="email" autocomplete="email" required></label>
        <label class="ct-field ct-field--full"><span>Empresa</span><input name="empresa" autocomplete="organization"></label>
        <label class="ct-field ct-field--full"><span>Conta pra gente o seu desafio</span><textarea name="text" rows="4" required></textarea></label>
        <div class="ct-form__foot">
          <button class="btn-pill" type="submit">Enviar pelo WhatsApp <span aria-hidden="true">→</span></button>
          <p>Prefere e-mail? Escreve pra <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        </div>
      </form>
    </section>
  </main>
  <script>
  // junta os campos numa mensagem só e abre o WhatsApp
  document.querySelector('.ct-form').addEventListener('submit', function (ev) {{
    ev.preventDefault();
    var f = ev.target, v = function (n) {{ return (f.elements[n].value || '').trim(); }};
    var msg = 'Olá! Sou ' + v('nome') + (v('empresa') ? ', da ' + v('empresa') : '') + ' (' + v('email') + ').\\n\\n' + v('text');
    window.open(f.dataset.wa + '?text=' + encodeURIComponent(msg), '_blank', 'noopener');
  }});
  </script>'''
    out = out.replace(main_old, main_new)
    # menu: contato é a página atual; biblioteca e projetos apontam para a biblioteca
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="../contato/">contato</a>', '<a href="./" aria-current="page">contato</a>', 1)
    dest = ROOT / 'contato/index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    print('contato/index.html')


if __name__ == '__main__':
    build()
