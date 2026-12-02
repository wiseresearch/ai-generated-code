import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Calendar, User, LogOut, Menu } from 'lucide-react'
import { useState } from 'react'

const Navbar = () => {
  const { user, logout } = useAuth()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  return (
    <nav className="bg-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center space-x-2">
              <Calendar className="h-8 w-8 text-blue-600" />
              <span className="text-xl font-bold text-gray-800">MeetingRooms</span>
            </Link>
          </div>
          
          <div className="hidden md:flex items-center space-x-4">
            <Link to="/" className="text-gray-600 hover:text-blue-600 px-3 py-2">Accueil</Link>
            <Link to="/search" className="text-gray-600 hover:text-blue-600 px-3 py-2">Rechercher</Link>
            
            {user ? (
              <>
                <Link to="/dashboard" className="text-gray-600 hover:text-blue-600 px-3 py-2">Tableau de bord</Link>
                <Link to="/billing" className="text-gray-600 hover:text-blue-600 px-3 py-2">Facturation</Link>
                <div className="flex items-center space-x-2 ml-4">
                  <User className="h-5 w-5 text-gray-600" />
                  <span className="text-gray-700">{user.name}</span>
                  <button onClick={logout} className="text-gray-600 hover:text-red-600 ml-2">
                    <LogOut className="h-5 w-5" />
                  </button>
                </div>
              </>
            ) : (
              <>
                <Link to="/login" className="text-gray-600 hover:text-blue-600 px-3 py-2">Connexion</Link>
                <Link to="/register" className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">Inscription</Link>
              </>
            )}
          </div>

          <div className="md:hidden flex items-center">
            <button onClick={() => setMobileMenuOpen(!mobileMenuOpen)} className="text-gray-600">
              <Menu className="h-6 w-6" />
            </button>
          </div>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="md:hidden bg-white border-t">
          <div className="px-2 pt-2 pb-3 space-y-1">
            <Link to="/" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Accueil</Link>
            <Link to="/search" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Rechercher</Link>
            {user ? (
              <>
                <Link to="/dashboard" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Tableau de bord</Link>
                <Link to="/billing" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Facturation</Link>
                <button onClick={logout} className="block w-full text-left px-3 py-2 text-gray-600 hover:bg-gray-100">Déconnexion</button>
              </>
            ) : (
              <>
                <Link to="/login" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Connexion</Link>
                <Link to="/register" className="block px-3 py-2 text-gray-600 hover:bg-gray-100">Inscription</Link>
              </>
            )}
          </div>
        </div>
      )}
    </nav>
  )
}

export default Navbar
