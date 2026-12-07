"""Gera a LP do HUB de Gestão (template Notion) no template de landing page (lp-hub/index.html).

    python3 tools/build-lp-hub.py

Textos extraídos da LP atual (rmnd.com.br/HUBGESTAO), encaixados nas sessões do template
(tools/lp_template.py). A página atual não tem depoimentos nem garantia, então essas partes ficam de fora.
Imagens ainda são marcações. Enquanto não substitui a página oficial, fica fora do Google (INDEXAR = False).
"""
from lp_template import gerar

DESTINO = 'lp-hub/index.html'
CHECKOUT = 'https://seguro.rmnd.com.br/r/TH4GZS2VAN'
WHATSAPP = ('https://wa.me/5511944439673?text=Ol%C3%A1,%20gostaria%20de%20saber%20mais%20sobre%20o%20'
            'HUB%20de%20Gest%C3%A3o')
PRECO = '97'
PARCELAS = 'em até 3x sem juros'
GARANTIA = None   # a página atual não fala de garantia
BOTAO = 'Quero o HUB'
TITLE = 'HUB de Gestão: template Notion pra organizar time e clientes | REMIND®'
DESCRIPTION = ('Template 100% editável no Notion, criado pela REMIND®, pra organizar gestão interna, operação e '
               'uma página exclusiva pro seu cliente acompanhar o projeto.')

# SESSÃO 1 - HERO
TAG = 'Template Notion · HUB de Gestão'
TITULO = 'HUB de Gestão: uma ferramenta que vai te ajudar a <em>organizar toda a sua vida</em>'
SUBTITULO = 'E a vida do cliente também. Um template no Notion, 100% editável, criado pela REMIND®.'
FEATURES = ['Template no Notion', '100% editável', '1 ano de acesso às atualizações', 'Conteúdo guia']

# SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR
ARGUMENTOS = [
    ('Como funciona?', [
        'Esse template foi criado para organizar todas as informações em um único lugar, levando maior agilidade aos '
        'profissionais e confiança aos clientes, que ficam por dentro de tudo que está acontecendo.',
        'Aqui, você consegue criar estratégias, planejar campanhas, enviar contratos, documentos, boletos e notas fiscais, '
        'anotar ideias, coletar referências, visualizar arquivos, atualizar cronogramas, validar projetos, compartilhar '
        'status e próximos passos.']),
    ('Quais os benefícios para o meu time?', [
        'Redução de links e documentos externos, centralização de informações, ganho de tempo e agilidade no dia a dia, '
        'redução de falhas de comunicação com o cliente e entre a equipe, e mais organização.']),
    ('Quais os benefícios para o meu cliente?', [
        'Todos os benefícios acima, mais confiança no trabalho em desenvolvimento, visualização clara do status do '
        'projeto, autonomia de acompanhamento em tempo real (24/7), uma experiência mais amigável e próxima da rotina '
        'de criação e valor agregado pro seu cliente.']),
]

# SESSÃO 3 - O PRODUTO
PRODUTO_TITULO = 'Um modelo 100% editável'
PRODUTO_TEXTO = ('Uma ferramenta de trabalho: um template criado pela REMIND® na plataforma Notion, pra gestão, '
                 'organização, comunicação e relacionamento. Você edita de acordo com a sua necessidade e com a sua '
                 'identidade verbal e visual. Não é um curso nem uma oferta de serviço.')

# SESSÃO 4 - EM NÚMEROS
NUMEROS_TITULO = 'O HUB em números'
NUMEROS = [
    ('03', 'Frentes organizadas: gestão interna, operação e página exclusiva pro cliente.'),
    ('100%', 'Editável, de acordo com a sua necessidade e identidade.'),
    ('24/7', 'Acompanhamento do projeto pelo cliente, em tempo real.'),
    ('01', 'Ano de acesso às atualizações do template e à área de membros.'),
]

# SESSÃO 5 - O QUE ESTÁ INCLUSO
RECEBE_TITULO = 'O que está incluso?'
ITENS = [
    ('Gestão interna',
     'Financeiro, brand assets, comercial, cadastro de clientes, parceiros e colaboradores, produtos e serviços, '
     'tabela de preços e gestão de equipe.'),
    ('Operação',
     'To-do board, modelo de briefing, plano editorial (social, blog e e-mail), ideias, referências e roadmap com o '
     'cronograma de entregas.'),
    ('Página exclusiva para clientes',
     'Job board, foto de capa e perfil, descrição do cliente, links úteis, informações do projeto, pontos de contato, '
     'progresso, roadmap, brand assets, documentos e comentários, pra fugir da rotina caótica de aprovação via WhatsApp.'),
    ('E mais',
     'Links rápidos pra organizar seus acessos em um único lugar, conteúdos da REMIND® organizados direto na '
     'ferramenta, conteúdo guia e dicas práticas de gestão.'),
]

# SESSÃO 6 - OFERTA
OFERTA_TITULO = 'Organize de vez a sua rotina'
OFERTA = ['Template HUB de Gestão no Notion', '100% editável', 'Conteúdo guia e dicas práticas de gestão',
          '1 ano de acesso às atualizações e à área de membros']

# SESSÃO 7 - DEPOIMENTOS: a página atual não tem
DEPOIMENTOS = []

# SESSÃO 8 - QUEM ESTÁ POR TRÁS (bios exatas da página atual)
AUTORES = [
    ('Quem está por trás · Co-founder REMIND®', 'Victória Monteiro', [
        'Mercadóloga especialista em Brand Experience, lidera estratégias de experiência de marca e negócio na REMIND®. '
        'Já atuou ao lado de grandes marcas para a implementação e venda de soluções tecnológicas, criação de estratégias '
        'de comunicação e posicionamento digital. Com RD Station, Microsoft, Magalu, Banco BMG, EMS, Aché e startups ao redor do mundo.',
        'Fundou a RMND com o objetivo de criar experiências incríveis entre marcas e clientes.']),
    ('Quem está por trás · Co-founder REMIND®', 'Danilo Couto', [
        'Diretor de Criação e especialista em Brand Experience, possui ampla experiência em UX, UI e design de processos '
        'estratégicos. Formado em design de games, atuou em grandes agências de publicidade de São Paulo, diretamente na '
        'criação e implementação de soluções criativas para diversas marcas do Brasil e do mundo.',
        'Fundou a RMND com o objetivo de desenvolver experiências facilitadoras, efetivas e incríveis entre marcas e clientes.']),
    ('Quem está por trás · Growth Hacker', 'Diego Reps', [
        'Estrategista Digital especialista em Growth Hacking, aplica o método científico dentro de operações de Marketing '
        'e Vendas. Publicitário com experiência em diferentes áreas, atua diretamente na busca por alavancas e gargalos '
        'táticos/operacionais nas empresas, planejando e aplicando métodos de experimentação para melhoria constante.',
        'Se juntou a RMND com o objetivo de somar conhecimento e desenvolver sua paixão que é ensinar.']),
]

# SESSÃO 9 - FAQ (texto exato da página atual)
FAQ = [
    ('Terei acesso vitalício?',
     'Ao template, sim. Afinal: você copia e cola ele direto em sua conta do Notion. Aos conteúdos disponibilizados em '
     'nossa área de membros e atualizações do template, você terá acesso por 1 ano a partir da compra.'),
    ('Quanto custa?',
     'R$ 97, em até 3x sem juros. O pagamento é único e te dá acesso por um ano. A partir desse 1 ano, você poderá renová-lo se quiser '
     '(com um desconto exclusivo para clientes, é claro).'),
    ('A plataforma é paga?',
     'O Notion é uma plataforma que funciona muito bem na versão gratuita. Todas as funcionalidades disponibilizadas no '
     'template são pensadas para a versão free. Existe também a versão paga a partir de $4 dólares por mês.'),
    ('O que eu preciso saber antes de comprar?',
     'Essa é uma ferramenta de trabalho que visa te ajudar a organizar sua rotina interna com o time e externa com o '
     'cliente. Atenção: este não é um curso. O conteúdo disponibilizado é uma dashboard de gestão e organização criada no Notion.'),
    ('Sou iniciante, esse produto é pra mim?',
     'Sim, temos inúmeras funcionalidades, mas você escolhe quais delas quer usar de acordo com a sua necessidade e '
     'demanda no dia a dia. Tudo foi criado de forma editável e cada funcionalidade possui um direcionamento de uso e aplicação.'),
    ('Sou avançado no Notion, esse produto é pra mim?',
     'Se você ainda sente falta de organizar tudo em um único lugar, com uma experiência fácil e amigável para você, '
     'seu time ou seus clientes, sim, esse produto é perfeito para você.'),
    ('Para quem é indicado?',
     'Para pequenas e médias agências, profissionais autônomos, social media, empreendedores, gestores de mídia paga e '
     'também para pessoas que querem organização e agilidade no dia a dia profissional.'),
]

# SESSÃO 10 - SOBRE (fechamento)
FINAL_TITULO = 'Mude hoje mesmo a forma como você trabalha'
FINAL_TEXTO = ('E como atende os seus clientes. Com o HUB de Gestão da REMIND® você terá a base que precisa para '
               'organizar de vez a sua vida.')


if __name__ == '__main__':
    gerar(globals())
