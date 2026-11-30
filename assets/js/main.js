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

  // Rolagem seção a seção (desktop): um toque na roda do mouse leva à próxima seção
  const snapMQ = window.matchMedia('(min-width: 821px)');
  const reduceMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  const sections = [...document.querySelectorAll('[data-snap]')];
  let animating = false, locked = false, unlockTimer;

  const headerH = () => header.offsetHeight;
  const maxY = () => document.documentElement.scrollHeight - window.innerHeight;
  // Posição de rolagem que alinha a seção logo abaixo do header (o hero começa no topo)
  const topOf = (i) => i === 0 ? 0 : Math.max(0, Math.round(sections[i].getBoundingClientRect().top + window.scrollY - headerH()));
  const isTall = (i) => sections[i].offsetHeight > window.innerHeight - (i === 0 ? 0 : headerH()) + 4;

  // Libera a próxima rolagem só depois que a roda/trackpad parar (ignora a inércia)
  const release = () => { clearTimeout(unlockTimer); unlockTimer = setTimeout(() => { locked = false; }, 220); };

  const animateTo = (target) => {
    const start = window.scrollY;
    const dist = Math.min(Math.max(0, target), maxY()) - start;
    if (Math.abs(dist) < 2) return false;
    if (reduceMQ.matches) { window.scrollTo(0, start + dist); release(); return true; }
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

  // Para onde ir; null = deixa a rolagem normal (seção mais alta que a tela)
  const targetFor = (dir) => {
    const y = window.scrollY, vh = window.innerHeight;
    const tops = sections.map((_, i) => topOf(i));
    let cur = 0;
    tops.forEach((t, i) => { if (t <= y + 4) cur = i; });
    if (dir > 0) {
      const bottom = sections[cur].getBoundingClientRect().bottom + y;
      if (bottom > y + vh + 4) return isTall(cur) ? null : tops[cur + 1] ?? null;
      return cur + 1 < sections.length ? tops[cur + 1] : null;
    }
    if (y > tops[cur] + 4) return isTall(cur) ? null : tops[cur];
    if (cur === 0) return null;
    const prevBottom = tops[cur] + headerH();
    return Math.max(tops[cur - 1], prevBottom - vh);
  };

  const go = (dir, e) => {
    if (!snapMQ.matches || root.classList.contains('nav-open')) return;
    if (locked) { e.preventDefault(); if (!animating) release(); return; }
    const t = targetFor(dir);
    if (t === null) return;
    e.preventDefault();
    locked = true;
    if (!animateTo(t)) release();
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
