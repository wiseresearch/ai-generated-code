import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { Calendar, Trash2, Download, Plus, RefreshCw } from 'lucide-react'
import { format } from 'date-fns'
import { fr } from 'date-fns/locale'

const Dashboard = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [reservations, setReservations] = useState([])
  const [calendars, setCalendars] = useState([])
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [showCalendarForm, setShowCalendarForm] = useState(false)
  const [calendarUrl, setCalendarUrl] = useState('')
  const [calendarName, setCalendarName] = useState('')
  const [syncing, setSyncing] = useState(false)

  useEffect(() => {
    if (!user) {
      navigate('/login')
      return
    }
    fetchData()
  }, [user])

  const fetchData = async () => {
    try {
      const [resRes, calRes] = await Promise.all([
        axios.get('/api/reservations', { withCredentials: true }),
        axios.get('/api/calendar', { withCredentials: true })
      ])
      setReservations(resRes.data.reservations)
      setCalendars(calRes.data.calendars)
      setEvents(calRes.data.events)
    } catch (error) {
      console.error('Error fetching data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleCancelReservation = async (id) => {
    if (!confirm('Êtes-vous sûr de vouloir annuler cette réservation ?')) return
    
    try {
      await axios.delete(`/api/reservations?id=${id}`, { withCredentials: true })
      setReservations(reservations.filter(r => r.id !== id))
    } catch (error) {
      console.error('Error cancelling reservation:', error)
    }
  }

  const handleSyncCalendar = async (e) => {
    e.preventDefault()
    setSyncing(true)
    try {
      await axios.post('/api/calendar', {
        calendar_url: calendarUrl,
        calendar_name: calendarName
      }, { withCredentials: true })
      setCalendarUrl('')
      setCalendarName('')
      setShowCalendarForm(false)
      fetchData()
    } catch (error) {
      alert('Erreur lors de la synchronisation du calendrier')
    } finally {
      setSyncing(false)
    }
  }

  const handleDeleteCalendar = async (id) => {
    if (!confirm('Êtes-vous sûr de vouloir supprimer ce calendrier ?')) return
    
    try {
      await axios.delete(`/api/calendar?id=${id}`, { withCredentials: true })
      fetchData()
    } catch (error) {
      console.error('Error deleting calendar:', error)
    }
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-8">Tableau de bord</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <div className="bg-white rounded-xl shadow-md p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-4 flex items-center">
              <Calendar className="h-5 w-5 mr-2" />
              Mes réservations
            </h2>
            
            {reservations.length === 0 ? (
              <p className="text-gray-500 text-center py-8">Aucune réservation</p>
            ) : (
              <div className="space-y-4">
                {reservations.map((reservation) => (
                  <div key={reservation.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-semibold text-gray-800">{reservation.room_name}</h3>
                      <button
                        onClick={() => handleCancelReservation(reservation.id)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                    <div className="text-sm text-gray-600 space-y-1">
                      <p>📍 {reservation.location}</p>
                      <p>📅 {format(new Date(reservation.start_time), 'PPP HH:mm', { locale: fr })} - {format(new Date(reservation.end_time), 'HH:mm', { locale: fr })}</p>
                      <p>💰 {reservation.total_price}€</p>
                      <p className={`inline-block px-2 py-1 rounded text-xs ${
                        reservation.status === 'confirmed' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'
                      }`}>
                        {reservation.status}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div>
          <div className="bg-white rounded-xl shadow-md p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-semibold text-gray-800 flex items-center">
                <Download className="h-5 w-5 mr-2" />
                Calendriers externes
              </h2>
              <button
                onClick={() => setShowCalendarForm(!showCalendarForm)}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center text-sm"
              >
                <Plus className="h-4 w-4 mr-1" />
                Ajouter
              </button>
            </div>

            {showCalendarForm && (
              <form onSubmit={handleSyncCalendar} className="bg-gray-50 rounded-lg p-4 mb-4">
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Nom du calendrier</label>
                    <input
                      type="text"
                      value={calendarName}
                      onChange={(e) => setCalendarName(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="Mon calendrier Google"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">URL iCal</label>
                    <input
                      type="url"
                      value={calendarUrl}
                      onChange={(e) => setCalendarUrl(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="https://calendar.google.com/calendar/ical/..."
                      required
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={syncing}
                    className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 flex items-center justify-center"
                  >
                    {syncing ? (
                      <>
                        <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                        Synchronisation...
                      </>
                    ) : (
                      'Synchroniser'
                    )}
                  </button>
                </div>
              </form>
            )}

            {calendars.length === 0 ? (
              <p className="text-gray-500 text-center py-8">Aucun calendrier externe</p>
            ) : (
              <div className="space-y-3">
                {calendars.map((calendar) => (
                  <div key={calendar.id} className="border border-gray-200 rounded-lg p-4 flex justify-between items-center">
                    <div>
                      <h3 className="font-semibold text-gray-800">{calendar.calendar_name}</h3>
                      <p className="text-sm text-gray-500">
                        Dernière synchro: {calendar.last_synced ? format(new Date(calendar.last_synced), 'PPP HH:mm', { locale: fr }) : 'Jamais'}
                      </p>
                    </div>
                    <button
                      onClick={() => handleDeleteCalendar(calendar.id)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </div>
            )}

            {events.length > 0 && (
              <div className="mt-6">
                <h3 className="font-semibold text-gray-800 mb-3">Événements synchronisés</h3>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {events.slice(0, 10).map((event) => (
                    <div key={event.id} className="bg-blue-50 rounded-lg p-3">
                      <h4 className="font-medium text-gray-800">{event.event_title}</h4>
                      <p className="text-sm text-gray-600">
                        {format(new Date(event.event_start), 'PPP HH:mm', { locale: fr })}
                      </p>
                      {event.event_location && (
                        <p className="text-sm text-gray-500">📍 {event.event_location}</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
