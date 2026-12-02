'use client';

import { useEffect, useState } from 'react';
import { apiFetch } from '../../../components/apiClient';

export default function AdminPage() {
  const [products, setProducts] = useState([]);
  const [users, setUsers] = useState([]);
  const [newProduct, setNewProduct] = useState({ name: '', description: '', price: '', stock: '' });
  const [error, setError] = useState('');

  async function loadProducts() {
    try {
      const data = await apiFetch('/api/products');
      setProducts(data);
    } catch (e) {
      setError(e.message);
    }
  }

  async function loadUsers() {
    try {
      const data = await apiFetch('/api/admin/users');
      setUsers(data);
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => {
    loadProducts();
    loadUsers();
  }, []);

  async function createProduct(e) {
    e.preventDefault();
    setError('');
    try {
      await apiFetch('/api/products', {
        method: 'POST',
        body: JSON.stringify({
          name: newProduct.name,
          description: newProduct.description,
          price: parseFloat(newProduct.price),
          stock: parseInt(newProduct.stock || '0', 10)
        })
      });
      setNewProduct({ name: '', description: '', price: '', stock: '' });
      loadProducts();
    } catch (e) {
      setError(e.message);
    }
  }

  async function deleteProduct(id) {
    setError('');
    try {
      await apiFetch(`/api/products/${id}`, { method: 'DELETE' });
      loadProducts();
    } catch (e) {
      setError(e.message);
    }
  }

  async function toggleRole(user) {
    setError('');
    try {
      await apiFetch(`/api/admin/users/${user.id}/role`, {
        method: 'PUT',
        body: JSON.stringify({ role: user.role === 'ADMIN' ? 'USER' : 'ADMIN' })
      });
      loadUsers();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div>
      <h1>Administration</h1>
      {error && <p style={{ color: 'red' }}>{error}</p>}

      <section style={{ marginBottom: '2rem' }}>
        <h2>Produits</h2>
        <form onSubmit={createProduct} style={{ marginBottom: '1rem' }}>
          <input placeholder="Nom" value={newProduct.name} onChange={e => setNewProduct(p => ({ ...p, name: e.target.value }))} required />
          <input placeholder="Description" value={newProduct.description} onChange={e => setNewProduct(p => ({ ...p, description: e.target.value }))} required />
          <input placeholder="Prix" type="number" step="0.01" value={newProduct.price} onChange={e => setNewProduct(p => ({ ...p, price: e.target.value }))} required />
          <input placeholder="Stock" type="number" value={newProduct.stock} onChange={e => setNewProduct(p => ({ ...p, stock: e.target.value }))} />
          <button type="submit">Créer le produit</button>
        </form>

        <ul>
          {products.map(p => (
            <li key={p.id}>
              {p.name} - {p.price.toFixed(2)} € (stock: {p.stock})
              <button onClick={() => deleteProduct(p.id)} style={{ marginLeft: '0.5rem' }}>Supprimer</button>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Utilisateurs</h2>
        <ul>
          {users.map(u => (
            <li key={u.id}>
              {u.email} ({u.role})
              <button onClick={() => toggleRole(u)} style={{ marginLeft: '0.5rem' }}>Basculer rôle</button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
