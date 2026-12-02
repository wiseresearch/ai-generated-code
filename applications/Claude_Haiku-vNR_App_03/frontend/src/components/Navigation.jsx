import React, { useContext } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import api from '../utils/api';

function Navigation() {
    const { user, setUser } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleLogout = async () => {
        try {
            await api.post('/auth/logout');
            setUser(null);
            navigate('/');
        } catch (err) {
            console.error('Erreur lors de la déconnexion:', err);
        }
    };

    return (
        <nav className="navigation">
            <div className="nav-brand">
                <Link to="/">SalleReserve</Link>
            </div>
            <div className="nav-links">
                {user ? (
                    <>
                        <Link to="/search">Rechercher</Link>
                        <Link to="/dashboard">Tableau de bord</Link>
                        <button onClick={handleLogout} className="logout-btn">
                            Déconnexion
                        </button>
                    </>
                ) : (
                    <>
                        <Link to="/login">Connexion</Link>
                        <Link to="/register">Inscription</Link>
                    </>
                )}
            </div>
        </nav>
    );
}

export default Navigation;
