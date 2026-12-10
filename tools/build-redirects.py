"""Páginas de redirecionamento dos endereços do site antigo que mudaram no site novo.

    python3 tools/build-redirects.py

Cada endereço antigo (pasta) ganha um index.html que leva na hora pra página nova (meta refresh + JS),
fora do Google (noindex) e com canonical apontando pro endereço novo. Pra incluir outro, edite REDIRECTS.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://www.rmnd.com.br'

# endereço antigo -> (destino no site novo, nome da página pro texto de apoio)
REDIRECTS = {
    # Produtos despublicada por enquanto (LPs em ajuste): /produtos e /shop levam pra home.
    # Pra republicar: tire as duas linhas abaixo, volte 'shop' pra ('produtos/', 'Produtos'),
    # ligue PUBLICADO em tools/build-produtos.py e devolva o link "produtos" ao menu/rodapé.
    'shop': ('', 'Início'),
    'produtos': ('', 'Início'),
    # LPs fora do ar enquanto são revisadas (LPS_NO_AR em tools/lp_template.py): tudo leva pra home.
    # Pra publicar: volte HUBGESTAO -> lp-hub/, guia_geral -> lp-guia/, jornada_empreendedor -> lp-mapa/
    # e tire as 5 linhas das LPs logo abaixo.
    'HUBGESTAO': ('', 'Início'),
    'guia_geral': ('', 'Início'),
    'jornada_empreendedor': ('', 'Início'),
    'lp-mapa': ('', 'Início'),
    'lp-hub': ('', 'Início'),
    'lp-guia': ('', 'Início'),
    'livrobrandingevendas': ('', 'Início'),
    'lp-modelo': ('', 'Início'),
    'case-bria': ('case-bria-saude/', 'Bria Saúde'),
    'case-nion-network': ('nion/', 'Nion Network'),
    'da-um-alo': ('contato/', 'Contato'),
    'projetos': ('biblioteca/#projetos', 'Projetos'),
}


def pagina(destino, nome):
    url = f'../{destino}'
    pasta = destino.split('#')[0].split('/')[0]
    canon = f'{SITE}/{pasta}/' if pasta else f'{SITE}/'
    hash_js = '' if '#' in destino else ' + location.hash'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{nome} | REMIND®</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{canon}">
  <meta http-equiv="refresh" content="0; url={url}">
  <script>location.replace('{url}'{hash_js});</script>
</head>
<body style="background:#000;color:#fff;font-family:sans-serif">
  <p>Esta página mudou de endereço: <a href="{url}" style="color:#fff">ir para {nome}</a>.</p>
</body>
</html>
'''


if __name__ == '__main__':
    for antigo, (destino, nome) in REDIRECTS.items():
        d = ROOT / antigo
        d.mkdir(exist_ok=True)
        (d / 'index.html').write_text(pagina(destino, nome), encoding='utf-8')
        print(f'{antigo}/ -> {destino}')
