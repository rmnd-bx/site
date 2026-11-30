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
