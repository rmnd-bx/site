"""Gera a nova LP do Guia Estratégia de Vendas (gratuito) no template de landing page (lp-guia/index.html).

    python3 tools/build-lp-guia.py

Textos extraídos da LP atual (rmnd.com.br/guia_geral), encaixados nas sessões do template
(tools/lp_template.py). Produto gratuito: sem preço, sem garantia e sem depoimentos (a página atual não tem).
Imagens ainda são marcações. Enquanto não substitui a página oficial, fica fora do Google (INDEXAR = False).
"""
from lp_template import gerar

DESTINO = 'lp-guia/index.html'
CHECKOUT = 'https://rmnd.memberkit.com.br/invites/xEKe8b/join'  # cadastro na área de membros (acesso ao guia)
WHATSAPP = ('https://wa.me/5511944439673?text=Ol%C3%A1,%20gostaria%20de%20saber%20mais%20sobre%20o%20'
            'Guia%20Estrat%C3%A9gia%20de%20Vendas')
GRATIS = True
PRECO = '0'
PARCELAS = '1 ano de acesso'
GARANTIA = None
BOTAO = 'Quero o guia'
TITLE = 'Guia Estratégia de Vendas: converta com clareza e método | REMIND®'
DESCRIPTION = ('Guia gratuito da REMIND® sobre funil de vendas: níveis de interesse do cliente, etapas do funil '
               'e exemplos práticos pra converter com clareza e método.')

# SESSÃO 1 - HERO
TAG = 'Guia de vendas · Estratégia de Vendas'
TITULO = 'Aumente a eficácia da sua estratégia de vendas com um <em>funil personalizado</em> que encanta e converte clientes'
SUBTITULO = 'O guia "Estratégia de vendas" é grátis, prático e funcional.'
FEATURES = ['1 guia sobre funil de vendas', '100% gratuito', '1 ano de acesso', 'Fácil de aplicar']

# SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR
ARGUMENTOS = [
    ('Você sabia que apenas 3% de seus clientes estão prontos para comprar agora?',
     'E quanto aos outros 97%, o que você tem feito?'),
    ('É exatamente nisso que o nosso guia trabalha',
     'Em como se conectar, engajar e converter seus leads em cada etapa do funil de vendas, desde o primeiro contato '
     'entre potenciais clientes e a sua marca até o fechamento da venda.'),
    ('Além de tudo, o guia é fácil de aplicar', [
        'Sabe aquela pessoa que sempre interage nas redes sociais, mas nunca dá o próximo passo? Com o mapeamento claro do '
        'topo do funil, você saberá exatamente o que fazer para que ele chegue à decisão de compra.',
        'Tá afim de converter aqueles leads que ficaram parados no meio do funil por falta de uma comunicação mais '
        'direcionada e funcional? Com este guia, você saberá exatamente o que fazer para impulsioná-lo estrategicamente '
        'para o fundo do funil.',
        'Imagine um cliente potencial que já abriu seu e-mail três vezes, mas ainda não clicou no botão de compra. Com as '
        'estratégias certas, você poderá transformar essa hesitação em ação e finalmente gerar a conversão que tanto deseja.']),
]

# SESSÃO 3 - O PRODUTO
PRODUTO_TITULO = 'O guia "Estratégia de vendas" é grátis, prático e funcional'
PRODUTO_TEXTO = ('Com o guia você tem acesso a implementações práticas e diretas, baseadas em metodologias validadas '
                 'pelo mercado e testes reais.')

# SESSÃO 4 - EM NÚMEROS
NUMEROS_TITULO = 'O guia em números'
NUMEROS = [
    ('3%', 'Dos seus clientes estão prontos pra comprar agora.'),
    ('97%', 'Ainda pedem outra conversa: é com eles que o guia trabalha.'),
    ('100%', 'Gratuito, do download à aplicação.'),
    ('01', 'Ano de acesso ao guia.'),
]

# SESSÃO 5 - O QUE VOCÊ RECEBE (o que você vai aprender + benefícios)
RECEBE_TITULO = 'O que você irá aprender'
ITENS = [
    ('Níveis de interesse do cliente', 'Descubra como identificar e nutrir leads em diferentes níveis de consciência e interesse.'),
    ('Etapas do funil de vendas', 'Compreenda cada fase do funil de vendas e como abordar seus clientes em cada uma delas.'),
    ('Exemplos práticos', 'Veja como empresas de diversos setores implementam jornadas de sucesso.'),
    ('Estratégias personalizadas', 'Descubra como aplicar uma jornada de vendas eficiente e estratégica, alinhada ao seu funil de vendas ideal.'),
    ('Comunicação 100% personalizada', 'Direcione seus esforços de marketing e comunicação para itens que realmente importam na hora da venda - de acordo com o que o seu público quer e com o que a sua marca entrega.'),
    ('Aumento de conversão', 'Transforme potenciais clientes em compradores leais, guiando-os desde o primeiro contato até a decisão de compra de forma estratégica.'),
]

# SESSÃO 6 - OFERTA (acesso gratuito)
OFERTA_TITULO = 'Acesse agora'
OFERTA = ['1 Guia sobre funil de vendas', '100% gratuito', '1 ano de acesso']
ENTREGA = 'Após preencher o formulário, você receberá um link de acesso diretamente no seu e-mail.'

# SESSÃO 7 - DEPOIMENTOS: a página atual não tem
DEPOIMENTOS = []

# SESSÃO 8 - CRIADORES
AUTORES = [
    ('Criadores · Sócia-fundadora', 'Victória Monteiro', [
        'Mercadóloga especialista em Brand Experience, lidera estratégias de experiência de marca e negócio na REMIND. '
        'Já atuou ao lado de grandes marcas para a implementação e venda de soluções tecnológicas, criação de estratégias '
        'de comunicação e posicionamento digital. Como RD Station, Microsoft, Magalu, Banco BMG, EMS, Aché e startups ao redor do mundo.',
        'Fundou a RMND com o objetivo de criar experiências incríveis entre marcas e clientes.']),
    ('Criadores · Sócio-fundador', 'Danilo Couto', [
        'Diretor de Criação e especialista em Brand Experience, possui ampla experiência em UX, UI e design de processos '
        'estratégicos. Formado em design de games, atuou em grandes agências de publicidade de São Paulo, diretamente na '
        'criação e implementação de soluções criativas para diversas marcas do Brasil e do mundo.',
        'Fundou a RMND com o objetivo de desenvolver experiências facilitadoras, efetivas e incríveis entre marcas e clientes.']),
]

# SESSÃO 9 - FAQ (texto exato da página atual)
FAQ = [
    ('O que vou aprender no guia?',
     'Você vai descobrir como mapear e otimizar suas estratégias de vendas com base em comportamentos e exemplos reais.'),
    ('Este material é para mim?',
     'Este material foi criado para empreendedores, agências, "eugências", gerentes de marketing, gestores de tráfego, '
     'vendedores e qualquer pessoa interessada em melhorar suas estratégias de vendas. Então sim! Se você trabalha com '
     'marketing, vendas ou é empreendedor, esse guia irá te ajudar a enxergar novas oportunidades de comunicação e, '
     'consequentemente, de vendas também.'),
    ('O download é gratuito?', 'Sim, o download do guia é 100% gratuito.'),
    ('Como receberei o material?', 'Após preencher o formulário, você receberá um link de acesso diretamente no seu e-mail.'),
    ('Posso aplicar as dicas rapidamente?',
     'Sim! O infográfico foi feito para ser prático e direto ao ponto. Você pode começar a aplicá-lo assim que fizer o download.'),
]

# SESSÃO 10 - SOBRE (fechamento)
FINAL_TITULO = 'Converta com clareza e método'
FINAL_TEXTO = ('Aprenda a se conectar, engajar e converter seus leads em cada etapa do funil de vendas, do primeiro '
               'contato até o fechamento da venda. É grátis.')


if __name__ == '__main__':
    gerar(globals())
