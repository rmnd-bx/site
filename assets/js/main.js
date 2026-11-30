(() => {
  const root = document.documentElement;
  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.nav-toggle');

  // Header fica preto (com logo) depois que o usuário rola a página
  const onScroll = () => header.classList.toggle('is-solid', window.scrollY > 40);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Menu mobile
  const setMenu = (open) => {
    root.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
  };
  toggle.addEventListener('click', () => setMenu(!root.classList.contains('nav-open')));
  document.querySelectorAll('#menu a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });

  // Parallax da imagem do hero (só no desktop e se o usuário não pediu menos movimento)
  const heroBg = document.querySelector('.hero__bg');
  const parallaxMQ = window.matchMedia('(min-width: 821px) and (prefers-reduced-motion: no-preference)');
  let ticking = false;
  const updateParallax = () => {
    ticking = false;
    if (!parallaxMQ.matches) { heroBg.style.transform = ''; return; }
    const y = window.scrollY;
    if (y > window.innerHeight * 1.2) return; // hero fora da tela
    heroBg.style.transform = `translate3d(0, ${y * 0.4}px, 0)`;
  };
  if (heroBg) {
    window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(updateParallax); } }, { passive: true });
    parallaxMQ.addEventListener('change', updateParallax);
    updateParallax();
  }

  // Desktop: um toque na roda do mouse no hero leva direto à 2ª seção (e volta).
  // Do manifesto para baixo a rolagem é normal.
  const snapMQ = window.matchMedia('(min-width: 821px)');
  const reduceMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  const manifesto = document.querySelector('.manifesto');
  let animating = false, locked = false, unlockTimer;

  // Posição que deixa o manifesto logo abaixo do header
  const manifestoTop = () => Math.round(manifesto.getBoundingClientRect().top + window.scrollY - header.offsetHeight);
  // Libera a próxima rolagem só depois que a roda/trackpad parar (ignora a inércia)
  const release = () => { clearTimeout(unlockTimer); unlockTimer = setTimeout(() => { locked = false; }, 220); };

  const animateTo = (target) => {
    const start = window.scrollY, dist = target - start;
    if (Math.abs(dist) < 2) return false;
    if (reduceMQ.matches) { window.scrollTo(0, target); release(); return true; }
    const dur = 900, t0 = performance.now();
    const ease = (t) => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
    animating = true;
    root.style.scrollBehavior = 'auto';
    const step = (now) => {
      const p = Math.min(1, (now - t0) / dur);
      window.scrollTo(0, start + dist * ease(p));
      if (p < 1) requestAnimationFrame(step);
      else { animating = false; root.style.scrollBehavior = ''; release(); }
    };
    requestAnimationFrame(step);
    return true;
  };

  const go = (dir, e) => {
    if (!manifesto || !snapMQ.matches || root.classList.contains('nav-open')) return;
    if (locked) { e.preventDefault(); if (!animating) release(); return; }
    const y = window.scrollY, t1 = manifestoTop();
    let target = null;
    if (dir > 0 && y < t1 - 4) target = t1;          // no hero, descendo
    if (dir < 0 && y > 4 && y <= t1 + 4) target = 0;  // no início do manifesto, subindo
    if (target === null) return;
    e.preventDefault();
    locked = true;
    if (!animateTo(target)) release();
  };

  window.addEventListener('wheel', (e) => {
    if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || Math.abs(e.deltaY) < 1) return;
    go(e.deltaY > 0 ? 1 : -1, e);
  }, { passive: false });

  window.addEventListener('keydown', (e) => {
    const el = document.activeElement;
    if (e.altKey || e.ctrlKey || e.metaKey || (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)))) return;
    const down = ['ArrowDown', 'PageDown'].includes(e.key) || (e.key === ' ' && !e.shiftKey);
    const up = ['ArrowUp', 'PageUp'].includes(e.key) || (e.key === ' ' && e.shiftKey);
    if (down || up) go(down ? 1 : -1, e);
  });

  // “FUNCIONA.”: letras trocam de peso e itálico o tempo todo
  const morph = document.querySelector('.morph');
  if (morph && !reduceMQ.matches) {
    const word = morph.textContent;
    morph.setAttribute('aria-label', word);
    morph.textContent = '';
    const letters = [...word].map((ch) => {
      const span = document.createElement('span');
      span.textContent = ch;
      span.setAttribute('aria-hidden', 'true');
      span.className = 'w-light';
      morph.append(span);
      return span;
    });
    const weights = ['w-light', 'w-reg', 'w-bold', 'w-black'];
    const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
    const setStyle = (el, w, upright) => { el.className = w + (upright ? ' is-upright' : ''); };
    let tick = 0, timer = null;

    const step = () => {
      tick++;
      if (tick % 14 === 0) {
        // De tempos em tempos a palavra inteira “se alinha” num mesmo estilo
        const w = pick(weights), up = Math.random() < .5;
        letters.forEach((l) => setStyle(l, w, up));
      } else if (tick % 14 > 3) {
        // No resto do tempo, de 1 a 3 letras mudam por vez
        const n = 1 + Math.floor(Math.random() * 3);
        for (let i = 0; i < n; i++) setStyle(pick(letters), pick(weights), Math.random() < .4);
      }
    };
    const start = () => { if (!timer) timer = setInterval(step, 150); };
    const stop = () => { clearInterval(timer); timer = null; };
    // Só anima enquanto a palavra está na tela
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => (e.isIntersecting ? start() : stop())).observe(morph);
    } else start();
  }

  // Parallax da imagem de “Experiência sobe a régua”: a imagem anda a 15% da
  // velocidade relativa da rolagem (em todas as telas)
  const expSec = document.querySelector('.experience');
  const expBg = expSec && expSec.querySelector('.experience__bg');
  if (expBg && !reduceMQ.matches) {
    let pendingExp = false;
    const moveExp = () => {
      pendingExp = false;
      const r = expSec.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < -200 || r.top > vh + 200) return;
      const delta = (r.top + r.height / 2) - vh / 2;   // distância do centro da seção ao centro da tela
      const max = r.height * 0.17;                    // a camada tem 18% de sobra em cima e embaixo
      const y = Math.max(-max, Math.min(max, -delta * 0.15));
      expBg.style.transform = `translate3d(0, ${y}px, 0)`;
    };
    const onExpScroll = () => { if (!pendingExp) { pendingExp = true; requestAnimationFrame(moveExp); } };
    window.addEventListener('scroll', onExpScroll, { passive: true });
    window.addEventListener('resize', onExpScroll);
    moveExp();
  }

  // Título de “REMIND® de perto”: com a rolagem, a linha de cima desliza para a direita
  // e a de baixo para a esquerda (deslocamento máx. de 3% da largura da tela)
  const aboutSec = document.querySelector('.about');
  const titleLines = aboutSec ? aboutSec.querySelectorAll('.about__title span:not(small)') : [];
  if (titleLines.length === 2 && !reduceMQ.matches) {
    let pending = false;
    const slide = () => {
      pending = false;
      const r = aboutSec.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh) return;                        // fora da tela
      // -1 quando a seção entra por baixo, 0 no centro da tela, 1 quando sai por cima
      const p = Math.max(-1, Math.min(1, (vh / 2 - (r.top + r.height / 2)) / ((vh + r.height) / 2)));
      const d = p * window.innerWidth * 0.03;
      titleLines[0].style.transform = `translate3d(${d}px,0,0)`;
      titleLines[1].style.transform = `translate3d(${-d}px,0,0)`;
    };
    const onScroll = () => { if (!pending) { pending = true; requestAnimationFrame(slide); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    slide();
  }

  // Números de “REMIND® de perto” contam de 0 até o valor quando aparecem na tela
  const counters = [...document.querySelectorAll('.stat__num span')];
  if (counters.length && !reduceMQ.matches && 'IntersectionObserver' in window) {
    counters.forEach((el) => {
      const final = el.textContent.trim();             // ex.: “50+”, “03”
      const m = final.match(/^(\d+)(.*)$/);
      if (!m) return;
      const target = parseInt(m[1], 10), digits = m[1].length, suffix = m[2];
      const fmt = (n) => String(n).padStart(digits, '0') + suffix;
      // leitores de tela leem o valor final; o número animado fica só visual
      const sr = document.createElement('span');
      sr.className = 'visually-hidden';
      sr.textContent = final;
      el.setAttribute('aria-hidden', 'true');
      el.after(sr);
      el.textContent = fmt(0);
      const run = () => {
        const dur = 1600, t0 = performance.now();
        const ease = (t) => 1 - Math.pow(1 - t, 3);
        const tick = (now) => {
          const p = Math.min(1, (now - t0) / dur);
          el.textContent = fmt(Math.round(target * ease(p)));
          if (p < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      };
      const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); run(); } }, { threshold: .4 });
      io.observe(el.closest('.stat'));
    });
  }

  // Animação de entrada dos blocos
  const items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach((el) => el.classList.add('is-visible')); return; }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) { entry.target.classList.add('is-visible'); io.unobserve(entry.target); }
    });
  }, { rootMargin: '0px 0px -10% 0px' });
  items.forEach((el) => io.observe(el));
})();
