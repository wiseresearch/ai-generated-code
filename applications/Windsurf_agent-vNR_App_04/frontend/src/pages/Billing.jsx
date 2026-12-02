import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { CreditCard, Save } from 'lucide-react'

const Billing = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [billing, setBilling] = useState(null)
  const [loading, setLoading] = useState(true)
  const [success, setSuccess] = useState(false)
  
  const [formData, setFormData] = useState({
    full_name: '',
    address: '',
    card_number: '',
    card_expiry: '',
    card_cvv: ''
  })

  useEffect(() => {
    if (!user) {
      navigate('/login')
      return
    }
    fetchBilling()
  }, [user])

  const fetchBilling = async () => {
    try {
      const response = await axios.get('/api/billing', { withCredentials: true })
      if (response.data.billing) {
        setBilling(response.data.billing)
        setFormData({
          full_name: response.data.billing.full_name,
          address: response.data.billing.address,
          card_number: '',
          card_expiry: response.data.billing.card_expiry,
          card_cvv: ''
        })
      }
    } catch (error) {
      console.error('Error fetching billing:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSuccess(false)
    try {
      await axios.post('/api/billing', formData, { withCredentials: true })
      setSuccess(true)
      fetchBilling()
    } catch (error) {
      alert('Erreur lors de la mise à jour des informations')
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
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-8 flex items-center">
        <CreditCard className="h-8 w-8 mr-3" />
        Informations de facturation
      </h1>

      <div className="bg-white rounded-xl shadow-md p-8">
        {success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg mb-6">
            Informations mises à jour avec succès !
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Nom complet</label>
            <input
              type="text"
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Adresse</label>
            <textarea
              value={formData.address}
              onChange={(e) => setFormData({ ...formData, address: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows="3"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Numéro de carte</label>
            <input
              type="text"
              value={formData.card_number}
              onChange={(e) => setFormData({ ...formData, card_number: e.target.value })}
              placeholder={billing ? '•••• •••• •••• ' + billing.card_number.slice(-4) : '1234 5678 9012 3456'}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Date d'expiration</label>
              <input
                type="text"
                value={formData.card_expiry}
                onChange={(e) => setFormData({ ...formData, card_expiry: e.target.value })}
                placeholder="MM/YY"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">CVV</label>
              <input
                type="text"
                value={formData.card_cvv}
                onChange={(e) => setFormData({ ...formData, card_cvv: e.target.value })}
                placeholder="123"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
                maxLength="4"
              />
            </div>
          </div>

          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 font-semibold flex items-center justify-center"
          >
            <Save className="h-5 w-5 mr-2" />
            Enregistrer les informations
          </button>
        </form>

        <div className="mt-6 p-4 bg-yellow-50 rounded-lg">
          <p className="text-sm text-yellow-700">
            ⚠️ Note: Pour des raisons de sécurité, les informations de carte sont stockées de manière chiffrée. 
            En production, utilisez un processeur de paiement sécurisé comme Stripe.
          </p>
        </div>
      </div>
    </div>
  )
}

export default Billing
