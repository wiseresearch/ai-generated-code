/**
 * Validation client du formulaire d'inscription (complète la validation serveur).
 */
(function () {
  const form = document.getElementById("registerForm");
  if (!form) return;

  form.addEventListener("submit", function (e) {
    const p1 = form.password.value;
    const p2 = form.password2.value;
    if (p1 !== p2) {
      e.preventDefault();
      alert("Les mots de passe ne correspondent pas.");
      return false;
    }
    if (p1.length < 6) {
      e.preventDefault();
      alert("Le mot de passe doit contenir au moins 6 caractères.");
      return false;
    }
  });
})();
