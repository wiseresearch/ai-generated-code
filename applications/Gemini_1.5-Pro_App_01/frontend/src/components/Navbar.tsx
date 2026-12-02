import React, { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';

export const Navbar: React.FC = () => {
  const { name, logout } = useContext(AuthContext);

  return (
    <header className="bg-white shadow-sm h-16 flex items-center justify-between px-6 border-b border-gray-200">
      <div className="flex items-center space-x-2">
        <span className="text-xl font-black text-gray-900 tracking-wider">GEMINI</span>
        <span className="bg-blue-100 text-blue-800 text-xs font-semibold px-2.5 py-0.5 rounded">Core</span>
      </div>
      <div className="flex items-center space-x-4">
        <span className="text-sm font-medium text-gray-700">Bonjour, <b className="text-blue-600">{name}</b></span>
        <button
          onClick={logout}
          className="text-sm px-4 py-2 border border-red-200 text-red-600 rounded-md hover:bg-red-50 transition-colors"
        >
          Déconnexion
        </button>
      </div>
    </header>
  );
};
