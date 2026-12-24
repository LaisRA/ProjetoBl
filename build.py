#!/usr/bin/env python3
"""Gera o site estático da Lais Raniele na pasta dist/ (pronto para o GitHub Pages).

Uso:  python3 build.py
Posts: edite posts.json (cada post tem seus blocos de texto, no mesmo formato do site antigo).
"""
import html, json, os, shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DIST = RAIZ / "dist"
SITE = "https://laisraniele.com.br"
WORKSPACE = "https://sharegoogleworkspace.advocate.impact.com/mzZ2zF7"
WHATS = "https://wa.me/5537999046824"
WHATS_CUPOM = WHATS + "?text=Ol%C3%A1%20Lais!%20Quero%20um%20c%C3%B3digo%20promocional%20do%20Google%20Workspace."
YOUTUBE = "https://www.youtube.com/@laisranieletech"
INSTAGRAM = "https://www.instagram.com/laisdeanjos/"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
CATEGORIAS = ["Gestão Financeira", "Automação Comercial", "IA & Google", "Google Workspace"]
# Página de cada categoria em /blog/<slug>/: endereço, título do Google, descrição e texto de abertura
PAGINAS_CATEGORIA = {
    "Gestão Financeira": ("gestao-financeira", "Planilhas de finanças pessoais e controle de gastos",
                          "Tutoriais de gestão financeira no Google Planilhas: controle de gastos, contas a pagar, planilha financeira automática e IA para analisar seu dinheiro.",
                          "Planilhas para organizar o dinheiro da casa e do negócio: controle de gastos, contas a pagar, planilhas automáticas e IA para mostrar onde cortar."),
    "Automação Comercial": ("automacao-comercial", "Automação para vendas e pequenos negócios com Google",
                            "Tutoriais de automação comercial com ferramentas Google: formulário de pedidos, CRM no Google Sheets, propostas em PDF, Gems e Google Trends.",
                            "Ferramentas grátis do Google para vender mais e perder menos tempo: pedidos, CRM, propostas automáticas, atendimento com IA e pesquisa de demanda."),
    "IA & Google": ("ia-e-google", "Gemini e IA do Google: tutoriais passo a passo",
                    "Tutoriais de Gemini e das IAs do Google em português: currículo, apresentações, mensagens, Antigravity, Google Flow e Gemini nas Planilhas.",
                    "Como usar o Gemini e as outras IAs do Google no dia a dia, com pedidos prontos para copiar: currículo, apresentações, mensagens, vídeos e planilhas."),
    "Google Workspace": ("google-workspace", "Google Planilhas, Docs, Drive e Gmail: tutoriais",
                         "Tutoriais de Google Planilhas, Google Docs, Drive e Gmail para iniciantes: lista suspensa, sumário automático, recuperar arquivos, assinatura e mais.",
                         "O básico bem explicado de Google Planilhas, Docs, Drive e Gmail: fórmulas, sumário, recuperar arquivos, liberar espaço, assinatura e e-mail profissional."),
}


def url_categoria(cat):
    return f"/blog/{PAGINAS_CATEGORIA[cat][0]}/"

e = html.escape


import paginas_extra


def data_br(iso):
    a, m, d = iso.split("-")
    return f"{int(d):02d} {MESES[int(m) - 1]} {a}"


import re

def rico(texto):
    """**negrito**, `código` e [rótulo](https://...) com o resto escapado."""
    partes = re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?://[^)\s]+\)|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))", texto)
    saida = []
    for s in partes:
        if s.startswith("**") and s.endswith("**") and len(s) > 4:
            saida.append(f"<strong>{rico(s[2:-2])}</strong>")
        elif s.startswith("*") and s.endswith("*") and len(s) > 2 and not s.startswith("**"):
            saida.append(f"<em>{rico(s[1:-1])}</em>")
        elif s.startswith("`") and s.endswith("`") and len(s) > 2:
            saida.append(f'<code translate="no">{e(s[1:-1])}</code>')
        else:
            m = re.fullmatch(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", s)
            if m:
                ext = "" if m[2].startswith(SITE) else ' rel="noopener"'
                saida.append(f'<a href="{e(m[2])}"{ext}>{e(m[1])}</a>')
            else:
                saida.append(e(s))
    return "".join(saida)


def bloco(b):
    tipo = b["tipo"]
    if tipo == "paragrafo":
        return f"<p>{rico(b['texto'])}</p>"
    if tipo == "subtitulo":
        return f"<h2>{rico(b['texto'])}</h2>"
    if tipo == "lista":
        tag = "ol" if b.get("ordenada") else "ul"
        return f"<{tag}>" + "".join(f"<li>{rico(i)}</li>" for i in b["itens"]) + f"</{tag}>"
    if tipo == "codigo":
        cab = f"<span>{e(b.get('titulo') or '')}</span><span>{e(b['linguagem'])}</span>"
        return f'<figure class="codigo"><figcaption>{cab}</figcaption><pre translate="no"><code>{e(b["conteudo"].strip(chr(10)))}</code></pre></figure>'
    if tipo == "dica":
        return f'<aside class="aviso"><h3>{rico(b["titulo"])}</h3><p>{rico(b["texto"])}</p></aside>'
    if tipo == "cta":
        rel = "sponsored noopener" if "impact.com" in b["link"] else "noopener"
        return (f'<div class="chamada"><h3>{rico(b["titulo"])}</h3><p>{rico(b["texto"])}</p>'
                f'<a class="btn btn-principal" href="{e(b["link"])}" rel="{rel}">{e(b["textoBotao"])}</a></div>')
    if tipo == "imagem":
        src = b["src"]
        menor = src.replace(".webp", "-640.webp")
        srcset = f' srcset="{e(menor)} 640w, {e(src)} {b["largura"]}w" sizes="(max-width: 760px) calc(100vw - 48px), 712px"' if (RAIZ / menor.lstrip("/")).exists() else ""
        leg = f"<figcaption>{rico(b['legenda'])}</figcaption>" if b.get("legenda") else ""
        return (f'<figure class="print"><img src="{e(src)}"{srcset} alt="{e(b["alt"])}" width="{b["largura"]}" height="{b["altura"]}" '
                f'loading="lazy" decoding="async">{leg}</figure>')
    raise ValueError("tipo de bloco desconhecido: " + tipo)


def foto_html():
    for nome in ("lais.webp", "lais.jpg", "lais.png"):
        if (RAIZ / "assets" / nome).exists():
            return f'<img src="/assets/{nome}" alt="Lais Raniele" width="300" height="360">'
    return None


def ilustracao():
    linhas = [("Mercado", "R$ 640", "62%", ".2s"), ("Contas", "R$ 920", "88%", ".35s"), ("Lazer", "R$ 180", "28%", ".5s"), ("Estudos", "R$ 95", "16%", ".65s")]
    celulas = "".join(f'<div class="celula"><span>{n}</span><span class="barra"><i style="--w:{w};--d:{d}"></i></span><b>{v}</b></div>' for n, v, w, d in linhas)
    return f"""<div class="janela" aria-hidden="true">
<div class="janela-topo"><i></i><i></i><i></i><span>financas_2027 · Planilhas</span></div>
<div class="barra-formula"><b>fx</b><span data-digita>=AI("classifique meus gastos")</span><em class="cursor"></em></div>
<div class="celulas">{celulas}</div>
<div class="selo">Pronto em segundos, com IA</div>
</div>"""


def lado_visual():
    foto = foto_html()
    return f'<div class="foto">{foto}</div>' if foto else ilustracao()


ICONE_LUA = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z"/></svg>'
SETA = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def capa_og(slug=None):
    """Imagem de compartilhamento: a capa do post (assets/og/<slug>.jpg) ou a capa geral do site."""
    for nome in ([f"og/{slug}.jpg"] if slug else []) + ["og/site.jpg", "og-image.jpg"]:
        if (RAIZ / "assets" / nome).exists():
            return f"{SITE}/assets/{nome}"
    return None


def og_imagem(imagem=None, alt=""):
    imagem = imagem or capa_og()
    if not imagem:
        return ""
    tags = f'<meta property="og:image" content="{e(imagem)}">\n'
    if "/assets/og/" in imagem:
        tags += '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    if alt:
        tags += f'<meta property="og:image:alt" content="{e(alt)}">\n'
    return tags + '<meta name="twitter:card" content="summary_large_image">\n'


def json_ld(dados):
    """Dados estruturados (schema.org) em JSON-LD, seguros para ir dentro de <script>."""
    texto = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + texto.replace("</", "<\\/") + "</script>\n"


AUTORA = {
    "@type": "Person",
    "@id": f"{SITE}/#lais",
    "name": "Lais Raniele",
    "url": f"{SITE}/sobre/",
    "jobTitle": "Criadora de conteúdo de tecnologia e produtividade",
    "description": "Criadora do canal @laisranieletech e do blog laisraniele.com.br, com tutoriais de Google Planilhas, Docs, Drive, Gmail e Gemini para iniciantes.",
    "sameAs": [YOUTUBE, INSTAGRAM],
}


def pagina(titulo, descricao, caminho, conteudo, atual="", tipo="website", imagem=None, dados=None, extra="", robots=None):
    url = SITE + caminho
    def item(href, nome, chave):
        cur = ' aria-current="page"' if atual == chave else ""
        return f'<a href="{href}"{cur}>{nome}</a>'
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<meta name="author" content="Lais Raniele">
<meta name="theme-color" content="#F8F7F5">
{f'<meta name="robots" content="{robots}">' if robots else f'<meta name="robots" content="max-image-preview:large">{chr(10)}<link rel="canonical" href="{url}">'}
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Lais Raniele">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:url" content="{url}">
{og_imagem(imagem, titulo)}{extra}{"".join(json_ld(d) for d in (dados or []))}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<script>if(location.hash.indexOf('#/')===0){{location.replace(location.hash.slice(1)||'/')}}document.documentElement.classList.add('js');try{{var t=localStorage.getItem('tema');if(t==='escuro'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.setAttribute('data-tema','escuro')}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Instrument+Serif:ital@1&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4378478680503055" crossorigin="anonymous"></script>
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo">
<div class="container">
<a class="marca" href="/"><b>Lais Raniele</b><span>a IA pode ser fácil</span></a>
<nav class="menu" aria-label="Menu principal">
{item("/", "Início", "inicio")}
{item("/comece-aqui/", "Comece aqui", "comece")}
{item("/planilhas-e-modelos-gratis/", "Grátis", "gratis")}
{item("/blog/", "Blog", "blog")}
{item("/sobre/", "Sobre mim", "sobre")}
<button class="btn-icone" type="button" data-tema-botao aria-label="Modo escuro">{ICONE_LUA}</button>
</nav>
</div>
</header>
<main id="conteudo">
{conteudo}
</main>
<footer class="rodape">
<div class="container">
<span class="legenda">porque a tecnologia pode sim ser fácil!</span>
<nav aria-label="Rodapé">
<a href="/blog/">Blog</a>
<a href="/comece-aqui/">Comece aqui</a>
<a href="/planilhas-e-modelos-gratis/">Planilhas e modelos grátis</a>
<a href="/sobre/">Sobre mim</a>
<a href="/privacidade/">Privacidade</a>
<a href="{YOUTUBE}" rel="noopener">YouTube</a>
<a href="{INSTAGRAM}" rel="noopener">Instagram</a>
<a href="{WHATS}" rel="noopener">WhatsApp</a>
</nav>
<small>© 2026 Lais Raniele · laisraniele.com.br</small>
</div>
</footer>
<div class="cookies" data-cookies hidden role="dialog" aria-label="Aviso de cookies">
<p>Usamos cookies de medição (Google Analytics) para melhorar os tutoriais. Leia a <a href="/privacidade/">Política de Privacidade</a>.</p>
<button class="btn btn-secundario" type="button" data-cookies-escolha="essenciais">Apenas essenciais</button>
<button class="btn btn-principal" type="button" data-cookies-escolha="aceito">Aceitar</button>
</div>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def titulo_google(p):
    """Título da aba e do Google: curto (o Google corta perto de 60 letras). O título grande do post continua o mesmo."""
    base = p.get("tituloSeo") or p["titulo"]
    return f"{base} | Lais Raniele" if len(base) <= 45 else base


def card_post(p, com_resumo=False):
    resumo = f'<p>{e(p["resumo"])}</p>' if com_resumo else ""
    return f"""<a class="post" href="/artigo/{p['slug']}/" data-cat="{e(p['cat'])}">
<div class="linha"><span class="etiqueta">{e(p['cat'])}</span><span class="meta">{data_br(p['data'])} · {p['min']} min</span></div>
<h3>{e(p['titulo'])}</h3>
{resumo}
<span class="ler">Ler post →</span>
</a>"""


def bloco_workspace(tag="h2"):
    return f"""<div class="cartao-largo">
<div>
<p class="eyebrow">Indicação oficial · Google Workspace</p>
<{tag} style="margin:0;font-size:32px;line-height:1.15;font-weight:800;letter-spacing:-.025em">Use o Workspace com Gemini no seu negócio</{tag}>
<p>E-mail com seu domínio, Drive, Planilhas, Docs e Gemini integrados. Tenho códigos promocionais exclusivos: me chame no WhatsApp para garantir o desconto.</p>
</div>
<div class="acoes">
<a class="btn btn-principal" href="{WORKSPACE}" rel="sponsored noopener">Conhecer o Workspace</a>
<a class="btn btn-suave" href="{WHATS_CUPOM}" rel="noopener">Pedir cupom no WhatsApp</a>
</div>
</div>"""


ECOSSISTEMA = [
    ["Gemini", "Planilhas", "Gmail", "Drive", "Docs", "Agenda", "Meet", "Forms"],
    ["Apps Script", "AI Studio", "Colab", "Workspace", "Trends", "Gems", "NotebookLM", "Looker Studio"],
    ["YouTube", "Sites", "Keep", "Chat", "Slides", "Tarefas", "Contatos", "Gemini"],
]


def faixas_ecossistema():
    linhas = []
    for i, nomes in enumerate(ECOSSISTEMA):
        itens = "".join(f"<span>{e(n)}</span>" for n in nomes) * 2  # repetido para o laço não ter emenda
        classe = "faixa volta" if i % 2 else "faixa"
        linhas.append(f'<div class="{classe}">{itens}</div>')
    return '<div class="ecossistema" aria-hidden="true">' + "".join(linhas) + "</div>"


TRILHAS = [
    ("IA &amp; Google", ["IA & Google"]),
    ("Planilhas &amp; Finanças", ["Gestão Financeira", "Google Workspace"]),
    ("Automação", ["Automação Comercial"]),
]


def home_trilhas(posts, ja_mostrados, por_trilha=4):
    """Blocos por trilha na Home: os posts mais novos de cada assunto, sem repetir os de cima."""
    colunas = []
    for nome, cats in TRILHAS:
        dela = [p for p in posts if p["cat"] in cats and p["slug"] not in ja_mostrados][:por_trilha]
        if not dela:
            continue
        itens = "".join(f'<li><a href="/artigo/{p["slug"]}/">{e(p["titulo"])}</a></li>' for p in dela)
        links = " · ".join(f'<a href="{url_categoria(c)}">{"Ver todos" if len(cats) == 1 else e(c)} →</a>' for c in cats)
        total = sum(1 for p in posts if p["cat"] in cats)
        colunas.append(f'<div class="trilha-bloco"><h3>{nome}</h3><p class="miudo">{total} posts</p><ul>{itens}</ul><p class="trilha-links">{links}</p></div>')
    return f"""<section class="secao container revela">
<div class="cab-secao"><div><p class="eyebrow">Por assunto</p><h2>Escolha sua <span class="serif">trilha</span></h2></div></div>
<div class="trilhas">
{"".join(colunas)}
</div>
</section>"""


def home(posts):
    ultimos = "\n".join(card_post(p) for p in posts[:6])
    trilhas = home_trilhas(posts, {p["slug"] for p in posts[:6]})
    conteudo = f"""<section class="abertura grade">
<span class="bolha b1" aria-hidden="true"></span><span class="bolha b2" aria-hidden="true"></span>
{faixas_ecossistema()}
<div class="container">
<p class="eyebrow entra">IA aplicada · Finanças · Automação Google</p>
<h1 class="entra" style="--d:.12s">A tecnologia pode sim ser <span class="serif palavra-destaque">fácil!<svg class="sublinha" viewBox="0 0 200 20" preserveAspectRatio="none" aria-hidden="true"><path d="M4 14 C 50 4, 120 4, 196 10"/></svg></span></h1>
<p class="lead entra" style="--d:.28s">Tutoriais práticos com fórmulas, prompts e scripts prontos para usar no Google Planilhas, Gmail e Gemini.</p>
<div class="acoes entra" style="justify-content:center;--d:.42s">
<a class="btn btn-principal" href="/blog/">Ler o blog {SETA}</a>
<a class="btn btn-secundario" href="#sobre">Conhecer a Lais</a>
</div>
</div>
</section>

{paginas_extra.secao_atalhos_home()}

<section class="secao container revela" id="sobre">
<div class="sobre-bloco">
{lado_visual()}
<div class="sobre-texto">
<p class="eyebrow">Sobre mim</p>
<h2>Olá! Eu sou a <span class="serif">Lais</span></h2>
<p>Transformo planilhas, automação comercial e Inteligência Artificial em ferramentas simples para organizar finanças, economizar tempo e gerar resultados reais, sem gastar fortunas com softwares pagos.</p>
<p>Por trás das telas, sou mãe de duas meninas, minha maior motivação para buscar produtividade de verdade.</p>
<div class="chips"><span class="chip">Gemini</span><span class="chip">Google Planilhas</span><span class="chip">Apps Script</span><span class="chip">AI Studio</span><span class="chip">Python</span></div>
<p><a href="/sobre/">Conhecer minha história →</a></p>
</div>
</div>
</section>

<section class="secao container revela">
{bloco_workspace()}
</section>

<!-- ESPAÇO RESERVADO: a nova seção da Lais entra aqui depois. -->

<section class="secao container revela">
<div class="cab-secao">
<div><p class="eyebrow">Do blog</p><h2>Últimos <span class="serif">posts</span></h2></div>
<a href="/blog/" style="font-weight:600;padding:12px 0">Ver todos no blog →</a>
</div>
<div class="posts" data-sequencia>
{ultimos}
</div>
</section>

{trilhas}

{paginas_extra.secao_gratis_home()}"""
    return pagina("Lais Raniele: IA, Gestão Financeira e Automação Google",
                  "Tutoriais práticos de IA, gestão financeira e automação no Google Planilhas, Gmail e Gemini, com fórmulas, prompts e scripts prontos.",
                  "/", conteudo, "inicio", dados=[
                      {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/",
                       "name": "Lais Raniele", "description": "Tutoriais de IA, Google Planilhas, Docs, Drive, Gmail e Gemini para iniciantes.",
                       "inLanguage": "pt-BR", "publisher": {"@id": f"{SITE}/#lais"}},
                      {"@context": "https://schema.org", **AUTORA}])


def blog(posts):
    cards = "\n".join(card_post(p, True) for p in posts)
    botoes = '<button type="button" data-filtro="Todos" aria-pressed="true">Todos</button>' + "".join(
        f'<button type="button" data-filtro="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in CATEGORIAS)
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Blog</p>
<h1>Tutoriais diretos ao <span class="serif">ponto</span></h1>
<p>Guias com fórmulas, prompts validados e scripts prontos para copiar no Google Sheets, Docs, Forms, Gmail e Gemini.</p>
</div>
</section>
<section class="container">
<div class="filtros">
<label class="busca"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
<input type="search" data-busca placeholder="Buscar tutorial, fórmula ou script" aria-label="Buscar posts"></label>
<div class="cats" role="group" aria-label="Filtrar por categoria">{botoes}</div>
</div>
<nav class="temas" aria-label="Temas do blog">Ver por tema: {" · ".join(f'<a href="{url_categoria(c)}">{e(c)}</a>' for c in CATEGORIAS)}</nav>
<p class="contagem" data-contagem aria-live="polite"></p>
<div class="posts" data-lista-posts data-sequencia>
{cards}
</div>
<p class="vazio" data-vazio hidden>Nenhum post encontrado. Tente outra palavra.</p>
</section>"""
    return pagina("Blog de tutoriais: Google Planilhas, Gemini e IA | Lais Raniele",
                  "Tutoriais passo a passo de Google Planilhas, Docs, Drive, Gmail e Gemini para iniciantes, com fórmulas, prompts e scripts prontos para copiar.",
                  "/blog/", conteudo, "blog", dados=[lista_ld("Blog Lais Raniele", "/blog/", posts)])


def lista_ld(nome, caminho, posts):
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": nome, "url": SITE + caminho, "inLanguage": "pt-BR",
            "mainEntity": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/artigo/{p['slug']}/", "name": p["titulo"]} for i, p in enumerate(posts)]}}


def pagina_categoria(cat, posts):
    slug, titulo, descricao, intro = PAGINAS_CATEGORIA[cat]
    dela = [p for p in posts if p["cat"] == cat]
    cards = "\n".join(card_post(p, True) for p in dela)
    outras = " · ".join(f'<a href="{url_categoria(c)}">{e(c)}</a>' for c in CATEGORIAS if c != cat)
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<nav class="trilha" aria-label="Você está em"><a href="/">Início</a> › <a href="/blog/">Blog</a> › <span>{e(cat)}</span></nav>
<p class="eyebrow">{len(dela)} tutoriais</p>
<h1>{e(cat)}</h1>
<p>{e(intro)}</p>
</div>
</section>
<section class="container">
<div class="posts" data-sequencia>
{cards}
</div>
<nav class="temas" aria-label="Outros temas">Outros temas: {outras} · <a href="/blog/">Todos os posts</a></nav>
</section>"""
    caminho = url_categoria(cat)
    migalhas = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
        {"@type": "ListItem", "position": 3, "name": cat, "item": SITE + caminho}]}
    return pagina(titulo if len(titulo) > 45 else f"{titulo} | Lais Raniele", descricao, caminho, conteudo, "blog", dados=[lista_ld(cat, caminho, dela), migalhas])


def ancora(texto):
    """Transforma um subtítulo em id de âncora (sem acento, com hífens)."""
    import unicodedata
    t = unicodedata.normalize("NFKD", re.sub(r"[*`]", "", texto)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60]


def iso(data):
    return f"{data}T08:00:00-03:00"


def miniatura_video(vid):
    return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"


_CAPITULOS = None


def segundos(tempo):
    """Converte "MM:SS" ou "H:MM:SS" em segundos."""
    s = 0
    for parte in tempo.strip().split(":"):
        s = s * 60 + int(parte)
    return s


def dados_capitulos(vid):
    """Duração e capítulos (momentos-chave) do vídeo, tirados da descrição no YouTube (capitulos.json)."""
    global _CAPITULOS
    if _CAPITULOS is None:
        arq = RAIZ / "capitulos.json"
        _CAPITULOS = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    info = _CAPITULOS.get(vid)
    if not info:
        return {}
    extra = {}
    total = segundos(info["duracao"]) if info.get("duracao") else None
    if total:
        m, s = divmod(total, 60)
        h, m = divmod(m, 60)
        extra["duration"] = "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + f"{s}S"
    caps = info.get("capitulos") or []
    clips = []
    for i, (tempo, nome) in enumerate(caps):
        ini = segundos(tempo)
        fim = segundos(caps[i + 1][0]) if i + 1 < len(caps) else total
        clip = {"@type": "Clip", "name": nome, "startOffset": ini,
                "url": f"https://www.youtube.com/watch?v={vid}&t={ini}s"}
        if fim and fim > ini:
            clip["endOffset"] = fim
        clips.append(clip)
    if clips:
        extra["hasPart"] = clips
    return extra


def texto_puro(t):
    """Tira a marcação **, ` e [rótulo](link) para usar o texto em dados estruturados."""
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1", t)
    return re.sub(r"\*\*|`|(?<![\w*])\*(?=\S)|(?<=\S)\*(?![\w*])", "", t)


def relacionados(p, posts):
    """Até 3 posts da mesma categoria (os mais recentes), completando com os mais recentes do blog."""
    outros = [x for x in posts if x["slug"] != p["slug"]]
    mesmos = [x for x in outros if x["cat"] == p["cat"]]
    lista = (mesmos + [x for x in outros if x not in mesmos])[:3]
    if not lista:
        return ""
    itens = "".join(f'<li><a href="/artigo/{x["slug"]}/">{e(x["titulo"])}</a></li>' for x in lista)
    return f'<aside class="relacionados" aria-labelledby="leia-tambem"><h2 id="leia-tambem">Leia também</h2><ul>{itens}</ul></aside>'


def artigo(p, anterior, proximo, posts=()):
    blocos = p.get("blocos", [])
    partes = []
    titulos = []
    for b in blocos:
        if b["tipo"] == "subtitulo":
            i = ancora(b["texto"])
            titulos.append((i, b["texto"]))
            partes.append(f'<h2 id="{i}">{rico(b["texto"])}</h2>')
        else:
            partes.append(bloco(b))
    faq = p.get("faq") or []
    if faq:
        titulos.append(("perguntas-frequentes", "Perguntas frequentes"))
        partes.append('<section class="faq" aria-labelledby="perguntas-frequentes"><h2 id="perguntas-frequentes">Perguntas frequentes</h2>'
                      + "".join(f'<h3>{rico(f["pergunta"])}</h3><p>{rico(f["resposta"])}</p>' for f in faq) + "</section>")
    corpo = "\n".join(partes)
    sumario = ""
    if len(titulos) >= 4:
        sumario = ('<nav class="sumario" aria-label="Neste post"><p>Neste post</p><ol>'
                   + "".join(f'<li><a href="#{i}">{rico(t)}</a></li>' for i, t in titulos) + "</ol></nav>")
    resposta = ""
    if p.get("respostaCurta"):
        resposta = f'<div class="resposta-curta"><p class="rotulo">Resposta rápida</p><p>{rico(p["respostaCurta"])}</p></div>'
    url = f"{SITE}/artigo/{p['slug']}/"
    vid = (p.get("youtubeId") or "").strip()
    video = ""
    if vid:
        classe_video = "video vertical" if p.get("videoVertical") else "video"
        video = (f'<div class="{classe_video}"><iframe src="https://www.youtube-nocookie.com/embed/{e(vid)}" title="Vídeo: {e(p["titulo"])}" '
                 'allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe></div>'
                 f'<div class="inscreva"><p>Gostou do vídeo? <b>Inscreva-se no canal @laisranieletech</b> para ver os próximos tutoriais.</p>'
                 f'<a class="btn btn-principal" href="{YOUTUBE}?sub_confirmation=1" rel="noopener">Inscrever-se no canal</a>'
                 f'<a class="btn btn-suave" href="https://www.youtube.com/watch?v={e(vid)}" rel="noopener">Assistir no YouTube</a></div>')
    modelo = ""
    if p.get("linkTemplate"):
        itens = "".join(f"<li>{rico(i)}</li>" for i in p.get("itensTemplate", []))
        modelo = (f'<div class="chamada"><h3>{e(p.get("tituloTemplate") or "Modelo pronto para copiar")}</h3>'
                  f'<p>{rico(p.get("descricaoTemplate") or "")}</p>' + (f"<ul>{itens}</ul>" if itens else "")
                  + f'<a class="btn btn-principal" href="{e(p["linkTemplate"])}" rel="noopener">Abrir o modelo</a></div>')
    nav = ""
    if anterior or proximo:
        a = f'<a href="/artigo/{anterior["slug"]}/"><small>← Post anterior</small>{e(anterior["titulo"])}</a>' if anterior else ""
        b = f'<a class="prox" href="/artigo/{proximo["slug"]}/"><small>Próximo post →</small>{e(proximo["titulo"])}</a>' if proximo else ""
        nav = f'<nav class="navegar" aria-label="Outros posts">{a}{b}</nav>'
    atualizado = p.get("atualizado") or p["data"]
    datas = f'<time datetime="{p["data"]}">{data_br(p["data"])}</time>'
    if atualizado != p["data"]:
        datas += f' · atualizado em <time datetime="{atualizado}">{data_br(atualizado)}</time>'
    conteudo = f"""<div class="progresso" aria-hidden="true"></div>
<article class="artigo">
<nav class="trilha" aria-label="Você está em"><a href="/">Início</a> › <a href="/blog/">Blog</a> › <a href="{url_categoria(p['cat'])}">{e(p['cat'])}</a></nav>
<span class="etiqueta">{e(p['cat'])}</span>
<h1>{e(p['titulo'])}</h1>
<p class="resumo">{e(p['resumo'])}</p>
<p class="info">Por <a href="/sobre/" rel="author">Lais Raniele</a> · {datas} · {p['min']} min de leitura</p>
{resposta}
{video}
{sumario}
<div class="corpo">
{corpo}
{modelo}
</div>
{paginas_extra.cartao_produto()}
{paginas_extra.cartao_pix()}
{paginas_extra.cartao_gratis_post()}
<div style="margin-top:48px">{bloco_workspace("h3")}</div>
{relacionados(p, posts)}
{nav}
</article>"""
    imagem = capa_og(p["slug"]) or (miniatura_video(vid) if vid else None)
    imagens = [i for i in (imagem, miniatura_video(vid) if vid else None) if i]
    imagens += [SITE + b["src"] for b in blocos if b["tipo"] == "imagem"][:3]
    post_ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": p["titulo"],
        "description": p["resumo"],
        "inLanguage": "pt-BR",
        "datePublished": iso(p["data"]),
        "dateModified": iso(atualizado),
        "author": AUTORA,
        "publisher": {"@type": "Person", "@id": f"{SITE}/#lais", "name": "Lais Raniele", "url": f"{SITE}/sobre/"},
        "mainEntityOfPage": url,
        "url": url,
        "image": imagens,
        "articleSection": p["cat"],
    }
    if p.get("palavras"):
        post_ld["keywords"] = ", ".join(p["palavras"])
    dados = [post_ld, {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["cat"], "item": SITE + url_categoria(p["cat"])},
            {"@type": "ListItem", "position": 4, "name": p["titulo"], "item": url},
        ],
    }]
    if vid:
        dados.append({
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "name": p.get("tituloVideo") or p["titulo"],
            "description": p["resumo"],
            "thumbnailUrl": [miniatura_video(vid)],
            "uploadDate": iso(p.get("dataVideo") or p["data"]),
            "embedUrl": f"https://www.youtube.com/embed/{vid}",
            "url": f"https://www.youtube.com/watch?v={vid}",
            "inLanguage": "pt-BR",
            "author": {"@id": f"{SITE}/#lais"},
            **dados_capitulos(vid),
        })
    if faq:
        dados.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": texto_puro(f["pergunta"]),
                            "acceptedAnswer": {"@type": "Answer", "text": texto_puro(f["resposta"])}} for f in faq],
        })
    extra = (f'<meta property="article:published_time" content="{iso(p["data"])}">\n'
             f'<meta property="article:modified_time" content="{iso(atualizado)}">\n'
             '<meta property="article:author" content="Lais Raniele">\n')
    return pagina(titulo_google(p), p.get("descricaoSeo") or p["resumo"], f"/artigo/{p['slug']}/", conteudo, "blog",
                  tipo="article", imagem=imagem, dados=dados, extra=extra)


def sobre():
    projetos = [
        ("planilhalab02.vercel.app", "Planilha Lab", "Aplicativo web interativo com trilhas organizadas de aulas gratuitas de Excel, do básico ao avançado.", "https://planilhalab02.vercel.app/", "Acessar aplicativo"),
        ("Educação & Prática", "Trilhas da Informática", "Plataforma educacional voltada para Informática, Excel e Inteligência Artificial na prática.", "/blog/", "Explorar conteúdos no blog"),
        ("@laisranieletech", "Blog & Canal Lais Raniele", "Tutoriais passo a passo sobre gestão financeira, automação comercial, Google Trends e como usar o Gemini para trabalhar melhor e gerar renda.", YOUTUBE, "Assistir no YouTube"),
        ("Python · Apps Script · Web", "Automações & Experimentos com IA", "Fluxos criativos, scripts em Python e sistemas web leves criados para facilitar a rotina de quem empreende ou cria conteúdo.", "/blog/", "Ver tutoriais e scripts prontos"),
    ]
    cards = "\n".join(f"""<a class="post" href="{href}">
<span class="meta">{e(rot)}</span>
<h3>{e(t)}</h3>
<p>{e(d)}</p>
<span class="ler">{e(cta)} →</span>
</a>""" for rot, t, d, href, cta in projetos)
    conteudo = f"""<section class="cab-pagina grade" style="border-top:1px solid var(--grade);border-bottom:1px solid var(--grade)">
<div class="container entra">
<p class="eyebrow">Afiliada Google Workspace · Google Fan Girl</p>
<h1>Olá! Eu sou a <span class="serif">Lais Raniele</span></h1>
<p>Transformo planilhas, automação comercial e Inteligência Artificial em ferramentas simples para organizar finanças, economizar tempo e gerar resultados reais, sem precisar gastar fortunas com softwares pagos.</p>
</div>
</section>

<section class="secao container revela">
<div class="sobre-bloco">
{lado_visual()}
<div class="sobre-texto">
<p class="eyebrow">Minha história</p>
<h2>Tecnologia na prática, do zero ao <span class="serif">resultado</span></h2>
<p>Sou criadora de conteúdo, entusiasta de tecnologia e apaixonada por resolver problemas reais com ferramentas digitais. No meu canal do YouTube e aqui no <strong>laisraniele.com.br</strong>, compartilho tutoriais práticos de <strong>gestão financeira, automação comercial, Excel, Google Planilhas e Inteligência Artificial</strong>.</p>
<p>Minha filosofia é simples: você não precisa de um computador superpotente nem de assinaturas caras para criar projetos incríveis. Eu mesma construo sistemas, automações em Python e aplicativos web usando ferramentas gratuitas e o poder da nuvem, do <strong>Google AI Studio</strong> e <strong>Google Colab</strong> ao <strong>GitHub Pages</strong> e <strong>Vercel</strong>.</p>
<p>Por trás das telas, também sou mãe de duas meninas, minha maior motivação para buscar produtividade de verdade, aquela que libera tempo para viver o que importa.</p>
<div class="chips"><span class="chip">Google Workspace</span><span class="chip">Gemini</span><span class="chip">AI Studio</span><span class="chip">Colab</span><span class="chip">Apps Script</span><span class="chip">Python</span><span class="chip">GitHub Pages</span><span class="chip">Vercel</span></div>
</div>
</div>
</section>

<section class="secao container revela">
<div class="texto-longo">
<p class="eyebrow">Google Fan Girl · Afiliada oficial Google Workspace</p>
<h2>Sim, eu sou fã de carteirinha do ecossistema <span class="serif">Google</span></h2>
<p>Se tem inovação do Google, eu já estou testando. Do <strong>Gemini</strong> e <strong>Google AI Studio</strong> ao <strong>Google Planilhas</strong> e <strong>Google Trends</strong>, vivo explorando como conectar essas ferramentas para automatizar tarefas e multiplicar resultados.</p>
<p>Como <strong>afiliada oficial do Google Workspace</strong>, ajudo profissionais, freelancers e negócios a saírem do amadorismo e estruturarem sua rotina com:</p>
<ul style="color:var(--texto2)">
<li>E-mail profissional e agenda integrada;</li>
<li>Planilhas inteligentes e colaboração em tempo real no Drive;</li>
<li>Produtividade turbinada com Inteligência Artificial integrada ao dia a dia.</li>
</ul>
</div>
<div style="margin-top:28px">{bloco_workspace("h3")}</div>
</section>

<section class="secao container revela">
<p class="eyebrow">Projetos reais</p>
<h2>O que eu <span class="serif">construo</span></h2>
<p style="color:var(--texto2);max-width:640px">Aplicativos, plataformas, tutoriais e automações feitos na nuvem com foco em utilidade real no dia a dia.</p>
<div class="projetos" data-sequencia>
{cards}
</div>
</section>

<section class="secao container revela" style="text-align:center">
<p class="eyebrow">Vamos conversar</p>
<h2>Vamos construir algo <span class="serif">inteligente</span> juntos?</h2>
<p style="color:var(--texto2);max-width:620px;margin:14px auto 24px">Seja para profissionalizar sua empresa com o Google Workspace, aprender planilhas sem complicação ou descobrir como usar a IA a seu favor, você está no lugar certo.</p>
<div class="acoes" style="justify-content:center">
<a class="btn btn-principal" href="{YOUTUBE}" rel="noopener">YouTube</a>
<a class="btn btn-secundario" href="/blog/">Blog</a>
<a class="btn btn-secundario" href="{WHATS}" rel="noopener">WhatsApp</a>
</div>
</section>"""
    return pagina("Sobre mim | Lais Raniele", "Conheça a Lais Raniele: criadora de conteúdo, afiliada Google Workspace e entusiasta de IA aplicada a finanças e automação.",
                  "/sobre/", conteudo, "sobre", tipo="profile",
                  dados=[{"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": AUTORA}])


def privacidade():
    corpo = (RAIZ / "content" / "_privacidade.html").read_text(encoding="utf-8")
    conteudo = f"""<article class="artigo">
<span class="etiqueta">LGPD &amp; Transparência</span>
<h1>Política de Privacidade e Cookies</h1>
<p class="info">Última atualização: 23 de novembro de 2026 · laisraniele.com.br</p>
<div class="corpo">
{corpo}
</div>
</article>"""
    return pagina("Política de Privacidade e Cookies | Lais Raniele", "Como o site laisraniele.com.br trata seus dados, cookies e links de afiliados, conforme a LGPD.",
                  "/privacidade/", conteudo)


def nao_encontrada():
    conteudo = """<section class="abertura grade"><div class="container">
<p class="eyebrow">Erro 404</p>
<h1>Página não <span class="serif">encontrada</span></h1>
<p class="lead">O endereço pode ter mudado. Os tutoriais estão todos no blog.</p>
<script>if(location.pathname.indexOf('/prompts/')===0||location.pathname.indexOf('/hub-de-prompts/')===0)location.replace('/blog/')</script>
<div class="acoes" style="justify-content:center"><a class="btn btn-principal" href="/blog/">Ir para o blog</a><a class="btn btn-secundario" href="/">Início</a></div>
</div></section>"""
    return pagina("Página não encontrada | Lais Raniele", "Página não encontrada.", "/404.html", conteudo, robots="noindex")


# Endereços do site antigo que continuam funcionando
REDIRECIONA = {"sobre-mim": "/sobre/", "politica-de-privacidade": "/privacidade/", "prompts": "/blog/", "hub-de-prompts": "/blog/", "home": "/"}


def redirecionamento(destino):
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Lais Raniele</title>'
            f'<link rel="canonical" href="{SITE}{destino}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={destino}"><script>location.replace("{destino}")</script></head>'
            f'<body><a href="{destino}">Continuar</a></body></html>\n')


def llms(posts):
    """Resumo do site para assistentes de IA (padrão llms.txt): quem escreve, sobre o quê e os posts."""
    linhas = ["# Lais Raniele", "",
              "> Blog de tecnologia e produtividade em português do Brasil, para iniciantes: tutoriais passo a passo de "
              "Google Planilhas, Google Docs, Google Apresentações, Google Forms, Drive, Gmail, Gemini e outras ferramentas de IA do Google. "
              "Cada post acompanha um vídeo do canal @laisranieletech no YouTube.", "",
              "Autora: Lais Raniele, criadora do canal @laisranieletech e afiliada do Google Workspace. "
              f"Sobre: {SITE}/sobre/ · YouTube: {YOUTUBE}", ""]
    for cat in CATEGORIAS:
        dela = [p for p in posts if p["cat"] == cat]
        if dela:
            linhas += [f"## {cat}", ""] + [f"- [{p['titulo']}]({SITE}/artigo/{p['slug']}/): {p['resumo']}" for p in dela] + [""]
    return "\n".join(linhas)


def gravar(caminho, texto):
    destino = DIST / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")


def main():
    posts = json.loads((RAIZ / "posts.json").read_text(encoding="utf-8"))
    posts.sort(key=lambda p: p["data"], reverse=True)
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(RAIZ / "assets", DIST / "assets")
    if (RAIZ / "downloads").exists():
        shutil.copytree(RAIZ / "downloads", DIST / "downloads")
    # Páginas prontas com visual próprio (ex.: páginas de venda): cada pasta em paginas/ vira /nome-da-pasta/
    pasta_paginas = RAIZ / "paginas"
    paginas_soltas = sorted(d.name for d in pasta_paginas.iterdir() if d.is_dir()) if pasta_paginas.exists() else []
    for nome in paginas_soltas:
        shutil.copytree(pasta_paginas / nome, DIST / nome)
    gravar("index.html", home(posts))
    gravar("blog/index.html", blog(posts))
    gravar("sobre/index.html", sobre())
    gravar("comece-aqui/index.html", paginas_extra.comece_aqui(posts, pagina, card_post, SITE))
    paginas_planilha = paginas_extra.planilhas_gratis(pagina)
    gravar("planilhas-e-modelos-gratis/index.html", paginas_extra.hub(pagina, SITE))
    for caminho, html_planilha, _ in paginas_planilha:
        gravar(caminho, html_planilha)
    for cat in CATEGORIAS:
        if any(p["cat"] == cat for p in posts):
            gravar(url_categoria(cat).strip("/") + "/index.html", pagina_categoria(cat, posts))
    gravar("privacidade/index.html", privacidade())
    gravar("404.html", nao_encontrada())
    for antigo, novo in REDIRECIONA.items():
        gravar(f"{antigo}/index.html", redirecionamento(novo))
    for i, p in enumerate(posts):
        anterior = posts[i + 1] if i + 1 < len(posts) else None
        proximo = posts[i - 1] if i > 0 else None
        gravar(f"artigo/{p['slug']}/index.html", artigo(p, anterior, proximo, posts))
    recente = max((p.get("atualizado") or p["data"]) for p in posts) if posts else None
    urls = [("/", recente), ("/blog/", recente), ("/comece-aqui/", recente), ("/planilhas-e-modelos-gratis/", None), ("/sobre/", None), ("/privacidade/", None)] + [
        (url_categoria(c), max(p.get("atualizado") or p["data"] for p in posts if p["cat"] == c)) for c in CATEGORIAS if any(p["cat"] == c for p in posts)] + [(u, None) for _, _, u in paginas_planilha] + [(f"/{n}/", None) for n in paginas_soltas] + [
        (f"/artigo/{p['slug']}/", p.get("atualizado") or p["data"]) for p in posts]
    prints = {f"/artigo/{p['slug']}/": [b["src"] for b in p.get("blocos", []) if b["tipo"] == "imagem"] for p in posts}
    gravar("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
           + "".join(f"<url><loc>{SITE}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "")
                     + "".join(f"<image:image><image:loc>{SITE}{i}</image:loc></image:image>" for i in prints.get(u, []))
                     + "</url>\n" for u, d in urls) + "</urlset>\n")
    gravar("llms.txt", llms(posts))
    gravar("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    gravar("CNAME", "laisraniele.com.br\n")
    shutil.copy(RAIZ / "ads.txt", DIST / "ads.txt")
    (DIST / ".nojekyll").write_text("")
    faltando = [p["slug"] for p in posts if not p.get("blocos")]
    print(f"Site gerado em {DIST} ({len(posts)} posts).")
    if faltando:
        print("Posts sem texto ainda:", ", ".join(faltando))


if __name__ == "__main__":
    main()
