"""Gera a página de vendas do mapa "Jornada do Cliente: do Zero à Venda" (jornada_empreendedor/index.html).

    python3 tools/build-jornada.py

Cabeçalho e rodapé vêm de tools/biblioteca.template.html. Os textos ficam nas listas abaixo;
o preço e o link de checkout em PRECO_DE, PRECO e CHECKOUT. Estilos em assets/css/jornada.css.

Ordem da página (estrutura de página de vendas de alta conversão):
hero com CTA → prova social logo no início → o que é → benefícios → método (9 etapas) →
Prompt Lab → 3PAC → transformação ("com o mapa você") → o que está incluso → oferta com
ancoragem de preço + garantia → depoimentos → FAQ (quebra de objeções) → CTA final + WhatsApp.
Barra de compra fixa aparece depois do hero e some na seção da oferta.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s, quote=True)

CHECKOUT = 'https://seguro.rmnd.com.br/r/81F0PFD609'
WHATSAPP = ('https://wa.me/5511944439673?text=Ol%C3%A1,%20gostaria%20de%20saber%20mais%20sobre%20o%20mapa%20'
            'Jornada%20do%20Cliente:%20do%20Zero%20%C3%A0%20Venda.')
PRECO_DE, PRECO = '367', '197'
IMG = '../assets/img/produtos/jornada/'
URL = 'https://www.rmnd.com.br/jornada_empreendedor'

DESTAQUES = ['Metodologia validada', 'Frameworks exclusivos', 'Livro digital educativo',
             'Prompts inteligentes', 'Robô criador de campanhas', 'e muito mais!']

BENEFICIOS = [
    ('Metodologia validada', 'Um sistema testado e validado em diversos mercados, do varejo aos serviços, garantindo estratégias eficientes e replicáveis.'),
    ('Inteligência humana', 'Você define a estratégia e toma as decisões. A IA entra como um suporte para acelerar o que pode ser automatizado, garantindo mais eficiência sem perder o toque humano.'),
    ('Integração com Inteligência Artificial', 'Acelere a execução com o poder da IA! Use ferramentas como ChatGPT para transformar ideias em conteúdos estratégicos e de alto impacto.'),
    ('Um funil que vende por você', 'Você conta com um funil feito sob medida para o seu negócio, que guia seus clientes da primeira interação até a compra – no ritmo certo e com máxima conversão.'),
]

ETAPAS = ['Desafios', 'Negócio e Marca', 'Públicos', 'Canais', 'Topo de Funil', 'Meio de Funil',
          'Fundo de Funil', 'Trilhas de Conteúdos', 'Plano de Ações']

PROMPT_LAB = ['Menos tentativa e erro, mais conversões estratégicas.',
              'Execuções rápidas e personalizadas com diferentes IAs.',
              'Criações alinhadas à jornada de vendas e objetivos da sua marca (ou da marca de cada um dos seus clientes).']

PAC = ['Construa campanhas automáticas sem travar na execução.',
       'Refine sua comunicação para impactar o público certo.',
       'Tome decisões estratégicas com mais clareza e precisão.']

# (ícone, destaque, resto da frase)
COM_O_MAPA = [
    ('lapis', 'Troca o improviso por um método estratégico', ', com etapas claras, previsíveis e bem pensadas.'),
    ('alvo', 'Cria funis de vendas otimizados', ' que guiam seu público até a compra nos canais ideais.'),
    ('seta', 'Acessa um banco de prompts', ' de mapeamento estratégico, análise de resultados, planejamento e criação de conteúdos.'),
    ('robo', 'Conta com o 3PAC™:', ' seu bot criativo para gerar campanhas personalizadas e acelerar seus resultados.'),
]

INCLUSO = [
    ('9 frameworks exclusivos', 'Ferramentas práticas para analisar sua marca, públicos e canais, diferentes níveis do funil, trilhas de conteúdo e plano de ação.'),
    ('Livro digital educativo', 'Um guia direto ao ponto que transforma teoria em ação, com embasamento e técnica.'),
    ('Tutoriais em vídeo', 'Aplicação prática com passo a passo em vídeo, para que nada fique no papel.'),
    ('Versão digital', 'Matrizes digitalizadas para fácil construção on-line com todo o seu time e cliente (via miro.com).'),
    ('Prompts inteligentes', '+ de 30 prompts para mapeamento estratégico e construção criativa em conjunto com IAs.'),
    ('3PAC', 'Robô consultivo que funciona como um mentor digital para guiar sua estratégia de marketing e vendas 24/7.'),
    ('Área de membros', 'Espaço exclusivo para clientes do mapa acompanharem as atualizações, conteúdos e interagirem entre si para potencializar resultados.'),
    ('Bônus especial', 'Template exclusivo no Notion para organizar tudo com máxima eficiência.'),
]

CHECKLIST = ['9 frameworks exclusivos', 'eBook educativo', 'Tutoriais em vídeo', '+30 prompts para IA',
             'Acesso ao 3PAC™: bot consultivo 24/7', 'Bônus: gestor de tarefas no Notion',
             'Investimento único, sem mensalidade', '1 ano de acesso à área de membros']

DEPOIMENTOS = [
    'A melhor parte é que ele me deu um processo claro e estruturado, mas também mostrou como usar IA para acelerar o que pode ser otimizado.',
    'Tirem as crianças da sala: puta que pariu, que material rico esse!',
    'O material de vocês abriu nossa cabeça para olhar o todo. Isso já era algo que estávamos buscando. Agora ficou super fácil!',
    'Cada insight, cada framework… tudo fez sentido e se encaixou de forma estratégica no meu negócio. Hoje eu posso dizer que sei como vender ativamente o meu produto.',
    'O Mapa tem uma proposta de valor bem maneira! De acordo com aquilo que eu entendo também que seja impactante para o futuro desse mercado.',
    'Ótimo. Parabéns. Vender algo relevante onde todos ganham. Além do produto ser isso, ele ensina a fazer isso.',
    'Ainda estamos em processo de absorção, mas já de antemão: é MUITO bom o material. Parabéns para a equipe!',
    'Bom, eu gosto muito da proposta de vocês. Gosto dos conteúdos práticos e objetivos. Mas essa atualização superou expectativas. 3PAC e banco de prompts elevaram o mapa pra outro nível.',
]

# (pergunta, [parágrafos]; parágrafo que é lista = list de itens)
FAQ = [
    ('O que é o Mapa – Jornada do Cliente?', [
        'É uma ferramenta que transforma confusão em clareza e ideias em vendas. Com matrizes práticas, um eBook educativo e tutoriais em vídeo, o Mapa guia você na criação de funis de vendas estratégicos e personalizados – para quem quer resultados reais, não achismos.']),
    ('Para quem o Mapa é indicado?', [
        'Ele foi desenhado para quem entende que vendas não acontecem por acaso:',
        ['<b>Empreendedores digitais:</b> que buscam funis eficientes para escalar vendas online.',
         '<b>Profissionais de marketing e comunicação:</b> que precisam de estratégias personalizadas e eficazes para encantar clientes.',
         '<b>Pequenas e médias agências:</b> que querem estruturar funis claros e organizados para multiplicar os resultados dos seus projetos.']]),
    ('Preciso ter experiência em vendas ou marketing para usar o Mapa?', [
        'Não mesmo. O Mapa fala a sua língua – sem enrolação. Ele explica tudo de forma prática e passo a passo, para que qualquer pessoa ou equipe consiga aplicar e ver resultados.']),
    ('O que diferencia o Mapa de outros métodos?', [
        'O grande diferencial está no método que vai do estratégico ao operacional e te fornece absolutamente tudo que você precisa pra revolucionar a sua jornada de vendas. Acreditamos na soma de 2 potências:',
        ['<b>Inteligência humana:</b> começa com um processo estratégico baseado em insights do dono do negócio, sócios e colaboradores que conhecem o cliente de perto.',
         '<b>Apoio de inteligência artificial:</b> depois, você pode usar ferramentas como o ChatGPT para transformar tudo o que foi mapeado em campanhas poderosas e alinhadas ao público certo.'],
        'Essa é uma metodologia testada e validada em diferentes mercados, que equilibra visão estratégica com execução prática.']),
    ('O que está incluído no Mapa?', [
        'Ao adquirir o Mapa, você leva:',
        ['9 frameworks exclusivos para planejar cada etapa do funil de vendas (você recebe o material em PDF e na versão digital, que pode ser aplicada diretamente no Miro).',
         'Um eBook educativo que transforma teoria em prática.',
         'Tutoriais em vídeo mostrando como aplicar cada estratégia.',
         'Bônus especial: um template no Notion para organizar e gerir tudo com precisão.',
         '3PAC™: chatbot criativo treinado pelo time REMIND para ser seu copiloto estratégico dia após dia.',
         'Banco de prompts: + de 30 prompts para trabalhar em conjunto com diferentes IAs.',
         'Tudo isso e mais 1 ano de acesso à nossa área de membros.']]),
    ('Preciso de ferramentas pagas para usar o Mapa?', [
        'Não. O Mapa funciona de forma independente, mas pode ser complementado por ferramentas gratuitas, como o ChatGPT, Miro e Notion, por exemplo. As versões premium são opcionais e podem ajudar a aumentar ainda mais sua eficiência.']),
    ('Como posso ter certeza de que o Mapa é para mim?', [
        'Se você quer parar de improvisar e começar a executar estratégias com base em dados e resultados, o Mapa é para você. Seja no planejamento de campanhas, na organização do funil ou na criação de conteúdos, ele entrega o que promete.']),
    ('Qual o investimento no Mapa? Ele tem garantia?', [
        f'O Mapa sai de R$ {PRECO_DE} por R$ {PRECO}, em até 12x no cartão ou com 5% de desconto à vista no Pix, e vem com uma garantia de 7 dias. Isso significa que você pode testar e, se achar que ele não atende às suas expectativas, devolvemos seu dinheiro sem complicações. Simples assim.']),
    ('Posso reutilizar o Mapa em mais de um projeto ou cliente?', [
        'Não só pode, como deve. Você pode aplicá-lo em diferentes negócios, projetos e clientes, ajustando o método às necessidades específicas de cada um. Por exemplo, aqui na REMIND, nós o usamos no processo de imersão estratégica, onboarding de novos clientes, construção e implementação de jornadas de vendas, criação de novas campanhas etc.']),
]

ICONES = {
    'lapis': '<path d="M4 20l1-4L16 5l3 3L8 19z"/><path d="M14 7l3 3"/>',
    'alvo': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6" fill="currentColor"/>',
    'seta': '<path d="M12 20V5M6 11l6-6 6 6"/>',
    'robo': '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V4M9.5 13v1M14.5 13v1M2.5 12.5v3M21.5 12.5v3"/>',
}
CHECK = '<svg class="jz-check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def cta(texto, cls='', extra=''):
    return (f'<a class="jz-btn {cls}" href="{CHECKOUT}" target="_blank" rel="noopener" data-cta{extra}>'
            f'{e(texto)}<span class="jz-btn__arrow" aria-hidden="true">→</span></a>')


def logo(cls=''):
    """Selo "Jornada do Cliente · ZERO à VENDA" refeito em HTML (nítido em qualquer tela)."""
    return f'''<div class="jz-logo {cls}" role="img" aria-label="Jornada do Cliente: do Zero à Venda">
          <span class="jz-logo__top">Jornada do Cliente</span>
          <span class="jz-logo__row"><span class="jz-logo__box">ZE<br>RO</span><span class="jz-logo__a">à</span><span class="jz-logo__box jz-logo__box--dash">VEN<br>DA</span></span>
        </div>'''


def section_head(kicker, titulo, cls=''):
    return f'''<header class="jz-head {cls}">
          <p class="jz-kicker">{kicker}</p>
          <h2 class="jz-title">{titulo}</h2>
        </header>'''


def bullets(items):
    return '<ul class="jz-list">' + ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in items) + '</ul>'


def faq_body(parts):
    out = []
    for p in parts:
        if isinstance(p, list): out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in p) + '</ul>')
        else: out.append(f'<p>{e(p)}</p>')
    return ''.join(out)


def main():
    destaques = ''.join(f'<li>{e(d)}</li>' for d in DESTAQUES)
    beneficios = '\n'.join(f'''          <article class="jz-ben reveal">
            <img src="{IMG}beneficio-{i}.webp" alt="" width="386" height="474" loading="lazy">
            <h3>{e(t)}</h3>
            <p>{e(d)}</p>
          </article>''' for i, (t, d) in enumerate(BENEFICIOS, 1))
    etapas = ''.join(f'<li><span>{i}.</span> {e(t)}</li>' for i, t in enumerate(ETAPAS, 1))
    com_mapa = '\n'.join(f'''          <article class="jz-you reveal">
            <svg viewBox="0 0 24 24" aria-hidden="true">{ICONES[ic]}</svg>
            <p><b>{e(b)}</b>{e(r)}</p>
          </article>''' for ic, b, r in COM_O_MAPA)
    incluso = '\n'.join(f'''          <article class="jz-inc reveal">
            <img src="{IMG}incluso-{i}.webp" alt="" width="500" height="500" loading="lazy">
            <div><h3>{e(t)}</h3><p>{e(d)}</p></div>
          </article>''' for i, (t, d) in enumerate(INCLUSO, 1))
    checklist = ''.join(f'<li>{CHECK}<span>{e(t)}</span></li>' for t in CHECKLIST)
    depo = '\n'.join(f'''          <figure class="jz-quote reveal">
            <blockquote><p>{e(q)}</p></blockquote>
            <figcaption>Cliente do Mapa</figcaption>
          </figure>''' for q in DEPOIMENTOS[1:])
    faq = '\n'.join(f'''          <details class="jz-faq__item">
            <summary><span class="jz-faq__n">{i:02d}</span><span class="jz-faq__q">{e(q)}</span><span class="jz-faq__icon" aria-hidden="true"></span></summary>
            <div class="jz-faq__a">{faq_body(a)}</div>
          </details>''' for i, (q, a) in enumerate(FAQ, 1))

    def txt(parts):
        return ' '.join(' '.join(x for x in p) if isinstance(p, list) else p for p in parts)
    import re
    strip = lambda s: re.sub(r'<[^>]+>', '', s)
    ld = [
        {'@context': 'https://schema.org', '@type': 'Product', 'name': 'Mapa Jornada do Cliente: do Zero à Venda',
         'brand': {'@type': 'Brand', 'name': 'REMIND®'}, 'image': URL.rsplit('/', 1)[0] + '/assets/img/produtos/jornada/og.jpg',
         'description': 'Metodologia, frameworks, eBook, tutoriais, prompts e o robô 3PAC™ para criar funis de vendas que convertem.',
         'offers': {'@type': 'Offer', 'price': PRECO, 'priceCurrency': 'BRL', 'url': URL, 'availability': 'https://schema.org/InStock'}},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(txt(a))}} for q, a in FAQ]},
    ]
    ld_html = '\n'.join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)

    head = f'''  <title>Mapa Jornada do Cliente: do Zero à Venda | REMIND®</title>
  <meta name="description" content="Metodologia pra criar funis de vendas que convertem: 9 frameworks, eBook, vídeos, +30 prompts e o robô 3PAC™. R$ 197, com 7 dias de garantia.">
  <link rel="canonical" href="{URL}">
  <link rel="icon" href="../favicon.ico">
  <meta name="theme-color" content="#000000">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="REMIND®">
  <meta property="og:title" content="Mapa Jornada do Cliente: do Zero à Venda | REMIND®">
  <meta property="og:description" content="Mapeie sua estratégia. Crie campanhas automáticas. Venda mais e melhor.">
  <meta property="og:url" content="{URL}">
  <meta property="og:image" content="https://www.rmnd.com.br/assets/img/produtos/jornada/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
{ld_html}

'''

    main_html = f'''  <main class="jz">
    <!-- 1. HERO: promessa + CTA acima da dobra -->
    <section class="jz-hero" aria-labelledby="jz-h1">
      <div class="container jz-hero__grid">
        <div class="jz-hero__text">
          <p class="jz-badge">Do zero à venda</p>
          <h1 id="jz-h1" class="jz-hero__title">A metodologia definitiva para criar <em>funis de vendas</em> que convertem</h1>
          <p class="jz-hero__sub">Mapeie sua estratégia.<br>Crie campanhas automáticas.<br>Venda mais e melhor.</p>
          <div class="jz-hero__actions" id="jz-hero-cta">
            {cta('Transforme suas vendas agora')}
            <a class="link-line jz-hero__more" href="#incluso"><span>Ver o que está incluso</span></a>
          </div>
          <ul class="jz-trust" aria-label="Condições">
            <li>{CHECK}Garantia de 7 dias</li><li>{CHECK}Em até 12x no cartão</li><li>{CHECK}1 ano de acesso</li>
          </ul>
        </div>
        <div class="jz-hero__media">
          <img src="{IMG}produto.webp" alt="Materiais do mapa: frameworks, prompts inteligentes e o robô criador de campanhas 3PAC" width="770" height="783" fetchpriority="high">
        </div>
      </div>
      <div class="jz-strip" aria-label="Destaques">
        <ul class="jz-strip__track">{destaques}</ul>
        <ul class="jz-strip__track" aria-hidden="true">{destaques}</ul>
      </div>
    </section>

    <!-- 2. PROVA SOCIAL logo no início -->
    <section class="jz-proof container" aria-label="Depoimento">
      <figure class="reveal">
        <blockquote><p>“{e(DEPOIMENTOS[0])}”</p></blockquote>
        <figcaption>Cliente do Mapa</figcaption>
      </figure>
    </section>

    <!-- 3. O QUE É -->
    <section class="jz-intro container" aria-label="O que é o Mapa">
      {logo('reveal')}
      <p class="jz-intro__text reveal">O mapa <b>Jornada do Cliente: do Zero à Venda</b> é um conjunto de ferramentas essenciais para estruturar funis de vendas estratégicos e criar conteúdos personalizados e otimizados para conversão.</p>
      {cta('Garanta seu mapa e aumente suas vendas', 'jz-btn--ghost')}
    </section>

    <!-- 4. BENEFÍCIOS -->
    <section class="jz-section jz-section--curtain" id="beneficios">
      <div class="container">
        {section_head('Benefícios', 'Por que o Mapa funciona?')}
        <div class="jz-bens">
{beneficios}
        </div>
        <p class="jz-center">{cta('Adquira o mapa e veja como é simples', 'jz-btn--ghost')}</p>
      </div>
    </section>

    <!-- 5. MÉTODO -->
    <section class="jz-section container jz-gps">
      <div class="jz-gps__text reveal">
        <p class="jz-kicker">O método</p>
        <h2 class="jz-title">É como ter um <em>GPS estratégico</em> que te guia na construção da jornada de vendas ideal.</h2>
        <p class="jz-p">Método testado por especialistas e validado em múltiplos mercados – do varejo aos serviços – para garantir estratégias eficientes e escaláveis.</p>
        {cta('Eu quero', 'jz-btn--ghost')}
      </div>
      <div class="jz-steps reveal" aria-label="As 9 etapas do mapa">
        <ol>{etapas}</ol>
        <p class="jz-steps__boost"><span aria-hidden="true">★</span> AI Boost</p>
      </div>
    </section>

    <!-- 6. PROMPT LAB -->
    <section class="jz-section container jz-feature">
      <div class="jz-feature__media reveal"><img src="{IMG}prompt-lab.webp" alt="The Prompt Lab aberto em um notebook" width="900" height="700" loading="lazy"></div>
      <div class="jz-feature__text reveal">
        <p class="jz-kicker">The Prompt Lab™ | REMIND®</p>
        <h2 class="jz-title">O banco de prompts que acelera o mapeamento, a criação e a execução de campanhas completas.</h2>
        {bullets(PROMPT_LAB)}
        {cta('Aplique ainda hoje', 'jz-btn--ghost')}
      </div>
    </section>

    <!-- 7. ROBÔ 3PAC -->
    <section class="jz-section container jz-feature jz-feature--rev">
      <div class="jz-feature__media reveal"><img src="{IMG}incluso-6.webp" alt="Robô 3PAC, o mascote da REMIND" width="500" height="500" loading="lazy"></div>
      <div class="jz-feature__text reveal">
        <p class="jz-kicker">Robô 3PAC™ | REMIND®</p>
        <h2 class="jz-title">Seu copiloto estratégico para criar campanhas que vendem.</h2>
        {bullets(PAC)}
        {cta('Ative agora seu copiloto estratégico', 'jz-btn--ghost')}
      </div>
    </section>

    <!-- 8. TRANSFORMAÇÃO -->
    <section class="jz-section container">
      {section_head('Resultado', 'Com o mapa você:')}
      <div class="jz-yous">
{com_mapa}
      </div>
    </section>

    <!-- 9. O QUE ESTÁ INCLUSO -->
    <section class="jz-section container" id="incluso">
      {section_head('Ferramentas', 'O que está incluso?')}
      <div class="jz-incs">
{incluso}
      </div>
    </section>

    <!-- 10. OFERTA: ancoragem de preço + garantia -->
    <section class="jz-section container jz-offer-wrap" id="oferta" aria-labelledby="jz-offer-title">
      <div class="jz-offer reveal">
        <div class="jz-offer__list">
          <p class="jz-kicker">Investimento</p>
          <h2 class="jz-title" id="jz-offer-title">Tudo o que você precisa para vender com método</h2>
          <ul class="jz-list jz-list--offer">{checklist}</ul>
        </div>
        <div class="jz-offer__price">
          <p class="jz-offer__tag">Últimos dias!</p>
          <p class="jz-offer__from">De <s>R$ {PRECO_DE}</s> por apenas</p>
          <p class="jz-offer__value"><span class="jz-offer__cur">R$</span>{PRECO}</p>
          <p class="jz-offer__terms">Em até 12x no cartão<br>ou 5% de desconto à vista no PIX</p>
          {cta('Garanta agora', 'jz-btn--light jz-btn--block')}
          <p class="jz-offer__pay">Débito · Crédito · PIX · Boleto</p>
          <div class="jz-guarantee">
            <span class="jz-guarantee__seal" aria-hidden="true">7<small>dias</small></span>
            <p><b>Garantia de 7 dias.</b> Se o Mapa não atender às suas expectativas, devolvemos seu dinheiro sem complicações.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 11. DEPOIMENTOS -->
    <section class="jz-section container">
      {section_head('Depoimentos', 'O que os clientes estão dizendo?')}
      <div class="jz-quotes">
{depo}
      </div>
    </section>

    <!-- 12. FAQ: quebra de objeções -->
    <section class="jz-section container jz-faq" id="faq">
      {section_head('FAQ', 'Dúvidas frequentes')}
      <div class="jz-faq__list">
{faq}
      </div>
    </section>

    <!-- 13. CTA FINAL -->
    <section class="jz-final jz-section--curtain">
      <div class="container">
        {logo('jz-logo--sm')}
        <h2 class="jz-final__title">Troque o improviso por um método que vende.</h2>
        <p class="jz-final__price">De <s>R$ {PRECO_DE}</s> por <b>R$ {PRECO}</b> · garantia de 7 dias</p>
        {cta('Quero o meu mapa')}
        <p class="jz-final__zap">Ficou com alguma dúvida? <a href="{WHATSAPP}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-whatsapp"/></svg>Vem de zap</a></p>
      </div>
    </section>

    <!-- barra de compra fixa (aparece depois do hero, some na oferta) -->
    <div class="jz-bar" aria-hidden="true">
      <div class="jz-bar__price"><s>R$ {PRECO_DE}</s> <b>R$ {PRECO}</b><span>em até 12x</span></div>
      <a class="jz-btn jz-btn--sm" href="{CHECKOUT}" target="_blank" rel="noopener" tabindex="-1" data-cta>Garantir agora</a>
    </div>
  </main>'''

    tpl = (ROOT / 'tools/biblioteca.template.html').read_text(encoding='utf-8')
    out = tpl.replace(tpl[tpl.index('  <title>'):tpl.index('  <link rel="preload"')], head)
    out = out.replace('<link rel="stylesheet" href="../assets/css/style.css">',
                      '<link rel="stylesheet" href="../assets/css/style.css">\n  <link rel="stylesheet" href="../assets/css/jornada.css">')
    out = out.replace(out[out.index('  <main class="library-page">'):out.index('  </main>') + len('  </main>')], main_html)
    out = out.replace('<a href="#projetos">projetos</a>', '<a href="../biblioteca/#projetos">projetos</a>')
    out = out.replace('<a href="./" aria-current="page">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<a href="./">biblioteca</a>', '<a href="../biblioteca/">biblioteca</a>')
    out = out.replace('<body class="page-inner">', '<body class="page-inner page-jornada">')
    out = out.replace('<script src="../assets/js/main.js" defer></script>',
                      '<script src="../assets/js/main.js" defer></script>\n  <script src="../assets/js/jornada.js" defer></script>')
    dest = ROOT / 'jornada_empreendedor/index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    __import__('site_perf').otimizar_pagina(dest)   # CSS inline, imagens responsivas, alts etc.
    print('jornada_empreendedor/index.html')


if __name__ == '__main__':
    # jornada_empreendedor/ agora redireciona pra LP nova do Mapa (tools/build-redirects.py).
    # Este arquivo continua como fonte do FAQ usado por tools/build-lp-mapa.py.
    print('jornada_empreendedor/ redireciona pra lp-mapa/: rode tools/build-redirects.py (main() não é mais usado)')
