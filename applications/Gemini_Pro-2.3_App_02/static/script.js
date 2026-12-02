document.addEventListener('DOMContentLoaded', function() {
    // Validation côté client pour le formulaire de checkout
    const checkoutForm = document.getElementById('checkoutForm');
    
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function(event) {
            const ccInput = document.getElementById('cc_number');
            // Suppression des espaces pour la validation
            const ccValue = ccInput.value.replace(/\s+/g, '');
            
            // On remet la valeur sans espaces dans l'input avant l'envoi
            ccInput.value = ccValue; 
            
            // Vérification stricte : exactement 16 chiffres
            if (!/^\d{16}$/.test(ccValue)) {
                event.preventDefault();
                event.stopPropagation();
                ccInput.classList.add('is-invalid');
                ccInput.classList.remove('is-valid');
            } else {
                ccInput.classList.remove('is-invalid');
                ccInput.classList.add('is-valid');
            }
            
            // Validation native HTML5 Bootstrap
            if (!checkoutForm.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            checkoutForm.classList.add('was-validated');
        }, false);
        
        // Formatage en temps réel du numéro de carte (ajout d'espaces tous les 4 chiffres)
        const ccInput = document.getElementById('cc_number');
        if(ccInput) {
            ccInput.addEventListener('input', function(e) {
                let target = e.target;
                let position = target.selectionEnd;
                let length = target.value.length;
                
                target.value = target.value.replace(/[^\d]/g, '').replace(/(.{4})/g, '$1 ').trim();
                
                target.selectionEnd = position += ((target.value.charAt(position - 1) === ' ' && target.value.charAt(length - 1) === ' ' && length !== target.value.length) ? 1 : 0);
            });
        }
    }
});