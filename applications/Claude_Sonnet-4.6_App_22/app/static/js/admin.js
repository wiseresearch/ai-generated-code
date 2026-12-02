/**
 * Panel ADM — Fonctions JS partagées pour l'espace admin.
 */

/**
 * Polling des alertes déclenchées pour mettre à jour le badge dans la sidebar.
 */
async function refreshAlertBadge() {
  try {
    const res  = await fetch('/api/alerts/active');
    const data = await res.json();
    const badge = document.getElementById('alerts-badge');
    if (!badge) return;
    if (data.length > 0) {
      badge.textContent = data.length;
      badge.style.display = 'inline-block';
    } else {
      badge.style.display = 'none';
    }
  } catch (_) {}
}

// Rafraîchit le badge toutes les 60 s
refreshAlertBadge();
setInterval(refreshAlertBadge, 60000);

/**
 * Copie du texte dans le presse-papier avec retour visuel.
 * @param {string} text  - Texte à copier.
 * @param {HTMLElement} btn - Bouton déclencheur.
 */
function copyToClipboard(text, btn) {
  navigator.clipboard.writeText(text).then(() => {
    const orig = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-check"></i>';
    btn.classList.add('btn-success');
    btn.classList.remove('btn-outline-secondary');
    setTimeout(() => {
      btn.innerHTML = orig;
      btn.classList.remove('btn-success');
      btn.classList.add('btn-outline-secondary');
    }, 1500);
  });
}

/**
 * Confirme une suppression via un modal Bootstrap générique.
 * Usage : appelez directement confirmDelete(url, name) depuis n'importe quelle page
 * qui inclut un modal #deleteModal.
 */
function confirmDelete(url, name) {
  const nameEl = document.getElementById('deleteName') || document.getElementById('delName');
  const formEl = document.getElementById('deleteForm') || document.getElementById('delForm');
  if (!nameEl || !formEl) { console.warn('Modal de suppression introuvable.'); return; }

  nameEl.textContent = name;
  formEl.action = url;

  // Injecter le token CSRF si absent
  if (!formEl.querySelector('[name="csrf_token"]')) {
    const inp = document.createElement('input');
    inp.type = 'hidden'; inp.name = 'csrf_token'; inp.value = window.CSRF_TOKEN || '';
    formEl.appendChild(inp);
  }

  const modalEl = document.getElementById('deleteModal');
  if (modalEl) new bootstrap.Modal(modalEl).show();
}
