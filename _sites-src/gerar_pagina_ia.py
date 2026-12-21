#!/usr/bin/env python3
"""Gera /automacao-com-ia-para-empresas/index.html a partir do modelo consultoria-de-marketing (head, menu, rodape, estilos).
Depois rode: python3 _sites-src/inserir_ctas.py  (hero, faixa e botao flutuante)  e  python3 _blog-src/build.py"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "automacao-com-ia-para-empresas"
URL = f"https://inovaseo.com.br/{SLUG}/"
TEL = "5545988195137"
TITLE = "Automação com IA para Empresas | InovaSEO"
DESC = "Automação de processos com IA para empresas: atendimento no WhatsApp, orçamento, agenda, cobrança e cadastro de clientes. Primeira consultoria grátis."

t = (ROOT / "consultoria-de-marketing" / "index.html").read_text(encoding="utf-8")

# limpa o que o inserir_ctas.py coloca (ele roda de novo depois nesta pagina)
t = re.sub(r'<link rel="stylesheet" href="/assets/cta\.css[^>]*>', "", t)
t = re.sub(r'<a class="cta-flutuante".*?</a>', "", t, flags=re.S)

# ---- cabecalho
t = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", t, count=1, flags=re.S)
t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', t, count=1)
t = t.replace("https://inovaseo.com.br/consultoria-de-marketing/", URL)
t = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{TITLE}">', t, count=1)
t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{DESC}">', t, count=1)

PROCESSOS = [
 ("💬", "Atendimento no WhatsApp", "Um agente de IA responde as dúvidas que se repetem (preço, horário, como funciona) e chama uma pessoa quando o caso é delicado."),
 ("🗂️", "Cadastro de contatos e CRM", "Quem chega por WhatsApp, formulário ou Instagram vira registro automaticamente, sem ninguém digitar planilha."),
 ("🧾", "Orçamentos", "A IA coleta os dados do cliente, calcula pela sua regra de preço e entrega a proposta. Você revisa o que foge do padrão."),
 ("📅", "Agenda e confirmação", "O cliente escolhe o horário, recebe a confirmação e o lembrete. Menos falta, menos troca de mensagem."),
 ("💳", "Cobrança", "Lembretes enviados no momento certo, em tom educado, para reduzir o atraso e tirar de você o papel de cobrador."),
 ("⭐", "Pedido de avaliação", "Mensagem automática pedindo avaliação no Google logo depois do atendimento, para crescer a sua reputação local."),
 ("📊", "Relatórios", "Vendas, atendimentos e contatos reunidos num resumo legível todo mês, sem montar planilha à mão."),
 ("📝", "Resumo de documentos", "Contratos, atas e planilhas resumidos e organizados em minutos."),
]
SEGMENTOS = [
 ("🩺", "Clínicas e consultórios", "Confirmação e lembrete de consulta, remarcação e respostas sobre horários e convênios. Sem triagem clínica: a IA organiza, quem decide é o profissional."),
 ("🛍️", "Lojas e varejo", "Resposta sobre produto, preço e disponibilidade a partir do seu catálogo, e aviso para o cliente que ficou de voltar."),
 ("📑", "Contabilidade e escritórios", "Coleta de documentos do cliente, lembrete de vencimentos e resposta às dúvidas mais comuns da rotina."),
 ("🍽️", "Restaurantes e delivery", "Cardápio, horário e pedido no WhatsApp com confirmação, e registro de cada pedido sem anotar à mão."),
 ("🏠", "Imobiliárias e construtoras", "Qualificação de quem tem interesse (faixa de valor, região) e agendamento de visita direto na agenda do corretor."),
 ("🔧", "Oficinas e prestadores de serviço", "Pré-orçamento por mensagem, aviso de revisão e retorno de cliente antigo no momento certo."),
 ("💪", "Academias e salões", "Agendamento, confirmação e reativação de quem sumiu, com mensagem educada e na hora certa."),
 ("☀️", "Energia solar e serviços técnicos", "Pré-orçamento a partir da conta de luz, coleta de documentos e acompanhamento da obra por etapas."),
]
PASSOS = [
 ("1", "Conversa grátis", "Você conta o que mais toma o seu tempo. A gente indica por onde começar, sem compromisso."),
 ("2", "Mapa do processo", "Anotamos como a tarefa é feita hoje: quem faz, em que ferramenta e quanto tempo leva. É a régua do resultado."),
 ("3", "Piloto em um processo", "Automatizamos uma única tarefa, com as informações reais da sua empresa e regra clara para passar a conversa a uma pessoa."),
 ("4", "Medir e ampliar", "Comparamos o antes e o depois. Se funcionou, partimos para o próximo processo. Se não, ajustamos."),
]
FAQ = [
 ("O que é automação com IA para empresas?", "É usar inteligência artificial para executar sozinhas tarefas repetitivas da empresa, como responder clientes, registrar contatos, montar orçamentos, agendar e cobrar. A equipe fica com o que exige decisão e contato humano."),
 ("Preciso trocar os sistemas que já uso?", "Em geral não. Começamos pelo que você já usa (WhatsApp, planilha, agenda) e só indicamos ferramenta nova quando ela resolver um problema real."),
 ("A IA pode errar com o meu cliente?", "Pode. Por isso treinamos com as informações reais da sua empresa, limitamos o que ela responde e deixamos sempre um caminho fácil para falar com uma pessoa."),
 ("Quanto tempo leva para ver resultado?", "Num piloto de um processo só, em geral algumas semanas. O resultado aparece em horas de trabalho que deixam de ser gastas e em clientes que deixam de ficar sem resposta."),
 ("Quanto custa?", "Depende de quantos processos e de quais ferramentas. Na primeira conversa, grátis, a gente analisa o seu caso e apresenta uma proposta com o que está incluso. Veja os fatores de custo no nosso texto sobre quanto custa automatizar com IA."),
 ("Os dados dos meus clientes ficam seguros?", "Definimos com você quais dados a IA acessa, onde ficam armazenados e quem pode ver, respeitando a LGPD. Dados sensíveis só entram quando há necessidade e autorização."),
]

def wa(txt):
    from urllib.parse import quote
    return f"https://wa.me/{TEL}?text={quote(txt)}"

def cards(lst):
    return '<div class="benefits-grid">' + "".join(
        f'<div class="benefit-card"><span class="benefit-icon">{i}</span><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></div>' for i, a, b in lst) + "</div>"

passos = '<div class="benefits-grid">' + "".join(
    f'<div class="benefit-card"><span class="benefit-icon">{n}</span><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></div>' for n, a, b in PASSOS) + "</div>"
faq = '<div class="faq-grid">' + "".join(
    f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in FAQ) + "</div>"

MAIN = f'''<main>
<!-- ===== HERO ===== -->
<section class="hero">
<div class="container">
<h1>Automação com IA para Empresas</h1>
<p>Tire do seu dia o trabalho repetitivo: atendimento no WhatsApp, orçamento, agenda, cobrança e cadastro de clientes. A InovaSEO mapeia o seu processo, automatiza por etapas e mantém uma pessoa nos casos delicados.</p>
<div class="hero-stats">
<div class="stat-item"><span class="stat-number">Processos</span><span class="stat-label">mapeados antes de automatizar</span></div>
<div class="stat-item"><span class="stat-number">Piloto</span><span class="stat-label">em um processo por vez</span></div>
<div class="stat-item"><span class="stat-number">Pessoa</span><span class="stat-label">nos casos delicados</span></div>
</div>
</div>
</section>

<!-- ===== INTRODUCAO ===== -->
<section style="padding: 4rem 0;">
<div class="container">
<span class="tagline">🤖 sobre o serviço</span>
<h2 class="section-title">O que é automação com IA numa empresa</h2>
<p style="color: var(--muted-foreground); max-width: 800px; margin-bottom: 1.5rem;">Toda empresa tem tarefas que se repetem todo dia, seguem regras e hoje dependem de alguém copiando, colando e lembrando. A <strong>automação com IA</strong> entrega essas tarefas a um sistema que as executa sozinho, com as informações reais do seu negócio.</p>
<p style="color: var(--muted-foreground); max-width: 800px;">Não é para trocar a sua equipe. É para ela parar de fazer trabalho de máquina e ter mais tempo para vender, atender bem e decidir. O passo a passo completo está no nosso guia <a href="/blog/automacao-com-ia-para-empresas/">automação com IA para empresas</a>.</p>
</div>
</section>

<!-- ===== PROCESSOS ===== -->
<section style="background: var(--muted); padding: 4rem 0;">
<div class="container">
<span class="tagline">⚙️ o que automatizamos</span>
<h2 class="section-title">Processos manuais que a IA pode assumir</h2>
<p style="color: var(--muted-foreground); max-width: 700px; margin-bottom: 2rem;">Começamos pelo que mais se repete e mais irrita. Estes são os processos que costumam render mais em negócio local:</p>
{cards(PROCESSOS)}
</div>
</section>

<!-- ===== SEGMENTOS ===== -->
<section style="padding: 4rem 0;">
<div class="container">
<span class="tagline">🏪 ideias por segmento</span>
<h2 class="section-title">Como fica no seu tipo de negócio</h2>
<p style="color: var(--muted-foreground); max-width: 700px; margin-bottom: 2rem;">Exemplos do que dá para melhorar em cada área. O desenho final sempre parte da sua rotina real.</p>
{cards(SEGMENTOS)}
</div>
</section>

<!-- ===== COMO TRABALHAMOS ===== -->
<section style="background: var(--muted); padding: 4rem 0;">
<div class="container">
<span class="tagline">🧭 como funciona</span>
<h2 class="section-title">Como a InovaSEO implanta a automação</h2>
<p style="color: var(--muted-foreground); max-width: 700px; margin-bottom: 2rem;">Sem projeto gigante. Um processo por vez, com medição antes e depois.</p>
{passos}
</div>
</section>

<!-- ===== TRANSPARENCIA ===== -->
<section style="padding: 4rem 0;">
<div class="container">
<span class="tagline">🤝 transparência</span>
<h2 class="section-title">O que a gente não automatiza</h2>
<p style="color: var(--muted-foreground); max-width: 800px; margin-bottom: 1.5rem;">Negociação delicada, reclamação e caso fora do padrão pedem uma pessoa. Desenhamos o gatilho para a IA passar a conversa a você ou à sua equipe, e o cliente sempre consegue pedir um atendente.</p>
<p style="color: var(--muted-foreground); max-width: 800px;">Também não prometemos resultado mágico. Medimos o tempo economizado e os atendimentos feitos e mostramos esses números para você decidir se vale ampliar.</p>
</div>
</section>

<!-- ===== FAQ ===== -->
<section style="background: var(--muted); padding: 4rem 0;">
<div class="container">
<span class="tagline">❓ dúvidas</span>
<h2 class="section-title">Perguntas frequentes sobre automação com IA</h2>
{faq}
</div>
</section>

<!-- ===== CTA ===== -->
<div id="cta" class="container">
<div class="cta-duplo">
<h2>Qual tarefa toma mais o seu tempo?</h2>
<p>Ganhe a primeira consultoria grátis. Conte o que você faz no manual hoje e saia da conversa com um plano do que automatizar primeiro.</p>
<div class="cta-buttons">
<a href="{wa("Olá! Vim pela página de Automação com IA e quero a primeira consultoria grátis para automatizar processos da minha empresa.")}" target="_blank" rel="noopener noreferrer" class="btn-cta-primary">⚡ Quero minha consultoria grátis →</a>
<a href="{wa("Olá! Vim pela página de Automação com IA e gostaria de entender quais processos da minha empresa dá para automatizar.")}" target="_blank" rel="noopener noreferrer" class="btn-cta-secondary">📆 Agendar conversa</a>
</div>
<small class="meta">✓ consultoria inicial grátis • começamos por um processo • sem fidelidade</small>
</div>
</div>

'''
a, b = t.find("<main"), t.find("</main>")
t = t[:a] + MAIN + t[b:]

# ---- dados estruturados (Service, FAQPage, BreadcrumbList)
def ld(m):
    d = json.loads(m.group(1))
    tp = d.get("@type")
    if tp == "Service":
        d.update({"serviceType": "Automação com IA para empresas", "name": "Automação com IA para Empresas", "url": URL,
                  "description": "Automação de processos com inteligência artificial para empresas: atendimento no WhatsApp, orçamento, agenda, cobrança e cadastro de clientes."})
    elif tp == "FAQPage":
        d["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]
    elif tp == "BreadcrumbList":
        d["itemListElement"][1].update({"name": "Automação com IA para Empresas", "item": URL})
    return '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=2) + "\n</script>"
t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)

t = t.replace('<p>Consultoria de marketing estratégica para empresas. Planejamento, posicionamento e estratégias digitais.</p>', '<p>Agência de SEO local, sites com IA, tráfego pago e automação com IA para empresas do Oeste do Paraná.</p>')
(ROOT / SLUG).mkdir(exist_ok=True)
(ROOT / SLUG / "index.html").write_text(t, encoding="utf-8")
print("ok", len(t))
