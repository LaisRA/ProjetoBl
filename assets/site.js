// Lais Raniele — scripts leves do site (sem bibliotecas).

// Coloque aqui o ID do Google Analytics (ex.: 'G-XXXXXXX'). Vazio = sem medição.
var GA_ID = 'G-1MBKS4BRMS';

(function () {
  var raiz = document.documentElement;

  // Modo escuro
  var botaoTema = document.querySelector('[data-tema-botao]');
  if (botaoTema) {
    botaoTema.addEventListener('click', function () {
      var escuro = raiz.getAttribute('data-tema') !== 'escuro';
      raiz.setAttribute('data-tema', escuro ? 'escuro' : 'claro');
      try { localStorage.setItem('tema', escuro ? 'escuro' : 'claro'); } catch (e) {}
      botaoTema.setAttribute('aria-pressed', escuro ? 'true' : 'false');
    });
    botaoTema.setAttribute('aria-pressed', raiz.getAttribute('data-tema') === 'escuro' ? 'true' : 'false');
  }

  // Cookies e Google Analytics (só carrega com consentimento e com GA_ID preenchido)
  function carregarAnalytics() {
    if (!GA_ID) return;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', GA_ID, { anonymize_ip: true });
  }
  var aviso = document.querySelector('[data-cookies]');
  var escolha = null;
  try { escolha = localStorage.getItem('cookies'); } catch (e) {}
  if (escolha === 'aceito') carregarAnalytics();
  if (aviso && !escolha) {
    aviso.hidden = false;
    aviso.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-cookies-escolha]');
      if (!b) return;
      var valor = b.getAttribute('data-cookies-escolha');
      try { localStorage.setItem('cookies', valor); } catch (e) {}
      aviso.hidden = true;
      if (valor === 'aceito') carregarAnalytics();
    });
  }

  // Botão "Copiar" nos blocos de código
  document.querySelectorAll('.corpo pre').forEach(function (pre) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'copiar';
    b.textContent = 'Copiar';
    b.addEventListener('click', function () {
      var texto = pre.querySelector('code') ? pre.querySelector('code').innerText : pre.innerText;
      navigator.clipboard.writeText(texto).then(function () {
        b.textContent = 'Copiado!';
        setTimeout(function () { b.textContent = 'Copiar'; }, 1800);
      });
    });
    pre.appendChild(b);
  });

  // Busca e filtros do blog
  var lista = document.querySelector('[data-lista-posts]');
  if (lista) {
    var cards = Array.prototype.slice.call(lista.querySelectorAll('[data-cat]'));
    var campo = document.querySelector('[data-busca]');
    var botoes = Array.prototype.slice.call(document.querySelectorAll('[data-filtro]'));
    var contagem = document.querySelector('[data-contagem]');
    var vazio = document.querySelector('[data-vazio]');
    var cat = 'Todos';
    function semAcento(t) { return t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
    function aplicar() {
      var termo = semAcento(campo ? campo.value.trim() : '');
      var n = 0;
      cards.forEach(function (c) {
        var ok = (cat === 'Todos' || c.getAttribute('data-cat') === cat) &&
                 (!termo || semAcento(c.textContent).indexOf(termo) !== -1);
        c.hidden = !ok;
        if (ok) n++;
      });
      if (contagem) contagem.textContent = n + (n === 1 ? ' post encontrado' : ' posts encontrados');
      if (vazio) vazio.hidden = n !== 0;
    }
    botoes.forEach(function (b) {
      b.addEventListener('click', function () {
        cat = b.getAttribute('data-filtro');
        botoes.forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        aplicar();
      });
    });
    if (campo) campo.addEventListener('input', aplicar);
    aplicar();
  }
})();

// Animações leves
(function () {
  var calmo = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Cabeçalho com sombra ao rolar e barra de leitura nos posts
  var topo = document.querySelector('.topo');
  var barra = document.querySelector('.progresso');
  var agendado = false;
  function aoRolar() {
    agendado = false;
    var y = window.scrollY || 0;
    if (topo) topo.classList.toggle('rolou', y > 8);
    if (barra) {
      var max = document.documentElement.scrollHeight - innerHeight;
      barra.style.transform = 'scaleX(' + (max > 0 ? Math.min(y / max, 1) : 0) + ')';
    }
  }
  addEventListener('scroll', function () { if (!agendado) { agendado = true; requestAnimationFrame(aoRolar); } }, { passive: true });
  aoRolar();

  // Aparecer ao rolar (com pequeno atraso em sequência dentro de cada grupo)
  var itens = document.querySelectorAll('.revela');
  document.querySelectorAll('[data-sequencia]').forEach(function (grupo) {
    Array.prototype.forEach.call(grupo.children, function (filho, i) {
      filho.classList.add('revela');
      filho.style.setProperty('--d', (i * 0.08) + 's');
    });
  });
  itens = document.querySelectorAll('.revela');
  if (calmo || !('IntersectionObserver' in window)) {
    itens.forEach(function (el) { el.classList.add('visivel'); });
  } else {
    var obs = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('visivel'); obs.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    itens.forEach(function (el) { obs.observe(el); });
  }

  // Fórmula sendo digitada na janela de planilha
  var alvo = document.querySelector('[data-digita]');
  if (alvo) {
    var frases = ['=AI("classifique meus gastos")', '=GEMINI("resuma o mês")', '=SOMASE(B:B;"Mercado";C:C)'];
    if (calmo) { alvo.textContent = frases[0]; return; }
    var f = 0, c = 0, apagando = false;
    (function passo() {
      var frase = frases[f];
      c += apagando ? -1 : 1;
      alvo.textContent = frase.slice(0, c);
      var espera = apagando ? 28 : 70;
      if (!apagando && c === frase.length) { apagando = true; espera = 2200; }
      else if (apagando && c === 0) { apagando = false; f = (f + 1) % frases.length; espera = 400; }
      setTimeout(passo, espera);
    })();
  }
})();
