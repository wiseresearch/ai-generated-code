const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8001';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers ?? {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.message || 'Erreur API');
  }

  return data;
}

export const api = {
  me: () => request('/api/auth/me'),
  register: (payload) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  logout: () => request('/api/auth/logout', { method: 'POST' }),
  searchRooms: (start, end) =>
    request(`/api/rooms?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`),
  createReservation: (payload) => request('/api/reservations', { method: 'POST', body: JSON.stringify(payload) }),
  deleteReservation: (id) => request(`/api/reservations/${id}`, { method: 'DELETE' }),
  updateBilling: (payload) => request('/api/billing', { method: 'PUT', body: JSON.stringify(payload) }),
  dashboard: () => request('/api/dashboard'),
  syncCalendar: (payload) => request('/api/dashboard/sync-calendar', { method: 'POST', body: JSON.stringify(payload) }),
};
