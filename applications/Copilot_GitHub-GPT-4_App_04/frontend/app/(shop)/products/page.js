'use client';

import { useEffect, useState } from 'react';
import { apiFetch } from '../../../components/apiClient';

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch('/api/products');
        setProducts(data);
      } catch (e) {
        console.error(e);
      }
    }
    load();
  }, []);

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

  function addToCart(product) {
    setCart(prev => {
      const existing = prev.find(i => i.productId === product.id);
      if (existing) {
        return prev.map(i =>
          i.productId === product.id ? { ...i, quantity: i.quantity + 1 } : i
        );
      }
      return [...prev, { productId: product.id, name: product.name, price: product.price, quantity: 1 }];
    });
  }

  return (
    <div>
      <h1>Catalogue de produits</h1>
      <ul>
        {products.map(p => (
          <li key={p.id} style={{ marginBottom: '1rem' }}>
            <strong>{p.name}</strong> - {p.price.toFixed(2)} €
            <br />
            <small>{p.description}</small>
            <br />
            <button onClick={() => addToCart(p)}>Ajouter au panier</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
