"""Gera a nova LP do Mapa "Jornada do Cliente: do Zero à Venda" no template de landing page (lp-mapa/index.html).

    python3 tools/build-lp-mapa.py

Textos extraídos da LP atual (rmnd.com.br/jornada_empreendedor, também em tools/build-jornada.py),
encaixados nas 10 sessões do template (tools/lp_template.py). Imagens ainda são marcações.
Enquanto não substitui a página oficial, fica fora do Google (INDEXAR = False).
"""
from lp_template import gerar

DESTINO = 'lp-mapa/index.html'
CHECKOUT = 'https://seguro.rmnd.com.br/r/81F0PFD609'
WHATSAPP = ('https://wa.me/5511944439673?text=Ol%C3%A1,%20gostaria%20de%20saber%20mais%20sobre%20o%20mapa%20'
            'Jornada%20do%20Cliente:%20do%20Zero%20%C3%A0%20Venda.')
PRECO_DE, PRECO = '367', '197'
PARCELAS = 'em até 12x no cartão ou 5% de desconto à vista no Pix'
BOTAO = 'Quero o mapa'
TITLE = 'Mapa Jornada do Cliente: do Zero à Venda | REMIND®'
DESCRIPTION = ('A metodologia para criar funis de vendas que convertem: 9 frameworks, eBook, tutoriais em vídeo, '
               f'+30 prompts e o robô 3PAC™. De R$ {PRECO_DE} por R$ {PRECO}, com 7 dias de garantia.')

# SESSÃO 1 - HERO
TAG = 'Mapa · Jornada do Cliente: do Zero à Venda'
TITULO = 'A metodologia definitiva para criar <em>funis de vendas</em> que convertem'
SUBTITULO = 'Mapeie sua estratégia, crie campanhas automáticas e venda mais e melhor.'
FEATURES = ['Metodologia validada', '9 frameworks exclusivos', '+30 prompts para IA', 'Robô 3PAC™']

# SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR
ARGUMENTOS = [
    ('Vendas não acontecem por acaso',
     'Sem método, cada campanha começa do zero: o conteúdo sai no improviso, o funil fica sem etapas claras '
     'e fica difícil saber o que está funcionando.'),
    ('Um GPS estratégico pra construir a jornada de vendas ideal',
     'São 9 etapas, dos desafios do negócio ao plano de ações, passando por marca, públicos, canais e cada nível do funil. '
     'Um método testado por especialistas e validado em múltiplos mercados, do varejo aos serviços.'),
]

# SESSÃO 3 - O PRODUTO
PRODUTO_TITULO = 'Inteligência humana na estratégia. IA na execução.'
PRODUTO_TEXTO = ('O mapa Jornada do Cliente: do Zero à Venda é um conjunto de ferramentas pra estruturar funis de vendas '
                 'estratégicos e criar conteúdos personalizados e otimizados pra conversão.')

# SESSÃO 4 - EM NÚMEROS
NUMEROS_TITULO = 'O mapa por dentro'
NUMEROS = [
    ('09', 'Frameworks pra planejar cada etapa, dos desafios do negócio ao plano de ações.'),
    ('30+', 'Prompts pra mapeamento estratégico, análise de resultados, planejamento e criação de conteúdos.'),
    ('24/7', 'De apoio do 3PAC™, o robô consultivo que guia sua estratégia de marketing e vendas.'),
    ('01', 'Ano de acesso à área de membros, com atualizações e conteúdos.'),
]

# SESSÃO 5 - O QUE VOCÊ RECEBE
RECEBE_TITULO = 'Tudo o que vem no mapa'
ITENS = [
    ('9 frameworks exclusivos', 'Ferramentas práticas pra analisar sua marca, públicos e canais, diferentes níveis do funil, trilhas de conteúdo e plano de ação.'),
    ('Livro digital educativo', 'Um guia direto ao ponto que transforma teoria em ação, com embasamento e técnica.'),
    ('Tutoriais em vídeo', 'Aplicação prática com passo a passo em vídeo, pra que nada fique no papel.'),
    ('Versão digital', 'Matrizes digitalizadas pra construir on-line com todo o seu time e cliente (via miro.com).'),
    ('Prompts inteligentes', 'Mais de 30 prompts pra mapeamento estratégico e construção criativa em conjunto com IAs.'),
    ('Robô 3PAC™', 'Robô consultivo que funciona como um mentor digital pra guiar sua estratégia de marketing e vendas 24/7.'),
    ('Área de membros', 'Espaço exclusivo pra acompanhar atualizações e conteúdos e trocar com outros clientes do mapa.'),
]
BONUS = ('Gestor de tarefas no Notion', 'Template exclusivo no Notion pra organizar tudo com eficiência.')

# SESSÃO 6 - OFERTA
OFERTA_TITULO = 'Tudo o que você precisa pra vender com método'
OFERTA = ['9 frameworks exclusivos', 'eBook educativo', 'Tutoriais em vídeo', '+30 prompts para IA',
          'Acesso ao 3PAC™: bot consultivo 24/7', 'Bônus: gestor de tarefas no Notion',
          'Investimento único, sem mensalidade', '1 ano de acesso à área de membros']
GARANTIA = 'Teste o mapa por 7 dias. Se ele não atender às suas expectativas, devolvemos seu dinheiro.'

# SESSÃO 7 - DEPOIMENTOS
DEPOIMENTOS = [(t, 'Cliente do Mapa') for t in [
    'A melhor parte é que ele me deu um processo claro e estruturado, mas também mostrou como usar IA para acelerar o que pode ser otimizado.',
    'O material de vocês abriu nossa cabeça para olhar o todo. Isso já era algo que estávamos buscando. Agora ficou super fácil!',
    'Cada insight, cada framework… tudo fez sentido e se encaixou de forma estratégica no meu negócio. Hoje eu posso dizer que sei como vender ativamente o meu produto.',
    'O Mapa tem uma proposta de valor bem maneira! De acordo com aquilo que eu entendo também que seja impactante para o futuro desse mercado.',
    'Ótimo. Parabéns. Vender algo relevante onde todos ganham. Além do produto ser isso, ele ensina a fazer isso.',
    'Ainda estamos em processo de absorção, mas já de antemão: é MUITO bom o material. Parabéns para a equipe!',
    'Bom, eu gosto muito da proposta de vocês. Gosto dos conteúdos práticos e objetivos. Mas essa atualização superou expectativas. 3PAC e banco de prompts elevaram o mapa pra outro nível.',
    'Tirem as crianças da sala: p#@% que p@&!#, que material rico esse!',
]]

# SESSÃO 8 - QUEM CRIOU
AUTOR_KICKER = 'Quem criou'
AUTOR = 'REMIND® | The BX Agency'
AUTOR_BIO = ['A REMIND® constrói marcas, produtos e experiências que resolvem problemas reais. São mais de 10 anos e 50+ marcas construídas.',
             'O mapa reúne o método que o time usa na imersão estratégica, no onboarding de novos clientes e na construção de jornadas de vendas.']

# SESSÃO 9 - FAQ: texto exato da LP atual, lido de tools/build-jornada.py (uma fonte só)
import importlib.util, pathlib
_spec = importlib.util.spec_from_file_location('jornada', pathlib.Path(__file__).with_name('build-jornada.py'))
_jornada = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_jornada)
FAQ = _jornada.FAQ

# SESSÃO 10 - SOBRE (fechamento) — selo do mapa em HTML (classes jz-logo, de jornada.css)
LOGO_HTML = '''<div class="jz-logo" role="img" aria-label="Jornada do Cliente: do Zero à Venda">
          <span class="jz-logo__top">Jornada do Cliente</span>
          <span class="jz-logo__row"><span class="jz-logo__box">ZE<br>RO</span><span class="jz-logo__a">à</span><span class="jz-logo__box jz-logo__box--dash">VEN<br>DA</span></span>
        </div>'''
FINAL_TITULO = 'Troque o improviso por um método'
FINAL_TEXTO = ('9 frameworks, eBook, tutoriais em vídeo, mais de 30 prompts e o 3PAC™ pra você planejar o funil '
               'e criar campanhas com clareza, do primeiro contato à venda.')


if __name__ == '__main__':
    gerar(globals())
