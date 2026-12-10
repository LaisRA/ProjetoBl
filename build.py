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
CATEGORIAS = ["Gestão Financeira", "Automação Comercial", "IA & Google"]

e = html.escape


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


def og_imagem():
    if (RAIZ / "assets" / "og-image.jpg").exists():
        return f'<meta property="og:image" content="{SITE}/assets/og-image.jpg">\n'
    return ""


def pagina(titulo, descricao, caminho, conteudo, atual=""):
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
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:url" content="{url}">
{og_imagem()}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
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


def home(posts):
    ultimos = "\n".join(card_post(p) for p in posts[:3])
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
</section>"""
    return pagina("Lais Raniele: IA, Gestão Financeira e Automação Google",
                  "Tutoriais práticos de IA, gestão financeira e automação no Google Planilhas, Gmail e Gemini, com fórmulas, prompts e scripts prontos.",
                  "/", conteudo, "inicio")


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
<p class="contagem" data-contagem aria-live="polite"></p>
<div class="posts" data-lista-posts data-sequencia>
{cards}
</div>
<p class="vazio" data-vazio hidden>Nenhum post encontrado. Tente outra palavra.</p>
</section>"""
    return pagina("Blog | Lais Raniele", "Todos os tutoriais de IA, gestão financeira e automação comercial com ferramentas Google.",
                  "/blog/", conteudo, "blog")


def artigo(p, anterior, proximo):
    corpo = "\n".join(bloco(b) for b in p.get("blocos", []))
    video = ""
    if p.get("youtubeId"):
        vid = e(p["youtubeId"].strip())
        video = (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="Vídeo: {e(p["titulo"])}" '
                 'allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe></div>')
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
    conteudo = f"""<div class="progresso" aria-hidden="true"></div>
<article class="artigo">
<a class="voltar" href="/blog/">← Voltar para o blog</a>
<span class="etiqueta">{e(p['cat'])}</span>
<h1>{e(p['titulo'])}</h1>
<p class="resumo">{e(p['resumo'])}</p>
<p class="info">Lais Raniele · {data_br(p['data'])} · {p['min']} min de leitura</p>
{video}
<div class="corpo">
{corpo}
{modelo}
</div>
<div style="margin-top:48px">{bloco_workspace("h3")}</div>
{nav}
</article>"""
    return pagina(f"{p['titulo']} | Lais Raniele", p["resumo"], f"/artigo/{p['slug']}/", conteudo, "blog")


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
                  "/sobre/", conteudo, "sobre")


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
    return pagina("Página não encontrada | Lais Raniele", "Página não encontrada.", "/404.html", conteudo)


# Endereços do site antigo que continuam funcionando
REDIRECIONA = {"sobre-mim": "/sobre/", "politica-de-privacidade": "/privacidade/", "prompts": "/blog/", "hub-de-prompts": "/blog/", "home": "/"}


def redirecionamento(destino):
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Lais Raniele</title>'
            f'<link rel="canonical" href="{SITE}{destino}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={destino}"><script>location.replace("{destino}")</script></head>'
            f'<body><a href="{destino}">Continuar</a></body></html>\n')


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
    gravar("index.html", home(posts))
    gravar("blog/index.html", blog(posts))
    gravar("sobre/index.html", sobre())
    gravar("privacidade/index.html", privacidade())
    gravar("404.html", nao_encontrada())
    for antigo, novo in REDIRECIONA.items():
        gravar(f"{antigo}/index.html", redirecionamento(novo))
    for i, p in enumerate(posts):
        anterior = posts[i + 1] if i + 1 < len(posts) else None
        proximo = posts[i - 1] if i > 0 else None
        gravar(f"artigo/{p['slug']}/index.html", artigo(p, anterior, proximo))
    urls = ["/", "/blog/", "/sobre/", "/privacidade/"] + [f"/artigo/{p['slug']}/" for p in posts]
    gravar("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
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
