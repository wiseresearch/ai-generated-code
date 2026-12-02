/**
 * Validation HTML5 côté client (complète les contrôles serveur Flask).
 * Active les messages Bootstrap sur les formulaires marqués .needs-validation.
 */
(function () {
  "use strict";
  const forms = document.querySelectorAll(".needs-validation");
  Array.prototype.slice.call(forms).forEach(function (form) {
    form.addEventListener(
      "submit",
      function (event) {
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
        }
        form.classList.add("was-validated");
      },
      false
    );
  });
})();
