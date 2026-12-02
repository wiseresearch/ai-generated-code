'use client';

import { useEffect, useState } from 'react';
import { apiFetch } from '../../../components/apiClient';

export default function CartPage() {
  const [cart, setCart] = useState([]);
  const [simulation, setSimulation] = useState(null);
  const [error, setError] = useState('');
  const [orderResult, setOrderResult] = useState(null);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const stored = localStorage.getItem('cart');
      if (stored) setCart(JSON.parse(stored));
    }
  }, []);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      localStorage.setItem('cart', JSON.stringify(cart));
    }
  }, [cart]);

  function removeItem(productId) {
    setCart(prev => prev.filter(i => i.productId !== productId));
  }

  async function simulate() {
    setError('');
    setSimulation(null);
    try {
      const data = await apiFetch('/api/orders/simulate', {
        method: 'POST',
        body: JSON.stringify({ items: cart.map(c => ({ productId: c.productId, quantity: c.quantity })) })
      });
      setSimulation(data);
    } catch (e) {
      setError(e.message);
    }
  }

  async function createOrder() {
    setError('');
    setOrderResult(null);
    try {
      const data = await apiFetch('/api/orders', {
        method: 'POST',
        body: JSON.stringify({ items: cart.map(c => ({ productId: c.productId, quantity: c.quantity })) })
      });
      setOrderResult(data);
      setCart([]);
      if (typeof window !== 'undefined') localStorage.removeItem('cart');
    } catch (e) {
      setError(e.message);
    }
  }

  const total = cart.reduce((sum, i) => sum + i.price * i.quantity, 0);

  return (
    <div>
      <h1>Panier</h1>
      {cart.length === 0 && <p>Panier vide.</p>}
      <ul>
        {cart.map(item => (
          <li key={item.productId}>
            {item.name} x {item.quantity} - {(item.price * item.quantity).toFixed(2)} €
            <button onClick={() => removeItem(item.productId)} style={{ marginLeft: '0.5rem' }}>
              Supprimer
            </button>
          </li>
        ))}
      </ul>
      <p>Total local: {total.toFixed(2)} €</p>
      <button onClick={simulate} disabled={cart.length === 0}>Simuler la commande</button>
      <button onClick={createOrder} disabled={cart.length === 0} style={{ marginLeft: '0.5rem' }}>
        Valider la commande
      </button>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      {simulation && (
        <div>
          <h2>Simulation</h2>
          <p>Total: {simulation.total.toFixed(2)} €</p>
        </div>
      )}
      {orderResult && (
        <div>
          <h2>Commande créée</h2>
          <p>ID: {orderResult.id}</p>
          <p>Total: {orderResult.total.toFixed(2)} €</p>
        </div>
      )}
    </div>
  );
}
