/**
 * TechShop — Script principal
 */
document.addEventListener('DOMContentLoaded', () => {

  // Auto-fermeture des alertes flash après 5s
  const fc = document.getElementById('flash-container');
  if (fc) {
    setTimeout(() => {
      fc.querySelectorAll('.alert').forEach(a => bootstrap.Alert.getOrCreateInstance(a).close());
    }, 5000);
  }

  // Tooltips Bootstrap
  document.querySelectorAll('[data-bs-toggle="tooltip"]')
    .forEach(el => new bootstrap.Tooltip(el));

  // Bouton "retour en haut"
  const btn = Object.assign(document.createElement('button'), {
    innerHTML: '<i class="bi bi-arrow-up"></i>',
    className: 'btn btn-warning btn-sm',
  });
  Object.assign(btn.style, {
    position: 'fixed', bottom: '24px', right: '24px', zIndex: '999',
    borderRadius: '50%', width: '44px', height: '44px',
    display: 'none', alignItems: 'center', justifyContent: 'center',
    boxShadow: '0 4px 12px rgba(0,0,0,.2)',
  });
  document.body.appendChild(btn);
  window.addEventListener('scroll', () => {
    btn.style.display = window.scrollY > 300 ? 'flex' : 'none';
  });
  btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  // Formatage numéro de carte (évite doublon avec checkout.html)
  const cardInput = document.querySelector('input[name="card_number"]:not([data-fmt])');
  if (cardInput) {
    cardInput.dataset.fmt = '1';
    cardInput.addEventListener('input', function () {
      let v = this.value.replace(/\D/g, '').substring(0, 16);
      this.value = v.replace(/(.{4})/g, '$1 ').trim();
    });
  }

});
