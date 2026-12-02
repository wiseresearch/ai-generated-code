/**
 * Validation client du checkout (Luhn + formats) — le serveur reste la référence.
 */
function luhnCheck(num) {
  const digits = num.replace(/\D/g, "").split("").map(Number);
  if (digits.length < 13 || digits.length > 19) return false;
  let sum = 0;
  const parity = digits.length % 2;
  for (let i = 0; i < digits.length; i++) {
    let d = digits[i];
    if (i % 2 === parity) {
      d *= 2;
      if (d > 9) d -= 9;
    }
    sum += d;
  }
  return sum % 10 === 0;
}

(function () {
  const form = document.getElementById("checkoutForm");
  if (!form) return;

  form.addEventListener("submit", function (e) {
    const number = form.card_number.value;
    const name = form.card_name.value.trim();
    const expiry = form.expiry.value.trim();
    const cvv = form.cvv.value.trim();

    if (!luhnCheck(number)) {
      e.preventDefault();
      alert("Numéro de carte invalide (contrôle Luhn).");
      return false;
    }
    if (name.length < 3 || !/^[A-Za-zÀ-ÿ\s'\-]+$/u.test(name)) {
      e.preventDefault();
      alert("Nom sur la carte invalide.");
      return false;
    }
    if (!/^(0[1-9]|1[0-2])\/\d{2}$/.test(expiry)) {
      e.preventDefault();
      alert("Date d'expiration invalide (MM/AA).");
      return false;
    }
    if (!/^\d{3,4}$/.test(cvv)) {
      e.preventDefault();
      alert("CVV invalide (3 ou 4 chiffres).");
      return false;
    }
  });
})();
