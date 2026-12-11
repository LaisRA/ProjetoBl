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
{chamada_planilha()}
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


def planilha_gratis(pagina):
    linhas = [("Aluguel", "05/12", "Paga", "ok"), ("Conta de luz", "10/12", "Paga", "ok"),
              ("Conta de água", "12/12", "Vence logo", "logo"), ("Internet", "15/12", "A vencer", ""),
              ("Curso de inglês", "08/12", "Vencida", "vencida")]
    mini = "".join(f'<div class="lin {c}"><span>{e(a)}</span><span>{d}</span><b>{e(s)}</b></div>' for a, d, s, c in linhas)
    copia = ""
    if LINK_COPIA_SHEETS:
        copia = f'<a class="btn btn-secundario" href="{e(LINK_COPIA_SHEETS)}" rel="noopener" data-baixar="sheets">Fazer uma cópia no Google Planilhas</a>'
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Planilha grátis</p>
<h1>Controle de Contas do <span class="serif">Mês</span></h1>
<p>Baixe grátis a planilha que mostra o que você já pagou, o que vence logo e quanto sobra da renda. Sem cadastro, para Google Planilhas e Excel.</p>
</div>
</section>
<section class="secao container">
<div class="isca-grade">
<div class="isca-texto revela">
<h2>O que vem na planilha</h2>
<ul class="lista-check">
<li><b>Contas do mês:</b> digite a conta, o dia do vencimento e o valor. A data completa aparece sozinha.</li>
<li><b>Cores automáticas:</b> verde para paga, amarelo para o que vence em até 3 dias e vermelho para o que venceu.</li>
<li><b>Resumo no topo:</b> total das contas, quanto já pagou, quanto falta e quanto sobra da renda.</li>
<li><b>Gastos por categoria:</b> moradia, mercado, cartão e outras, com a porcentagem de cada uma.</li>
<li><b>Mês seguinte em 1 minuto:</b> duplique a aba, troque o mês e pronto.</li>
</ul>
<div class="mini-planilha" aria-hidden="true">
<div class="janela-topo"><i></i><i></i><i></i><span>contas_do_mes · Planilhas</span></div>
{mini}
</div>
</div>
<div class="isca-form revela">
<div class="form-email">
<h2>Baixe agora</h2>
<p class="miudo" style="margin:0 0 16px">Arquivo .xlsx, abre no Excel e no Google Planilhas. Para usar no Google, envie o arquivo para o seu Drive e abra com o Planilhas. É grátis, e a doação por Pix é opcional.</p>
<div class="botoes-baixar">
<a class="btn btn-principal" href="{ARQUIVO_PLANILHA}" download data-baixar="xlsx" data-abre-pix>Baixar a planilha grátis</a>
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
<a class="btn btn-secundario" href="{ARQUIVO_PLANILHA}" download data-baixar="xlsx-so-baixar">Só baixar</a>
</div>
<p class="miudo">Doação opcional, de qualquer valor. O botão de doar abre a minha página no BotaPix em outra aba, e o download começa aqui.</p>
</dialog>
</section>
<script>
(function(){{
  var arq="{ARQUIVO_PLANILHA}", m=document.getElementById('modal-pix'), nome='planilha-controle-de-contas-do-mes';
  function ev(n,p){{if(window.gtag)window.gtag('event',n,p||{{}})}}
  function fechar(){{if(m&&m.open)m.close()}}
  var abre=document.querySelector('[data-abre-pix]');
  if(abre)abre.addEventListener('click',function(x){{
    if(m&&m.showModal){{x.preventDefault();ev('popup_pix_aberto');m.showModal()}}
    else ev('file_download',{{file_name:nome,origem:'xlsx'}})}});
  var d=document.querySelector('[data-doar]');
  if(d)d.addEventListener('click',function(){{
    ev('doacao_pix_clique');ev('file_download',{{file_name:nome,origem:'xlsx-doou'}});
    var a=document.createElement('a');a.href=arq;a.setAttribute('download','');document.body.appendChild(a);a.click();a.remove();fechar()}});
  var so=document.querySelector('[data-baixar="xlsx-so-baixar"]');
  if(so)so.addEventListener('click',function(){{ev('file_download',{{file_name:nome,origem:'xlsx-so-baixar'}});setTimeout(fechar,150)}});
  var sh=document.querySelector('[data-baixar="sheets"]');
  if(sh)sh.addEventListener('click',function(){{ev('file_download',{{file_name:nome,origem:'sheets'}})}});
  if(m){{m.querySelector('[data-fechar]').addEventListener('click',fechar);
    m.addEventListener('click',function(x){{if(x.target===m)fechar()}})}}
}})();
</script>"""
    return pagina("Planilha grátis de Controle de Contas do Mês | Lais Raniele",
                  "Baixe grátis, sem cadastro, a planilha de controle de contas do mês: vencimentos com cores automáticas, total pago, quanto falta e quanto sobra. Para Google Planilhas e Excel.",
                  "/planilha-gratis/", conteudo, "comece")
