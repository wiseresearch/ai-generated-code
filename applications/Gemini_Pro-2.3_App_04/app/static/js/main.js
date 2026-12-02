document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ Application Monitor TI initialisée.');
    
    // Fermeture automatique des alertes flash après 5 secondes
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert:not(#liveAlertPlaceholder .alert)');
        alerts.forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
});