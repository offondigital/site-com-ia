#!/usr/bin/env python3
"""Gera o site de um cliente a partir do modelo (Inova SEO).

Uso:
  python3 _sites-src/modelo-site/gerar_site.py _sites-src/modelo-site/clientes/ramos-ribeiro.json

Saída: sites/<slug>/index.html (+ fotos copiadas da pasta clientes/fotos/<slug>/).
Endereço publicado: https://inovaseo.com.br/sites/<slug>/

Como fazer o site de um cliente novo:
  1. Copie clientes/ramos-ribeiro.json para clientes/<slug>.json e troque os textos.
  2. Coloque as fotos em clientes/fotos/<slug>/ (ex.: foto-hero.jpg) e aponte no JSON.
  3. Rode este script. Destaque em itálico dourado: escreva *assim* nos títulos.
  4. "publicar_no_google": false deixa o site como demonstração (noindex).
"""
import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent


def destaque(t):
    """*texto* vira <em>texto</em> (o resto é escapado)."""
    return Markup(re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(t or "")))


def destaque_b(t):
    """*texto* vira <b>texto</b> (para os selos do topo)."""
    return Markup(re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(t or "")))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arq = Path(sys.argv[1]).resolve()
    c = json.loads(arq.read_text(encoding="utf-8"))
    slug = c["slug"]
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        sys.exit("slug deve ter só letras minúsculas, números e hífen")

    e = c["endereco"]
    endereco_linha = f'{e["rua"]} - {e["bairro"]}, {e["cidade"]} - {e["uf"]}, {e["cep"]}'
    schema = {
        "@context": "https://schema.org",
        "@type": c.get("tipo_schema", "LocalBusiness"),
        "name": c["nome"],
        "telephone": "+" + c["whatsapp"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": f'{e["rua"]} - {e["bairro"]}',
            "addressLocality": e["cidade"],
            "addressRegion": e["uf"],
            "postalCode": e["cep"],
            "addressCountry": "BR",
        },
        "areaServed": f'{e["cidade"]} - {e["uf"]}',
        "knowsAbout": [a["titulo"] for a in c["areas"]["itens"]],
    }
    if c["horario"].get("24h"):
        schema["openingHoursSpecification"] = {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59",
        }

    av = c.get("avaliacoes", [])
    av_json = json.dumps(av, ensure_ascii=False).replace("</", "<\\/")

    env = Environment(loader=FileSystemLoader(str(AQUI)), autoescape=select_autoescape(["html"]))
    env.filters["destaque"] = destaque
    env.filters["destaque_b"] = destaque_b
    pagina = env.get_template("modelo.html").render(
        c=c,
        css=Markup((AQUI / "estilo.css").read_text(encoding="utf-8")),
        schema=schema,
        endereco_linha=endereco_linha,
        avaliacoes_json=Markup(av_json),
        ano=datetime.date.today().year,
    )

    destino = RAIZ / "sites" / slug
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "index.html").write_text(pagina, encoding="utf-8")
    fotos = AQUI / "clientes" / "fotos" / slug
    if fotos.is_dir():
        for f in fotos.iterdir():
            if f.is_file():
                shutil.copy2(f, destino / f.name)
    print(f"OK: sites/{slug}/index.html")
    print(f"Link: https://inovaseo.com.br/sites/{slug}/")


if __name__ == "__main__":
    main()
