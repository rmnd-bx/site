// Branding & Vendas: imagens do produto abrem maiores num popup
(function () {
  var dlg = document.querySelector('.bv-lightbox');
  if (!dlg || !dlg.showModal) return;
  var img = dlg.querySelector('img');
  document.querySelectorAll('[data-zoom]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      img.src = btn.getAttribute('data-zoom');
      img.alt = btn.getAttribute('data-alt') || '';
      dlg.showModal();
    });
  });
  dlg.querySelector('.bv-lightbox__close').addEventListener('click', function () { dlg.close(); });
  // clique fora da imagem fecha
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
})();
