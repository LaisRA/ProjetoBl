# laisraniele.com.br

Site da Lais Raniele: tutoriais de IA, gestão financeira e automação com o ecossistema Google.

Site estático, leve e sem frameworks. A cada push na branch `main`, o GitHub Actions roda `python3 build.py` e publica a pasta `dist/` no GitHub Pages.

## Como adicionar um post

1. Abra `posts.json` e copie um post inteiro (do `{` até o `}`), colando no topo da lista.
2. Troque `slug`, `cat` (Gestão Financeira, Automação Comercial ou IA & Google), `data` (AAAA-MM-DD), `min`, `titulo` e `resumo`.
3. Opcional: `youtubeId` com o código do vídeo, e `linkTemplate` para a caixa de modelo pronto.
4. Escreva o texto em `blocos`, com os tipos: `paragrafo`, `subtitulo`, `lista`, `codigo`, `dica` e `cta`. Nos textos vale `**negrito**`, `` `código` `` e `[link](https://...)`.
5. Opcional para o Google: `tituloSeo` (até 60 letras, é o título que aparece na busca), `descricaoSeo` (até 155 letras) e `respostaCurta`.
6. Para a capa de compartilhar do post: `python3 ferramentas/capas_og.py` (precisa do Pillow). Sem capa, o post usa a capa geral.
7. Salve e faça o commit: o site atualiza sozinho em alguns minutos.

Para ver no computador: `python3 build.py` e abra a pasta `dist/` com um servidor local (por exemplo `python3 -m http.server -d dist`).

## Outras peças

- `assets/style.css` e `assets/site.js`: visual, modo escuro, animações, cookies e Google Analytics (só com consentimento).
- `content/_privacidade.html`: texto da Política de Privacidade.
- `ads.txt`: autorização do Google AdSense.
- `paginas/`: páginas prontas com visual próprio (como a página de venda). Cada pasta vira um endereço do site, por exemplo `paginas/sua-equipe-de-ia/` vira `/sua-equipe-de-ia/`, e entra no sitemap.
- A versão anterior do site (React/Vite, com o Hub de Prompts) está guardada na branch `site-antigo`.
