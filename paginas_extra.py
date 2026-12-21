"""Páginas fixas extras: Comece aqui (trilha Planilhas do zero) e Planilha grátis (captura de e-mail)."""
import html

e = html.escape

# Planilha grátis: arquivo para baixar (pasta downloads/ do repositório)
ARQUIVO_PLANILHA = "/downloads/planilha-controle-de-contas-do-mes.xlsx"
# Link "fazer uma cópia" do Google Planilhas (termina em /copy). Vazio = o botão não aparece.
LINK_COPIA_SHEETS = ""
# Doação livre por Pix: página de doação da Lais no BotaPix (link que ela mandou em 11/12/2026).
LINK_DOACAO = "https://botapix.gg/laisraniele"

# Trilha "Planilhas do zero": a ordem é a ordem de estudo. Cada item usa o slug de um post do blog.
TRILHA = [
    ("Primeiros passos", "O básico que toda planilha usa: listas, cores automáticas e gráficos simples.", [
        ("lista-suspensa-colorida-caixa-de-selecao-google-planilhas", "Lista suspensa, caixa de seleção e a primeira fórmula, o CONT.SE."),
        ("contas-vencidas-em-vermelho-google-planilhas-formatacao-condicional", "Formatação condicional: a planilha avisa sozinha o que venceu."),
        ("sparkline-grafico-dentro-da-celula-google-planilhas", "Gráficos pequenos dentro da célula, com uma fórmula só."),
    ]),
    ("Planilhas com IA", "Deixe o Gemini montar e analisar a planilha para você.", [
        ("gemini-google-planilhas-controle-de-gastos-sem-formulas", "O Gemini monta um controle de gastos sem você digitar fórmulas."),
        ("gemini-funcao-ai-google-sheets-financas-gratis", "A função =AI classifica gastos e mostra onde cortar."),
    ]),
    ("Automações", "Planilhas que trabalham sozinhas, com Apps Script pronto para copiar.", [
        ("planilha-financeira-2027-google-sheets-automatica", "Uma planilha financeira inteira criada em 1 clique."),
        ("app-web-financas-pessoais-google-planilhas", "Sua planilha vira um aplicativo no celular."),
        ("crm-gratuito-google-sheets-follow-up-automatico-ia", "Um CRM grátis que escreve os e-mails de acompanhamento."),
    ]),
]
PRATICAR = "planilhalab-app-gratuito-estudar-excel-offline"


def _por_slug(posts):
    return {p["slug"]: p for p in posts}


def chamada_planilha(tag="h2"):
    """Caixa que leva para a página da planilha grátis (usada no Comece aqui)."""
    return f"""<div class="cartao-largo isca">
<div>
<p class="eyebrow">Planilha grátis</p>
<{tag} style="margin:0;font-size:30px;line-height:1.15;font-weight:800;letter-spacing:-.025em">Controle de Contas do Mês</{tag}>
<p>Anote suas contas e a planilha avisa o que vence logo, o que venceu e quanto sobra da renda. Funciona no Google Planilhas e no Excel.</p>
</div>
<div class="acoes"><a class="btn btn-principal" href="/planilha-gratis/">Quero a planilha grátis</a></div>
</div>"""


def comece_aqui(posts, pagina, card_post, site):
    mapa = _por_slug(posts)
    etapas = []
    n = 0
    lista_ld = []
    for titulo, texto, itens in TRILHA:
        passos = []
        for slug, porque in itens:
            p = mapa.get(slug)
            if not p:
                continue
            n += 1
            lista_ld.append({"@type": "ListItem", "position": n, "url": f"{site}/artigo/{slug}/", "name": p["titulo"]})
            passos.append(f"""<li><a class="passo" href="/artigo/{slug}/">
<span class="num" aria-hidden="true">{n:02d}</span>
<span class="txt"><b>{e(p['titulo'])}</b><small>{e(porque)} · {p['min']} min</small></span>
</a></li>""")
        if passos:
            etapas.append(f"""<section class="etapa revela">
<h3>{e(titulo)}</h3>
<p>{e(texto)}</p>
<ol class="passos">{''.join(passos)}</ol>
</section>""")
    praticar = ""
    if PRATICAR in mapa:
        praticar = f"""<div class="aviso"><h3>Para praticar sem internet</h3><p>Entre um post e outro, treine no <a href="/artigo/{PRATICAR}/">PlanilhaLab</a>, o aplicativo grátis que eu fiz para estudar planilhas com exercícios.</p></div>"""
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Comece aqui</p>
<h1>Planilhas do <span class="serif">zero</span></h1>
<p>Chegou agora? Siga os posts nesta ordem. Cada um tem um passo a passo curto e as fórmulas prontas para copiar no Google Planilhas.</p>
</div>
</section>
<section class="secao container trilha-zero">
{cartao_hub()}
<div class="etapas">
{''.join(etapas)}
</div>
{praticar}
<div class="acoes" style="justify-content:center;margin-top:36px">
<a class="btn btn-secundario" href="/blog/">Ver todos os posts</a>
<a class="btn btn-secundario" href="https://www.youtube.com/@laisranieletech" rel="noopener">Assistir no YouTube</a>
</div>
</section>"""
    dados = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Planilhas do zero",
              "description": "Trilha de posts para aprender Google Planilhas do básico às automações.",
              "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": lista_ld}]
    return pagina("Comece aqui: Planilhas do zero | Lais Raniele",
                  "Trilha grátis para aprender Google Planilhas do zero: listas, formatação condicional, gráficos, Gemini e automações, em ordem.",
                  "/comece-aqui/", conteudo, "comece", dados=dados)


# Planilhas grátis. A primeira é a página /planilha-gratis/; as outras ficam em /planilha-gratis/<slug>/.
# Cada arquivo fica na pasta downloads/ do repositório.
PLANILHAS = [
    {"slug": "", "arquivo": ARQUIVO_PLANILHA, "nome": "Controle de Contas do Mês", "h1": ("Controle de Contas do", "Mês"),
     "titulo": "Planilha grátis de Controle de Contas do Mês | Lais Raniele",
     "descricao": "Baixe grátis a planilha de controle de contas do mês: vencimentos com cores automáticas, total pago, quanto falta e quanto sobra. Para Google Planilhas e Excel.",
     "intro": "Baixe grátis a planilha que mostra o que você já pagou, o que vence logo e quanto sobra da renda. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Avisa o que vence logo, o que venceu e quanto sobra da renda.",
     "itens": [("Contas do mês", "digite a conta, o dia do vencimento e o valor. A data completa aparece sozinha."),
               ("Cores automáticas", "verde para paga, amarelo para o que vence em até 3 dias e vermelho para o que venceu."),
               ("Resumo no topo", "total das contas, quanto já pagou, quanto falta e quanto sobra da renda."),
               ("Gastos por categoria", "moradia, mercado, cartão e outras, com a porcentagem de cada uma."),
               ("Mês seguinte em 1 minuto", "duplique a aba, troque o mês e pronto.")],
     "janela": "contas_do_mes",
     "linhas": [("Aluguel", "05/12", "Paga", "ok"), ("Conta de luz", "10/12", "Paga", "ok"), ("Conta de água", "12/12", "Vence logo", "logo"),
                ("Internet", "15/12", "A vencer", ""), ("Curso de inglês", "08/12", "Vencida", "vencida")]},
    {"slug": "orcamento-mensal-50-30-20", "arquivo": "/downloads/planilha-orcamento-mensal-50-30-20.xlsx", "nome": "Orçamento Mensal 50/30/20",
     "h1": ("Orçamento Mensal", "50/30/20"), "titulo": "Planilha grátis de Orçamento Mensal 50/30/20 | Lais Raniele",
     "descricao": "Baixe grátis a planilha de orçamento mensal com a regra 50/30/20: necessidades, desejos e poupança, com aviso de gasto estourado. Para Google Planilhas e Excel.",
     "intro": "Divida a renda em necessidades, desejos e poupança e veja na hora se cada parte ficou dentro da meta. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Divide a renda pela regra 50/30/20 e mostra o que passou da meta.",
     "itens": [("Regra 50/30/20 pronta", "digite a renda e a planilha calcula quanto vai para cada parte."),
               ("Planejado x gasto real", "anote quanto pretendia gastar e quanto gastou de verdade."),
               ("Aviso de estouro", "a linha fica vermelha quando um gasto passa do planejado."),
               ("Metas do seu jeito", "mude as porcentagens se 50/30/20 não servir para você."),
               ("Sobra do mês", "mostra quanto fica da renda depois de todos os gastos.")],
     "janela": "orcamento_50_30_20",
     "linhas": [("Necessidades", "50%", "Acima da meta", "vencida"), ("Desejos", "30%", "Dentro da meta", "ok"),
                ("Poupança e dívidas", "20%", "Meta batida", "ok"), ("Mercado", "R$ 680", "Estourou", "vencida"), ("Lazer", "R$ 180", "Dentro", "")]},
    {"slug": "controle-de-cartao-de-credito", "arquivo": "/downloads/planilha-controle-de-cartao-de-credito.xlsx", "nome": "Controle de Cartão de Crédito",
     "h1": ("Controle de Cartão de", "Crédito"), "titulo": "Planilha grátis de Controle de Cartão de Crédito",
     "descricao": "Baixe grátis a planilha de controle de cartão de crédito: compras parceladas, valor de cada fatura nos próximos 12 meses e limite livre. Para Google Planilhas e Excel.",
     "intro": "Anote as compras e as parcelas e veja quanto vai pagar em cada fatura dos próximos 12 meses. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Mostra o valor de cada fatura dos próximos 12 meses, com as parcelas.",
     "itens": [("Parcelas no lugar certo", "a planilha descobre em qual fatura cai cada parcela, pelo dia de fechamento."),
               ("Próximas 12 faturas", "veja quanto vai pagar em cada mês, somando as parcelas antigas."),
               ("Limite livre", "quanto do limite já está comprometido e quanto ainda sobra."),
               ("Gastos por categoria", "mercado, casa, roupas e outras, na fatura aberta."),
               ("Alerta de fatura alta", "o mês fica amarelo acima de 30% do limite e vermelho acima do limite.")],
     "janela": "cartao_de_credito",
     "linhas": [("Geladeira", "1/10", "R$ 300", ""), ("Tênis", "1/3", "R$ 120", ""), ("Fatura jan", "12/01", "R$ 644,90", "logo"),
                ("Fatura fev", "12/02", "R$ 520,00", ""), ("Limite livre", "", "R$ 1.415", "ok")]},
    {"slug": "reserva-de-emergencia", "arquivo": "/downloads/planilha-reserva-de-emergencia.xlsx", "nome": "Reserva de Emergência",
     "h1": ("Reserva de", "Emergência"), "titulo": "Planilha grátis de Reserva de Emergência | Lais Raniele",
     "descricao": "Baixe grátis a planilha de reserva de emergência: calcula a meta pelo seu custo de vida, mostra o progresso e o mês em que você chega lá. Para Google Planilhas e Excel.",
     "intro": "Descubra quanto guardar para imprevistos, acompanhe o progresso e veja em que mês você completa a reserva. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Calcula a meta pelo seu custo de vida e mostra quando você chega lá.",
     "itens": [("Meta pelo seu custo de vida", "digite quanto gasta por mês e quantos meses quer guardar."),
               ("Barra de progresso", "veja quanto já guardou e quanto falta."),
               ("Previsão", "a planilha mostra em que mês a reserva fica completa, pelo que você guarda por mês."),
               ("Histórico", "anote cada depósito e cada retirada, com a data."),
               ("Quantos meses você já tem", "mostra quantos meses de custo de vida o dinheiro guardado cobre.")],
     "janela": "reserva_de_emergencia",
     "linhas": [("Meta", "6 meses", "R$ 18.000", ""), ("Guardado", "", "R$ 3.400", "ok"), ("Falta", "", "R$ 14.600", "logo"),
                ("Progresso", "", "19%", ""), ("Previsão", "", "jun/2029", "")]},
    {"slug": "controle-de-estoque", "arquivo": "/downloads/planilha-controle-de-estoque.xlsx", "nome": "Controle de Estoque",
     "h1": ("Controle de", "Estoque"), "titulo": "Planilha grátis de Controle de Estoque | Lais Raniele",
     "descricao": "Baixe grátis a planilha de controle de estoque para pequeno negócio: entradas, saídas, estoque atual, alerta de reposição e margem. Para Google Planilhas e Excel.",
     "intro": "Cadastre os produtos, anote o que entra e o que sai e veja na hora o que precisa repor. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Avisa o que precisa repor e mostra o valor parado no estoque.",
     "itens": [("Estoque atual sozinho", "anote as entradas e saídas e o saldo de cada produto se atualiza."),
               ("Alerta de reposição", "amarelo quando chega no mínimo e vermelho quando zera."),
               ("Nome pelo código", "escolha o código do produto e o nome aparece sozinho."),
               ("Valor em estoque", "quanto dinheiro está parado em mercadoria, pelo custo."),
               ("Margem de cada produto", "compare o custo com o preço de venda.")],
     "janela": "controle_de_estoque",
     "linhas": [("Caneca", "48 un", "OK", "ok"), ("Camiseta P", "4 un", "Repor", "logo"), ("Camiseta M", "0 un", "Zerado", "vencida"),
                ("Chaveiro", "12 un", "Repor", "logo"), ("Adesivos", "24 pct", "OK", "ok")]},
    {"slug": "fluxo-de-caixa-pequeno-negocio", "arquivo": "/downloads/planilha-fluxo-de-caixa-pequeno-negocio.xlsx", "nome": "Fluxo de Caixa para Pequeno Negócio",
     "h1": ("Fluxo de", "Caixa"), "titulo": "Planilha de fluxo de caixa grátis para pequeno negócio",
     "descricao": "Baixe grátis a planilha de fluxo de caixa para pequeno negócio: entradas, saídas, saldo após cada lançamento e resumo de cada mês do ano. Para Google Planilhas e Excel.",
     "intro": "Anote o dinheiro que entra e sai do seu negócio e veja o saldo do caixa e o resultado de cada mês. Sem cadastro, para Google Planilhas e Excel.",
     "resumo": "Mostra o saldo do caixa e o resultado de cada mês do seu negócio.",
     "itens": [("Saldo a cada lançamento", "veja quanto fica no caixa depois de cada entrada e saída."),
               ("Resumo de 12 meses", "entradas, saídas, resultado e saldo no fim de cada mês."),
               ("Por categoria", "vendas, fornecedores, aluguel, impostos e outras, no ano."),
               ("Caixa negativo em vermelho", "você vê na hora quando o dinheiro não fecha."),
               ("Retirada do dono", "separe o seu dinheiro do dinheiro da empresa.")],
     "janela": "fluxo_de_caixa",
     "linhas": [("Vendas do dia", "01/12", "+ R$ 820", "ok"), ("Embalagens", "01/12", "- R$ 180", ""), ("Aluguel da sala", "03/12", "- R$ 900", ""),
                ("Serviço", "05/12", "+ R$ 1.200", "ok"), ("Saldo", "", "R$ 1.247", "logo")]},
]


def _url(p):
    return "/planilha-gratis/" + (p["slug"] + "/" if p["slug"] else "")


def planilha_gratis(pagina):
    """Compatibilidade: a página principal (Controle de Contas do Mês)."""
    return _pagina_planilha(PLANILHAS[0], pagina)


def planilhas_gratis(pagina):
    """Todas as páginas de planilha: lista de (caminho do arquivo html, html, url)."""
    return [(_url(p).strip("/") + "/index.html", _pagina_planilha(p, pagina), _url(p)) for p in PLANILHAS]


def _pagina_planilha(p, pagina):
    mini = "".join(f'<div class="lin {c}"><span>{e(a)}</span><span>{e(d)}</span><b>{e(s)}</b></div>' for a, d, s, c in p["linhas"])
    itens = "".join(f"<li><b>{e(b)}:</b> {e(t)}</li>" for b, t in p["itens"])
    copia = ""
    if LINK_COPIA_SHEETS and not p["slug"]:
        copia = f'<a class="btn btn-secundario" href="{e(LINK_COPIA_SHEETS)}" rel="noopener" data-baixar="sheets">Fazer uma cópia no Google Planilhas</a>'
    outras = "".join(f"""<a class="post" href="{_url(o)}">
<span class="etiqueta" style="align-self:flex-start">Planilha grátis</span>
<h3>{e(o['nome'])}</h3>
<p>{e(o['resumo'])}</p>
</a>""" for o in PLANILHAS if o is not p)
    arq = p["arquivo"]
    nome_arq = arq.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    h1a, h1b = p["h1"]
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Planilha grátis</p>
<h1>{e(h1a)} <span class="serif">{e(h1b)}</span></h1>
<p>{e(p['intro'])}</p>
</div>
</section>
<section class="secao container">
<div class="isca-grade">
<div class="isca-texto revela">
<h2>O que vem na planilha</h2>
<ul class="lista-check">
{itens}
</ul>
<div class="mini-planilha" aria-hidden="true">
<div class="janela-topo"><i></i><i></i><i></i><span>{e(p['janela'])} · Planilhas</span></div>
{mini}
</div>
</div>
<div class="isca-form revela">
<div class="form-email">
<h2>Baixe agora</h2>
<p class="miudo" style="margin:0 0 16px">Arquivo .xlsx, abre no Excel e no Google Planilhas. Para usar no Google, envie o arquivo para o seu Drive e abra com o Planilhas. É grátis, e a doação por Pix é opcional.</p>
<div class="botoes-baixar">
<a class="btn btn-principal" href="{arq}" download data-baixar="xlsx" data-abre-pix>Baixar a planilha grátis</a>
{copia}
</div>
</div>
</div>
</div>
<dialog class="modal-pix" id="modal-pix" aria-labelledby="modal-pix-titulo">
<button class="modal-fechar" type="button" data-fechar aria-label="Fechar">×</button>
<h2 id="modal-pix-titulo">Gostou do conteúdo? Ajude com um Pix</h2>
<p>A planilha é grátis, e você baixa mesmo sem doar. Se ela te ajudou, um Pix de qualquer valor me ajuda a continuar fazendo tutoriais.</p>
<div class="botoes-baixar">
<a class="btn btn-principal" href="{e(LINK_DOACAO)}" target="_blank" rel="noopener" data-doar>Doar com Pix e baixar</a>
<a class="btn btn-secundario" href="{arq}" download data-baixar="xlsx-so-baixar">Só baixar</a>
</div>
<p class="miudo">Doação opcional, de qualquer valor. O botão de doar abre a minha página no BotaPix em outra aba, e o download começa aqui.</p>
</dialog>
{cartao_pix()}
</section>
<section class="secao container" style="padding-top:0">
<div class="cab-secao"><div><h2 style="margin:0">Mais planilhas grátis</h2></div><a href="{HUB_URL}" style="font-weight:600;padding:12px 0">Ver todas →</a></div>
<div class="posts">
{outras}
</div>
</section>
<script>
(function(){{
  var arq="{arq}", m=document.getElementById('modal-pix'), nome='{nome_arq}';
  function ev(n,p){{if(window.gtag)window.gtag('event',n,p||{{}})}}
  function fechar(){{if(m&&m.open)m.close()}}
  var abre=document.querySelector('[data-abre-pix]');
  if(abre)abre.addEventListener('click',function(x){{
    if(m&&m.showModal){{x.preventDefault();ev('popup_pix_aberto',{{file_name:nome}});m.showModal()}}
    else ev('file_download',{{file_name:nome,origem:'xlsx'}})}});
  var d=document.querySelector('[data-doar]');
  if(d)d.addEventListener('click',function(){{
    ev('doacao_pix_clique',{{file_name:nome}});ev('file_download',{{file_name:nome,origem:'xlsx-doou'}});
    var a=document.createElement('a');a.href=arq;a.setAttribute('download','');document.body.appendChild(a);a.click();a.remove();fechar()}});
  var so=document.querySelector('[data-baixar="xlsx-so-baixar"]');
  if(so)so.addEventListener('click',function(){{ev('file_download',{{file_name:nome,origem:'xlsx-so-baixar'}});setTimeout(fechar,150)}});
  var sh=document.querySelector('[data-baixar="sheets"]');
  if(sh)sh.addEventListener('click',function(){{ev('file_download',{{file_name:nome,origem:'sheets'}})}});
  if(m){{m.querySelector('[data-fechar]').addEventListener('click',fechar);
    m.addEventListener('click',function(x){{if(x.target===m)fechar()}})}}
}})();
</script>"""
    site = "https://laisraniele.com.br"
    migalhas = [{"@type": "ListItem", "position": 1, "name": "Início", "item": site + "/"},
                {"@type": "ListItem", "position": 2, "name": "Planilhas e modelos grátis", "item": site + HUB_URL}]
    migalhas.append({"@type": "ListItem", "position": 3, "name": p["nome"], "item": site + _url(p)})
    dados = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": migalhas}]
    return pagina(p["titulo"], p["descricao"], _url(p), conteudo, "gratis", dados=dados)


# ---------------- Página "Planilhas e modelos grátis" e cards que levam para ela
HUB_URL = "/planilhas-e-modelos-gratis/"
# Modelos para o Notion: o link é a página publicada no Notion (com "Duplicar como modelo" ligado).
# Um modelo sem link não aparece no site. Para um modelo novo, copie um item abaixo e troque
# nome, icone, resumo e link: a contagem, os botões e as páginas se atualizam sozinhos.
MODELOS = [
    {"nome": "Planner semanal com hábitos", "icone": "🗓️",
     "resumo": "Foco da semana, tarefas por dia num quadro, controle de hábitos e revisão da semana.",
     "link": "https://button-gerbil-dad.notion.site/Planner-semanal-43343f74195881e889c2e4985d82e625"},
    {"nome": "Controle financeiro pessoal", "icone": "💸",
     "resumo": "Entradas e saídas, contas a pagar, gráfico de gastos por categoria e metas de economia.",
     "link": "https://button-gerbil-dad.notion.site/Controle-financeiro-pessoal-43343f7419588118be88f8549aa149ff"},
    {"nome": "Organizador de conteúdo", "icone": "🎬",
     "resumo": "Da ideia ao publicado: quadro por etapa, calendário de postagem e checklist do vídeo.",
     "link": "https://button-gerbil-dad.notion.site/Organizador-de-conte-do-43343f7419588176ad9ddd31b283044d"},
    {"nome": "Controle de pedidos para pequeno negócio", "icone": "🛍️",
     "resumo": "Pedidos por etapa, quem falta pagar, calendário de entregas e mensagens prontas para o WhatsApp.",
     "link": "https://button-gerbil-dad.notion.site/Controle-de-pedidos-para-pequeno-neg-cio-43343f74195881cbadbaf3eb4752f52f"},
    {"nome": "Planner 2027: metas do ano", "icone": "🎯",
     "resumo": "Metas por área e trimestre, passos por mês e progresso que sobe sozinho a cada passo feito.",
     "link": "https://button-gerbil-dad.notion.site/Planner-2027-metas-do-ano-43d43f74195881109d29fdbbe1aa6ce9"},
    {"nome": "CRM para freelancer e MEI", "icone": "💼",
     "resumo": "Clientes, funil de propostas, aviso de quem chamar hoje e total fechado por cliente.",
     "link": "https://button-gerbil-dad.notion.site/CRM-para-freelancer-e-MEI-43d43f7419588156a55ae6e076008597"},
    {"nome": "Banco de prompts de IA", "icone": "🤖",
     "resumo": "Guarde prompts do ChatGPT, Gemini e Claude por categoria, com favoritos e nota. Vem com 6 prontos.",
     "link": "https://button-gerbil-dad.notion.site/Banco-de-prompts-de-IA-43d43f74195881cb867cdfd4d3b250f2"},
    {"nome": "Cronograma de estudos para concurso", "icone": "📚",
     "resumo": "Matérias do edital, sessões de estudo, horas e % de acerto por matéria e lista do que revisar.",
     "link": "https://button-gerbil-dad.notion.site/Cronograma-de-estudos-para-concurso-43d43f74195881c9ba15d499b45bae33"},
    {"nome": "Segundo cérebro: projetos, tarefas e notas", "icone": "🧠",
     "resumo": "Projetos, tarefas e anotações ligados, com caixa de entrada, tarefas de hoje e progresso por projeto.",
     "link": "https://button-gerbil-dad.notion.site/Segundo-c-rebro-projetos-tarefas-e-notas-43d43f74195881778a9bf3e6eda02a63"},
    {"nome": "Portal do cliente", "icone": "🤝",
     "resumo": "Uma página por cliente com entregas para aprovar, pendências, arquivos, reuniões e pagamentos.",
     "link": "https://button-gerbil-dad.notion.site/Portal-do-cliente-43d43f74195881e0af09c93e9113ea42"},
]
MODELOS = [m for m in MODELOS if m["link"]]


def _card_modelo(m, tag="h3"):
    return f"""<a class="post card-gratis card-notion" href="{e(m['link'])}" target="_blank" rel="noopener" data-modelo="{e(m['nome'])}">
<span class="icone-notion" aria-hidden="true">{m['icone']}</span>
<span class="etiqueta" style="align-self:flex-start">Modelo · Notion</span>
<{tag}>{e(m['nome'])}</{tag}>
<p>{e(m['resumo'])}</p>
<span class="mais">Duplicar grátis →</span>
</a>"""


def _card_planilha(p, tag="h3"):
    return f"""<a class="post card-gratis" href="{_url(p)}">
<span class="tipo-arquivo" aria-hidden="true"><i></i><i></i><i></i></span>
<span class="etiqueta" style="align-self:flex-start">Planilha · Excel e Google</span>
<{tag}>{e(p['nome'])}</{tag}>
<p>{e(p['resumo'])}</p>
<span class="mais">Baixar grátis →</span>
</a>"""


def atalhos_modelos(tag="h2", base=HUB_URL):
    """Dois botões grandes: Modelos de planilhas e Modelos do Notion (Home e página de grátis)."""
    notion = ""
    if MODELOS:
        notion = f"""<a class="atalho-modelo atalho-notion" href="{base}#notion">
<span class="atalho-icone icone-n" aria-hidden="true">N</span>
<span class="atalho-txt"><{tag}>Modelos do Notion</{tag}><small>{len(MODELOS)} modelos grátis para duplicar no seu Notion</small></span>
<span class="atalho-seta" aria-hidden="true">→</span>
</a>"""
    return f"""<nav class="atalhos-modelos" aria-label="Modelos grátis">
<a class="atalho-modelo" href="{base}#planilhas">
<span class="atalho-icone mini-gratis-icone" aria-hidden="true"><i></i><i></i><i></i></span>
<span class="atalho-txt"><{tag}>Modelos de planilhas</{tag}><small>{len(PLANILHAS)} planilhas grátis para Excel e Google Planilhas</small></span>
<span class="atalho-seta" aria-hidden="true">→</span>
</a>
{notion}
</nav>"""


def secao_atalhos_home():
    """Faixa logo abaixo da abertura da Home, para quem entra ver os modelos grátis."""
    return f"""<section class="container faixa-atalhos">
<p class="eyebrow">Grátis para baixar e duplicar</p>
{atalhos_modelos(tag="h2")}
</section>"""


def cartao_hub(tag="h2"):
    """Card grande que leva para a página de planilhas e modelos grátis (Comece aqui)."""
    nomes = ", ".join(p["nome"].split(" para ")[0].lower() for p in PLANILHAS[:-1]) + " e " + PLANILHAS[-1]["nome"].split(" para ")[0].lower()
    return f"""<div class="cartao-largo isca">
<div>
<p class="eyebrow">Grátis para baixar</p>
<{tag} style="margin:0;font-size:30px;line-height:1.15;font-weight:800;letter-spacing:-.025em">Planilhas e modelos grátis</{tag}>
<p>{len(PLANILHAS)} planilhas prontas para usar no Google Planilhas e no Excel: {e(nomes)}.{f" E {len(MODELOS)} modelos para o Notion." if MODELOS else ""} Sem cadastro.</p>
</div>
<div class="acoes"><a class="btn btn-principal" href="{HUB_URL}">Ver planilhas e modelos</a></div>
</div>"""


def secao_gratis_home():
    """Seção da página inicial com 3 cards pequenos."""
    cards = "".join(_card_planilha(p) for p in PLANILHAS[:3]) + "".join(_card_modelo(m) for m in MODELOS[:3])
    return f"""<section class="secao container revela">
<div class="cab-secao">
<div><p class="eyebrow">Grátis para baixar</p><h2>Planilhas e modelos <span class="serif">grátis</span></h2></div>
<a href="{HUB_URL}" style="font-weight:600;padding:12px 0">Ver todos os {len(PLANILHAS) + len(MODELOS)} →</a>
</div>
<div class="posts">
{cards}
</div>
</section>"""


def cartao_pix():
    """Bloco discreto de apoio por Pix, no fim dos posts e das planilhas grátis."""
    return f"""<aside class="mini-pix" aria-label="Apoie o blog">
<span class="mini-pix-txt"><b>Este conteúdo te ajudou?</b><small>O blog e as planilhas são grátis. Se quiser apoiar, um Pix de qualquer valor me ajuda a continuar fazendo tutoriais.</small></span>
<a class="btn btn-suave" href="{e(LINK_DOACAO)}" target="_blank" rel="noopener" data-doar-rodape>Apoiar com Pix</a>
</aside>"""


def cartao_gratis_post():
    """Card pequeno no fim de cada post."""
    return f"""<a class="mini-gratis" href="{HUB_URL}">
<span class="mini-gratis-icone" aria-hidden="true"><i></i><i></i><i></i></span>
<span class="mini-gratis-txt"><b>Planilhas e modelos grátis</b><small>{len(PLANILHAS)} planilhas prontas para baixar, sem cadastro: contas, orçamento, cartão, reserva, estoque e caixa.{f" E {len(MODELOS)} modelos para o Notion." if MODELOS else ""}</small></span>
<span class="mini-gratis-seta" aria-hidden="true">→</span>
</a>"""


def hub(pagina, site):
    cards = "".join(_card_planilha(p) for p in PLANILHAS)
    modelos = ""
    if MODELOS:
        modelos = f"""<div class="cab-secao"><div><p class="eyebrow">Notion</p><h2>Modelos do Notion: {len(MODELOS)} para duplicar grátis</h2></div></div>
<p class="nota-notion">Clique no modelo e depois em <b>Duplicar</b>, no canto de cima. A cópia vai para o seu Notion. Precisa de uma conta grátis no Notion.</p>
<div class="posts">
{"".join(_card_modelo(m) for m in MODELOS)}
</div>"""
    lista_ld = [{"@type": "ListItem", "position": i + 1, "url": f"{site}{_url(p)}", "name": p["nome"]} for i, p in enumerate(PLANILHAS)]
    lista_ld += [{"@type": "ListItem", "position": len(PLANILHAS) + i + 1, "url": m["link"], "name": f"Modelo Notion: {m['nome']}"} for i, m in enumerate(MODELOS)]
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Grátis para baixar</p>
<h1>Planilhas e modelos <span class="serif">grátis</span></h1>
<p>Planilhas prontas para organizar as finanças e o seu negócio. Baixe sem cadastro e use no Google Planilhas ou no Excel. Cada uma vem com uma aba que explica como usar.{" Tem também modelos para duplicar no Notion." if MODELOS else ""}</p>
{atalhos_modelos(tag="h2", base="")}
</div>
</section>
<section class="secao container ancora-modelos" id="planilhas">
<div class="cab-secao"><div><p class="eyebrow">Planilhas</p><h2>Modelos de planilhas: {len(PLANILHAS)} para baixar</h2></div></div>
<div class="posts">
{cards}
</div>
</section>
<section class="secao container ancora-modelos" id="notion">
{modelos}
<div class="acoes" style="justify-content:center;margin-top:{'36px' if MODELOS else '0'}">
<a class="btn btn-secundario" href="/comece-aqui/">Aprender planilhas do zero</a>
<a class="btn btn-secundario" href="/blog/">Ver os tutoriais</a>
</div>
</section>"""
    dados = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Planilhas e modelos grátis",
              "description": "Planilhas grátis para baixar: contas do mês, orçamento 50/30/20, cartão de crédito, reserva de emergência, estoque e fluxo de caixa.",
              "itemListElement": lista_ld}]
    return pagina("Planilhas e modelos grátis para baixar | Lais Raniele",
                  "Baixe grátis, sem cadastro, planilhas prontas para Google Planilhas e Excel: contas do mês, orçamento 50/30/20, cartão de crédito, reserva de emergência, estoque e fluxo de caixa.",
                  HUB_URL, conteudo, "gratis", dados=dados)
