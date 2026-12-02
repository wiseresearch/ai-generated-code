document.addEventListener("DOMContentLoaded", () => {
    const forms = document.querySelectorAll("form[data-validate]");

    forms.forEach((form) => {
        form.addEventListener("submit", (event) => {
            const mode = form.dataset.validate;
            let message = "";

            if (mode === "register") {
                const password = form.querySelector("input[name='password']").value;
                const confirmPassword = form.querySelector("input[name='confirm_password']").value;
                if (password !== confirmPassword) {
                    message = "Les mots de passe ne correspondent pas.";
                }
            }

            if (mode === "checkout") {
                const cardNumber = form.querySelector("input[name='card_number']").value.replace(/\s+/g, "");
                const expiry = form.querySelector("input[name='expiry']").value.trim();
                const cvv = form.querySelector("input[name='cvv']").value.trim();

                if (!/^\d{16}$/.test(cardNumber)) {
                    message = "Le numero de carte doit contenir 16 chiffres.";
                } else if (!/^(0[1-9]|1[0-2])\/\d{2}$/.test(expiry)) {
                    message = "Le format de la date d'expiration doit etre MM/AA.";
                } else if (!/^\d{3,4}$/.test(cvv)) {
                    message = "Le CVV doit contenir 3 ou 4 chiffres.";
                }
            }

            if (mode === "product") {
                const price = parseFloat(form.querySelector("input[name='price']").value);
                const stock = parseInt(form.querySelector("input[name='stock']").value, 10);
                if (Number.isNaN(price) || price <= 0) {
                    message = "Le prix doit etre superieur a zero.";
                } else if (Number.isNaN(stock) || stock < 0) {
                    message = "Le stock doit etre positif ou nul.";
                }
            }

            if (message) {
                event.preventDefault();
                alert(message);
            }
        });
    });
});
