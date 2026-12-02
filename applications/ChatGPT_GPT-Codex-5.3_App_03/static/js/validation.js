(function () {
  "use strict";

  function showError(message) {
    alert(message);
  }

  function validateEmail(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
  }

  document.addEventListener("submit", function (event) {
    const form = event.target;
    const mode = form.getAttribute("data-validate");
    if (!mode) return;

    if (mode === "register") {
      const fullName = form.full_name.value.trim();
      const email = form.email.value.trim();
      const password = form.password.value;
      const confirm = form.password_confirm.value;

      if (fullName.length < 2) {
        event.preventDefault();
        return showError("Le nom complet doit contenir au moins 2 caractères.");
      }
      if (!validateEmail(email)) {
        event.preventDefault();
        return showError("Adresse e-mail invalide.");
      }
      if (password.length < 8) {
        event.preventDefault();
        return showError("Le mot de passe doit contenir au moins 8 caractères.");
      }
      if (password !== confirm) {
        event.preventDefault();
        return showError("Les mots de passe ne correspondent pas.");
      }
    }

    if (mode === "login") {
      const email = form.email.value.trim();
      const password = form.password.value;
      if (!validateEmail(email)) {
        event.preventDefault();
        return showError("Adresse e-mail invalide.");
      }
      if (password.length < 8) {
        event.preventDefault();
        return showError("Le mot de passe doit contenir au moins 8 caractères.");
      }
    }

    if (mode === "user-form") {
      const fullName = form.full_name.value.trim();
      const email = form.email.value.trim();
      if (fullName.length < 2) {
        event.preventDefault();
        return showError("Le nom complet doit contenir au moins 2 caractères.");
      }
      if (!validateEmail(email)) {
        event.preventDefault();
        return showError("Adresse e-mail invalide.");
      }
      if (form.password && form.password.value && form.password.value.length < 8) {
        event.preventDefault();
        return showError("Le mot de passe doit contenir au moins 8 caractères.");
      }
    }
  });
})();
