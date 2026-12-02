#!/usr/bin/env python3
"""Monta a prévia "site atual x site novo" para publicar como link do Claude.

Use quando o lead tem um site ruim: o comparador mostra o site atual (print) e o
site novo (navegável) na mesma página. Computador: meio a meio. Celular: um botão troca.

Antes:
  1. Gerar o site novo: python3 _sites-src/modelo-site/gerar_site.py _sites-src/modelo-site/clientes/<slug>.json
  2. Tirar os prints do site atual (página inteira) e salvar como:
       atual-computador.webp  (1280 de largura)
       atual-celular.webp     (390 de largura)
     Como foi feito na Ramos Ribeiro: Apify, ator moonweil/url-screenshot-api, format webp, quality 30,
     fullPage true, delay 6, scrollToLoad true, blockCookieBanners true; para celular width 390 + userAgent
     de iPhone. Se o site tiver rolagem interna (ex.: UENI), customCss:
     "html,body{height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important}".
     Arquivo acima de 256 KB não volta pela ferramenta: baixar a qualidade.

Uso:
  python3 _sites-src/modelo-site/montar_comparador.py <slug> <pasta-dos-prints> <pasta-de-saida> \
      --site-atual https://... --data dd/mm/aaaa --nome-com-artigo "a Ramos Ribeiro Advocacia" \
      --alt "Página atual de ... : o que ela mostra"

Saída (publicar todos os arquivos com publish_files, mantendo os caminhos):
  index.html, atual-computador.webp, atual-celular.webp, novo/... (site novo ajustado para o Claude)
"""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote_plus

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent

CSS_MAPA = """.mapa-link{display:grid;place-items:center;text-align:center;gap:14px;padding:40px 24px;min-height:380px;color:var(--mut)}
.mapa-link b{display:block;font-family:"Cormorant Garamond",serif;font-size:28px;color:var(--tx)}"""


def ajustar_para_claude(f: Path, sub: bool, mapa_href: str, endereco_html: str):
    """O Claude não abre iframes de outros sites nem redireciona a página: troca o mapa por botão,
    desliga o redirecionamento do formulário (fica o botão reserva) e deixa os links com index.html."""
    s = f.read_text(encoding="utf-8")
    s = s.replace("</style>", CSS_MAPA + "\n</style>", 1)
    s = s.replace("<body>", "<body>\n<script>window.SEM_REDIRECT=1</script>", 1)
    if sub:
        s = re.sub(r'href="\.\./#', 'href="../index.html#', s)
        s = s.replace('href="../"', 'href="../index.html"')
        s = re.sub(r'href="\.\./([a-z0-9-]+)/"', r'href="../\1/index.html"', s)
    else:
        s = re.sub(r'href="([a-z0-9-]+)/"', r'href="\1/index.html"', s)
    s = re.sub(r'<iframe title="Mapa:.*?</iframe>',
               f'<a class="mapa-link" href="{mapa_href}" target="_blank" rel="noopener"><span><b>Ver no Google Maps</b>{endereco_html}</span><span class="btn btn-acc">Abrir o mapa</span></a>',
               s, flags=re.S)
    f.write_text(s, encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("slug")
    p.add_argument("prints")
    p.add_argument("saida")
    p.add_argument("--site-atual", required=True)
    p.add_argument("--data", required=True)
    p.add_argument("--nome-com-artigo", required=True)
    p.add_argument("--alt", required=True)
    a = p.parse_args()

    c = json.loads((AQUI / "clientes" / f"{a.slug}.json").read_text(encoding="utf-8"))
    gerado = RAIZ / "sites" / a.slug
    if not gerado.is_dir():
        raise SystemExit("Gere o site antes (gerar_site.py).")
    saida = Path(a.saida).resolve()
    if saida.exists():
        shutil.rmtree(saida)
    shutil.copytree(gerado, saida / "novo")
    for nome in ("atual-computador.webp", "atual-celular.webp"):
        shutil.copy2(Path(a.prints) / nome, saida / nome)

    e = c["endereco"]
    mapa_href = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f'{c["nome"]} {e["rua"]} {e["cidade"]}')
    endereco_html = f'{html.escape(e["rua"])}<br>{html.escape(e["bairro"])}, {html.escape(e["cidade"])} - {e["uf"]}'
    for f in (saida / "novo").rglob("index.html"):
        ajustar_para_claude(f, f.parent != saida / "novo", mapa_href, endereco_html)

    t = (AQUI / "comparador.html").read_text(encoding="utf-8")
    for k, v in {"{{NOME}}": c["nome"], "{{NOME_COM_ARTIGO}}": a.nome_com_artigo, "{{DATA}}": a.data,
                 "{{SITE_ATUAL}}": a.site_atual, "{{ALT_ATUAL}}": a.alt}.items():
        t = t.replace(k, html.escape(v, quote=True))
    (saida / "index.html").write_text(t, encoding="utf-8")
    print("OK:", saida)
    for f in sorted(saida.rglob("*")):
        if f.is_file():
            print("  ", f.relative_to(saida))


if __name__ == "__main__":
    main()
