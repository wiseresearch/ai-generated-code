'use client';

import { useEffect, useState } from 'react';
import { apiFetch } from '../../../components/apiClient';

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      setError('');
      try {
        const data = await apiFetch('/api/orders/me');
        setOrders(data);
      } catch (e) {
        setError(e.message);
      }
    }
    load();
  }, []);

  return (
    <div>
      <h1>Historique des commandes</h1>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      {orders.length === 0 && <p>Aucune commande.</p>}
      <ul>
        {orders.map(order => (
          <li key={order.id} style={{ marginBottom: '1rem' }}>
            <strong>Commande #{order.id}</strong> - {new Date(order.createdAt).toLocaleString()} - {order.status}
            <br />
            Total: {order.total.toFixed(2)} €
            <ul>
              {order.items.map(item => (
                <li key={item.id}>
                  {item.product.name} x {item.quantity} - {(item.price * item.quantity).toFixed(2)} €
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
    </div>
  );
}
