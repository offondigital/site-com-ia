#!/usr/bin/env python3
"""v1.6: coloca CTAs de WhatsApp nas paginas do site (nao mexe no blog, que e gerado por _blog-src/build.py).

Para cada pagina elegivel:
  1. CTA no hero (acima da primeira dobra): botao de WhatsApp + "Ver planos";
  2. faixa de CTA no meio da pagina (antes da secao do meio, se houver 5 secoes ou mais);
  3. botao flutuante de WhatsApp;
  4. link para /assets/cta.css.
Idempotente: paginas com <!-- cta:v1 --> sao ignoradas. Uso: python3 _sites-src/inserir_ctas.py [--dry]
"""
import glob, html, re, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
TEL = "5545988195137"
MARCA = "<!-- cta:v1 -->"
EXCLUIR = ("_", "propostas", "crm", "auditorias", "assets", "instagram", "privacidade", "previas", "blog", "draanaluizaveiga")
ICONE = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.4 8.6 3.4 15.5c0 2.3.6 4.4 1.7 6.3L3 29l7.4-2c1.8 1 3.8 1.5 5.9 1.5 6.9 0 12.5-5.6 12.5-12.5S22.900 3 16 3zm6.300 17.600c-.3.8-1.600 1.500-2.200 1.600-.6.1-1.300.1-2.100-.1-.5-.2-1.100-.4-1.900-.7-3.300-1.400-5.400-4.700-5.600-4.900-.2-.2-1.300-1.700-1.300-3.200s.8-2.300 1.100-2.600c.3-.3.600-.4.800-.4h.6c.2 0 .5-.1.700.5.3.600.9 2.100 1 2.300.1.1.1.3 0 .5-.1.2-.1.3-.3.500l-.4.500c-.1.200-.3.300-.1.600.2.300.8 1.300 1.700 2.100 1.100 1 2.100 1.300 2.400 1.500.3.1.5.1.6-.1.2-.2.7-.8.9-1.100.2-.3.4-.2.700-.1.3.1 1.800.9 2.100 1 .3.200.5.2.6.400.1.100.1.800-.2 1.500z"/></svg>'


def wa(h1, onde):
    txt = f"Olá! Vim pela página \"{h1}\" ({onde}) e quero saber como a InovaSEO pode ajudar o meu negócio."
    return f"https://wa.me/{TEL}?text={quote(txt)}"


def processa(f, dry):
    t = f.read_text(encoding="utf-8")
    if MARCA in t or "</head>" not in t or "<main" not in t or "/blog/blog.css" in t:
        return None  # paginas geradas por _blog-src/build.py ja saem com os CTAs
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    if not h1:
        return None
    h1t = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip()
    m = re.search(r'<section class="(?:hero(?: hero--video)?|page-hero)"[^>]*>', t)
    if not m:
        return None
    fim = t.find("</section>", m.end())
    # fecha o container do hero: o ultimo </div> antes de </section>
    j = t.rfind("</div>", m.end(), fim)
    if j < 0:
        return None
    # preferencia: logo depois do primeiro paragrafo apos o h1 (acima da dobra, antes dos numeros/estatisticas)
    h1pos = t.find("</h1>", m.end(), fim)
    pfim = t.find("</p>", h1pos, fim) if h1pos > 0 else -1
    if pfim > 0:
        j = pfim + 4
    hero_cta = (f'{MARCA}<div class="cta-hero"><a class="cta-primario" href="{wa(h1t, "topo")}" target="_blank" rel="noopener noreferrer">'
                f'Chamar no WhatsApp</a><a class="cta-secundario" href="/#planos">Ver planos</a>'
                f'<p class="cta-hero-nota">Conte o que você precisa e receba o caminho mais direto para o seu caso.</p></div>')
    t = t[:j] + hero_cta + t[j:]
    # faixa no meio da pagina
    ini_main = t.find("<main")
    secoes = [x.start() for x in re.finditer(r"<section\b", t[ini_main:])]
    if len(secoes) >= 5:
        k = ini_main + secoes[len(secoes) // 2]
        faixa = (f'<aside class="cta-faixa"><div class="container"><div class="cta-faixa-txt"><strong>Quer ver isso funcionando na sua empresa?</strong>'
                 f'<span>Chame no WhatsApp e conte o que você precisa. A gente analisa o seu caso e indica o melhor caminho.</span></div>'
                 f'<a href="{wa(h1t, "meio")}" target="_blank" rel="noopener noreferrer">Falar com a InovaSEO</a></div></aside>')
        t = t[:k] + faixa + t[k:]
    # botao flutuante + css
    flut = (f'<a class="cta-flutuante" href="{wa(h1t, "botao flutuante")}" target="_blank" rel="noopener noreferrer" aria-label="Chamar no WhatsApp">{ICONE}<span>WhatsApp</span></a>')
    t = t.replace("</body>", flut + "</body>", 1)
    t = t.replace("</head>", '<link rel="stylesheet" href="/assets/cta.css?v=1"></head>', 1)
    if not dry:
        f.write_text(t, encoding="utf-8")
    return h1t


def main():
    dry = "--dry" in sys.argv
    feitas = []
    for p in sorted(ROOT.glob("**/index.html")):
        rel = p.relative_to(ROOT).parts
        if rel[0].startswith(EXCLUIR[0]) or rel[0] in EXCLUIR:
            continue
        r = processa(p, dry)
        if r:
            feitas.append("/".join(rel[:-1]) or "(home)")
    print(f"{'simulado' if dry else 'alterado'}: {len(feitas)} páginas")
    for x in feitas:
        print(" ", x)


if __name__ == "__main__":
    main()
