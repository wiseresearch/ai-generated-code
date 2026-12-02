import React from 'react';

function Home() {
    return (
        <div className="home-page">
            <div className="hero">
                <h1>Bienvenue sur SalleReserve</h1>
                <p>Réservez les meilleures salles de réunion facilement</p>
                <div className="home-actions">
                    <a href="/search" className="btn btn-primary">Chercher une salle</a>
                    <a href="/login" className="btn btn-secondary">Se connecter</a>
                </div>
            </div>
            <section className="features">
                <h2>Nos services</h2>
                <div className="features-grid">
                    <div className="feature">
                        <h3>🔍 Recherche facile</h3>
                        <p>Trouvez les salles disponibles selon vos critères</p>
                    </div>
                    <div className="feature">
                        <h3>📅 Synchronisation calendrier</h3>
                        <p>Importez vos calendriers iCal externes</p>
                    </div>
                    <div className="feature">
                        <h3>💳 Gestion de facturation</h3>
                        <p>Mettez à jour facilement vos informations de paiement</p>
                    </div>
                    <div className="feature">
                        <h3>✅ Gestion des réservations</h3>
                        <p>Consultez, modifiez et annulez vos réservations</p>
                    </div>
                </div>
            </section>
        </div>
    );
}

export default Home;
