import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Home() {
  const { currentUser } = useAuth();

  return (
    <div className="text-center">
      <h1>Bienvenue à la Clinique Médicale</h1>
      <p className="lead">Gérez vos rendez-vous, consultations et dossiers médicaux en ligne.</p>
      {!currentUser ? (
        <div className="mt-4">
          <Link to="/login" className="btn btn-primary me-2">Connexion</Link>
          <Link to="/register" className="btn btn-outline-secondary">Inscription</Link>
        </div>
      ) : (
        <div className="mt-4">
          <Link to="/dashboard" className="btn btn-primary">Aller au tableau de bord</Link>
        </div>
      )}
    </div>
  );
}
