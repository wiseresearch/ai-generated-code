import { Link } from 'react-router-dom'
import { Calendar, Clock, Users, Shield } from 'lucide-react'

const Home = () => {
  return (
    <div>
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-4">Réservez vos salles de réunion</h1>
          <p className="text-xl mb-8 text-blue-100">Trouvez et réservez facilement des salles de réunion pour vos événements professionnels</p>
          <Link to="/search" className="bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 inline-block">
            Rechercher une salle
          </Link>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="text-center p-6">
            <Calendar className="h-12 w-12 text-blue-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">Réservation facile</h3>
            <p className="text-gray-600">Réservez en quelques clics avec notre interface intuitive</p>
          </div>
          <div className="text-center p-6">
            <Clock className="h-12 w-12 text-blue-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">Disponibilité en temps réel</h3>
            <p className="text-gray-600">Vérifiez la disponibilité des salles instantanément</p>
          </div>
          <div className="text-center p-6">
            <Users className="h-12 w-12 text-blue-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">Salles variées</h3>
            <p className="text-gray-600">Des salles pour tous les besoins et toutes les tailles</p>
          </div>
        </div>

        <div className="mt-16 bg-blue-50 rounded-2xl p-8">
          <div className="flex flex-col md:flex-row items-center justify-between">
            <div className="mb-6 md:mb-0">
              <h2 className="text-2xl font-bold text-gray-800 mb-2">Prêt à réserver ?</h2>
              <p className="text-gray-600">Créez un compte pour accéder à toutes les fonctionnalités</p>
            </div>
            <div className="flex space-x-4">
              <Link to="/search" className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700">
                Voir les salles
              </Link>
              <Link to="/register" className="border border-blue-600 text-blue-600 px-6 py-3 rounded-lg hover:bg-blue-50">
                S'inscrire
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home
