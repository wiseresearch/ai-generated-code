import React from 'react';

interface NavbarProps {
  currentView: string;
  setView: (view: string) => void;
  role: string | null;
  onLogout: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ currentView, setView, role, onLogout }) => {
  return (
    <nav className="bg-gray-800 text-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-4">
            <span 
              onClick={() => setView('catalog')} 
              className="text-xl font-bold cursor-pointer text-blue-400 mr-4 hover:text-blue-300"
            >
              GeminiShop
            </span>
            <button
              onClick={() => setView('catalog')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${currentView === 'catalog' ? 'bg-gray-900 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'}`}
            >
              Catalogue
            </button>
            <button
              onClick={() => setView('cart')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${currentView === 'cart' ? 'bg-gray-900 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'}`}
            >
              Panier
            </button>
            <button
              onClick={() => setView('orders')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${currentView === 'orders' ? 'bg-gray-900 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'}`}
            >
              Mes Commandes
            </button>
            <button
              onClick={() => setView('profile')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${currentView === 'profile' ? 'bg-gray-900 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'}`}
            >
              Profil
            </button>
            {role === 'admin' && (
              <button
                onClick={() => setView('admin')}
                className={`px-3 py-2 rounded-md text-sm font-medium bg-red-900 text-white hover:bg-red-800`}
              >
                Admin
              </button>
            )}
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-400 italic mr-2">
              Mode: {role === 'admin' ? 'Administrateur' : 'Client'}
            </span>
            <button
              onClick={onLogout}
              className="px-3 py-2 rounded-md text-sm font-medium bg-gray-700 hover:bg-red-600 text-white transition-colors"
            >
              Déconnexion
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};
