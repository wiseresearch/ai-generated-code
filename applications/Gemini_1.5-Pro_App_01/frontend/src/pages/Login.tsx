import React, { useState, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';

interface LoginProps {
  onToggleRegister: () => void;
}

export const Login: React.FC<LoginProps> = ({ onToggleRegister }) => {
  const { login } = useContext(AuthContext);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      // NOTE : On utilise '/api/...' au lieu de 'http://localhost:5000/api/...'
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      if (response.ok) {
        login(data.token, data.role, data.name);
      } else {
        setError(data.message || 'Identifiants incorrects');
      }
    } catch (err) {
      setError('Erreur de communication avec le serveur API');
    }
  };

  return (
    <div className="w-full max-w-md bg-white p-8 rounded-xl shadow-lg border border-gray-100">
      <h2 className="text-3xl font-extrabold text-center text-gray-900 mb-6">Connexion</h2>
      {error && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-md mb-4">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">Adresse Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={e => setEmail(e.target.value)}
            className="mt-1 block w-full p-2.5 border border-gray-300 rounded-lg bg-gray-50"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">Mot de passe</label>
          <input
            type="password"
            required
            value={password}
            onChange={e => setPassword(e.target.value)}
            className="mt-1 block w-full p-2.5 border border-gray-300 rounded-lg bg-gray-50"
          />
        </div>
        <button type="submit" className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors">
          Entrer dans l'espace
        </button>
      </form>
      <div className="text-center mt-6">
        <button onClick={onToggleRegister} className="text-sm text-blue-600 hover:underline">
          Créer un nouveau compte
        </button>
      </div>
    </div>
  );
};
