/* Página de vendas do Mapa: barra de compra fixa.
   Aparece depois que o botão do hero sai da tela e some enquanto a oferta (ou o CTA final) está visível. */
(() => {
  const bar = document.querySelector('.jz-bar');
  const hero = document.getElementById('jz-hero-cta');
  if (!bar || !hero || !('IntersectionObserver' in window)) return;
  const link = bar.querySelector('a');
  const blockers = [...document.querySelectorAll('#oferta, .jz-final')];
  let pastHero = false; const visible = new Set();
  const update = () => {
    const on = pastHero && visible.size === 0;
    bar.classList.toggle('is-on', on);
    bar.setAttribute('aria-hidden', on ? 'false' : 'true');
    link.tabIndex = on ? 0 : -1;
  };
  new IntersectionObserver(([en]) => {
    pastHero = !en.isIntersecting && en.boundingClientRect.top < 0; update();
  }).observe(hero);
  const io = new IntersectionObserver((ens) => {
    ens.forEach((en) => (en.isIntersecting ? visible.add(en.target) : visible.delete(en.target))); update();
  }, { threshold: .15 });
  blockers.forEach((b) => io.observe(b));
})();
