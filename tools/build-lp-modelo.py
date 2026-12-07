"""Gera o MODELO de landing page de vendas (lp-modelo/index.html), duplicado da página do Branding & Vendas.

    python3 tools/build-lp-modelo.py

Cada texto da página explica o que deve entrar ali. Pra criar uma LP nova: copie este script
(ex.: tools/build-meu-produto.py), troque os textos, preço, CHECKOUT e o DESTINO, e rode.
A estrutura da página fica em tools/lp_template.py (campos opcionais listados lá); exemplo real: tools/build-lp-mapa.py.
Visual: assets/css/jornada.css (base) + assets/css/branding-vendas.css (blocos; classes bv-*),
os mesmos da página do Branding & Vendas — ajustes de layout lá valem pras duas.
A página do modelo não é indexada (noindex) e não aparece em nenhum menu.
"""
from lp_template import gerar

DESTINO = 'lp-modelo/index.html'
CHECKOUT = '#oferta'  # link do checkout do produto
WHATSAPP = 'https://wa.me/5511944439673'
PRECO, PARCELAS = '00,00', 'ou 0x de R$ 0,00 sem juros no cartão'
TITLE = 'Modelo de landing page | REMIND®'
BOTAO = 'Botão CTA'

# SESSÃO 1 - HERO
TAG = 'Coloque aqui o nome do produto'
TITULO = 'Título principal: comunica o benefício central de forma direta'
SUBTITULO = 'Subtítulo: complementa o título explicando como a oferta ajuda o visitante.'
FEATURES = ['Feature 1', 'Feature 2', 'Feature 3', 'Feature 4']

# SESSÃO 2 - ARGUMENTAÇÃO E PROPOSTA DE VALOR (título, texto)
ARGUMENTOS = [
    ('Título abordando o problema e a dor do público', 'Texto explicando o problema e a dor do público: o que acontece hoje, o que incomoda e por que isso importa.'),
    ('Título abordando a solução', 'Texto explicando como o produto resolve o problema apresentado acima.'),
]

# SESSÃO 3 - O PRODUTO
PRODUTO_TITULO = 'Título apresentando o produto'
PRODUTO_TEXTO = 'Texto breve explicando o que é o produto.'

# SESSÃO 4 - EM NÚMEROS
NUMEROS_TITULO = 'Título de benefícios'
NUMEROS = [('00', 'Texto explicando o número ou benefício.')] * 4

# SESSÃO 5 - O QUE VOCÊ RECEBE
RECEBE_TITULO = 'Título explicando brevemente o que vem'
ITENS = [('Item do produto', 'Explicação do item.')] * 4
BONUS = ('Item bônus (opcional)', 'Explicação do bônus. Apague este card se o produto não tiver bônus.')

# SESSÃO 6 - OFERTA
OFERTA_TITULO = 'Tudo o que vem com o [nome do produto]'
OFERTA = ['Item incluso 1', 'Item incluso 2', 'Item incluso 3', 'Item incluso 4']

# SESSÃO 7 - DEPOIMENTOS (depoimento, nome)
DEPOIMENTOS = [('Depoimento', 'Nome')] * 6

# SESSÃO 8 - QUEM ESCREVE
AUTOR = 'Nome do autor'
AUTOR_BIO = 'Bio do autor: formação, especialidade e experiências que dão autoridade pra falar do tema.'

# SESSÃO 8 - o rótulo pode mudar com AUTOR_KICKER (ex.: 'Quem criou')

# SESSÃO 9 - FAQ (pergunta, resposta)
FAQ = [(f'Pergunta {i}', f'Resposta {i}') for i in range(1, 6)]

# SESSÃO 10 - SOBRE (fechamento)
FINAL_TITULO = 'Título de benefício'
FINAL_TEXTO = 'Texto de benefício: reforça o principal ganho de quem compra e convida pra ação.'


if __name__ == '__main__':
    gerar(globals())
