import React, { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';

interface SidebarProps {
  currentView: string;
  setView: (view: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentView, setView }) => {
  const { role } = useContext(AuthContext);

  return (
    <aside className="w-64 bg-gray-900 text-gray-300 flex flex-col min-h-[calc(100vh-4rem)]">
      <nav className="flex-1 px-4 py-6 space-y-2">
        <button
          onClick={() => setView('dashboard')}
          className={`w-full text-left px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${currentView === 'dashboard' ? 'bg-blue-600 text-white' : 'hover:bg-gray-800 hover:text-white'}`}
        >
          Rapports & Stats
        </button>
        <button
          onClick={() => setView('data')}
          className={`w-full text-left px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${currentView === 'data' ? 'bg-blue-600 text-white' : 'hover:bg-gray-800 hover:text-white'}`}
        >
          Gestion des Données
        </button>
        {role === 'admin' && (
          <button
            onClick={() => setView('users')}
            className={`w-full text-left px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${currentView === 'users' ? 'bg-blue-600 text-white' : 'hover:bg-gray-800 hover:text-white'}`}
          >
            Gestion Utilisateurs
          </button>
        )}
      </nav>
      <div className="p-4 border-t border-gray-800 text-xs text-gray-500 text-center">
        Espace : <span className="uppercase font-bold text-gray-400">{role}</span>
      </div>
    </aside>
  );
};
