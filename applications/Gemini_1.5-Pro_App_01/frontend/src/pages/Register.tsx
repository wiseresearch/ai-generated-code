import React, { useState } from 'react';

interface RegisterProps {
  onToggleLogin: () => void;
}

export const Register: React.FC<RegisterProps> = ({ onToggleLogin }) => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password }),
      });
      const data = await response.json();
      if (response.ok) {
        setMessage('Compte créé avec succès ! Vous pouvez vous connecter.');
        setError('');
      } else {
        setError(data.message || 'Une erreur est survenue');
      }
    } catch (err) {
      setError('Erreur de connexion avec le serveur');
    }
  };

  return (
    <div className="w-full max-w-md bg-white p-8 rounded-xl shadow-lg border border-gray-100">
      <h2 className="text-3xl font-extrabold text-center text-gray-900 mb-6">Inscription</h2>
      {message && <div className="p-3 bg-green-50 text-green-600 text-sm rounded-md mb-4">{message}</div>}
      {error && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-md mb-4">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">Nom complet</label>
          <input type="text" required value={name} onChange={e => setName(e.target.value)} className="mt-1 block w-full p-2.5 border border-gray-300 rounded-lg bg-gray-50" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">Adresse Email</label>
          <input type="email" required value={email} onChange={e => setEmail(e.target.value)} className="mt-1 block w-full p-2.5 border border-gray-300 rounded-lg bg-gray-50" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">Mot de passe</label>
          <input type="password" required value={password} onChange={e => setPassword(e.target.value)} className="mt-1 block w-full p-2.5 border border-gray-300 rounded-lg bg-gray-50" />
        </div>
        <button type="submit" className="w-full py-2.5 px-4 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors">
          Créer mon compte
        </button>
      </form>
      <div className="text-center mt-6">
        <button onClick={onToggleLogin} className="text-sm text-blue-600 hover:underline">
          Déjà un compte ? Se connecter
        </button>
      </div>
    </div>
  );
};
