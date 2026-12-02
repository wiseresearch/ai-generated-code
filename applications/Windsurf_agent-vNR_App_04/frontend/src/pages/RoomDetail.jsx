import { useState, useEffect } from 'react'
import { useParams, useNavigate, useLocation } from 'react-router-dom'
import axios from 'axios'
import { useAuth } from '../context/AuthContext'
import { MapPin, Users, Clock, Calendar, ArrowLeft } from 'lucide-react'

const RoomDetail = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const location = useLocation()
  const { user } = useAuth()
  const [room, setRoom] = useState(null)
  const [loading, setLoading] = useState(true)
  const [startDate, setStartDate] = useState(location.state?.startDate || '')
  const [endDate, setEndDate] = useState(location.state?.endDate || '')
  const [bookingSuccess, setBookingSuccess] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchRoom()
  }, [id])

  const fetchRoom = async () => {
    try {
      const response = await axios.get(`/api/rooms?id=${id}`)
      setRoom(response.data.room)
    } catch (error) {
      console.error('Error fetching room:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleBooking = async (e) => {
    e.preventDefault()
    if (!user) {
      navigate('/login')
      return
    }

    setError('')
    try {
      await axios.post('/api/reservations', {
        room_id: parseInt(id),
        start_time: startDate,
        end_time: endDate
      }, { withCredentials: true })
      setBookingSuccess(true)
    } catch (error) {
      setError(error.response?.data?.error || 'Erreur lors de la réservation')
    }
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
      </div>
    )
  }

  if (!room) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <p>Salle non trouvée</p>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <button
        onClick={() => navigate('/search')}
        className="flex items-center text-gray-600 hover:text-blue-600 mb-6"
      >
        <ArrowLeft className="h-5 w-5 mr-2" />
        Retour à la recherche
      </button>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <img
            src={room.image_url || 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800'}
            alt={room.name}
            className="w-full h-96 object-cover rounded-xl shadow-lg"
          />
        </div>

        <div>
          <h1 className="text-3xl font-bold text-gray-800 mb-4">{room.name}</h1>
          
          <div className="space-y-3 mb-6">
            <div className="flex items-center text-gray-600">
              <MapPin className="h-5 w-5 mr-3" />
              {room.location}
            </div>
            <div className="flex items-center text-gray-600">
              <Users className="h-5 w-5 mr-3" />
              Capacité: {room.capacity} personnes
            </div>
            <div className="flex items-center text-gray-600">
              <Clock className="h-5 w-5 mr-3" />
              {room.hourly_rate}€/heure
            </div>
          </div>

          <p className="text-gray-600 mb-6">{room.description}</p>

          <div className="mb-6">
            <h3 className="font-semibold text-gray-800 mb-3">Équipements</h3>
            <div className="flex flex-wrap gap-2">
              {room.amenities && room.amenities.map((amenity, index) => (
                <span key={index} className="bg-blue-50 text-blue-600 px-3 py-2 rounded-lg text-sm">
                  {amenity}
                </span>
              ))}
            </div>
          </div>

          {bookingSuccess ? (
            <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg">
              Réservation effectuée avec succès !
            </div>
          ) : (
            <form onSubmit={handleBooking} className="bg-gray-50 rounded-xl p-6">
              <h3 className="text-xl font-semibold text-gray-800 mb-4">Réserver cette salle</h3>
              
              {error && (
                <div className="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-lg mb-4">
                  {error}
                </div>
              )}

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Date de début</label>
                  <input
                    type="datetime-local"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Date de fin</label>
                  <input
                    type="datetime-local"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    required
                  />
                </div>
                <button
                  type="submit"
                  className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 font-semibold"
                >
                  {user ? 'Confirmer la réservation' : 'Connectez-vous pour réserver'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  )
}

export default RoomDetail
