import { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'

const AuthContext = createContext(null)

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    try {
      const response = await axios.get('/api/auth', { withCredentials: true })
      if (response.data.success) {
        setUser(response.data.user)
      }
    } catch (error) {
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  const login = async (email, password) => {
    const response = await axios.post('/api/auth', { action: 'login', email, password }, { withCredentials: true })
    if (response.data.success) {
      setUser(response.data.user)
      return { success: true }
    }
    return { success: false, error: response.data.error }
  }

  const register = async (email, password, name) => {
    const response = await axios.post('/api/auth', { action: 'register', email, password, name }, { withCredentials: true })
    if (response.data.success) {
      return { success: true }
    }
    return { success: false, error: response.data.error }
  }

  const logout = async () => {
    await axios.post('/api/auth', { action: 'logout' }, { withCredentials: true })
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, checkAuth }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
