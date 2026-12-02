import React, { useState, useEffect } from 'react';

interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  stock: number;
}

export const AdminPanel: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [stock, setStock] = useState('');
  const token = localStorage.getItem('token');

  const fetchProducts = async () => {
    try {
      const response = await fetch('http://localhost:5002/api/products');
      const data = await response.json();
      setProducts(data);
    } catch (err) {
      console.error('Erreur chargement produits', err);
    }
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  const handleAddProduct = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await fetch('http://localhost:5002/api/admin/products', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ name, description, price: Number(price), stock: Number(stock) }),
      });
      if (response.ok) {
        setName('');
        setDescription('');
        setPrice('');
        setStock('');
        fetchProducts();
      }
    } catch (err) {
      console.error('Erreur ajout produit', err);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      const response = await fetch(`http://localhost:5002/api/admin/products/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) fetchProducts();
    } catch (err) {
      console.error('Erreur suppression', err);
    }
  };

  return (
    <div className="space-y-8 p-4">
      <h2 className="text-3xl font-extrabold text-gray-900">Panel Administration</h2>
      
      {/* Formulaire */}
      <form onSubmit={handleAddProduct} className="bg-white p-6 rounded-lg shadow space-y-4 max-w-xl">
        <h3 className="text-xl font-bold text-gray-700">Ajouter un produit</h3>
        <input type="text" placeholder="Nom" value={name} onChange={e => setName(e.target.value)} required className="w-full p-2 border rounded bg-gray-50"/>
        <textarea placeholder="Description" value={description} onChange={e => setDescription(e.target.value)} required className="w-full p-2 border rounded bg-gray-50"/>
        <div className="grid grid-cols-2 gap-4">
          <input type="number" step="0.01" placeholder="Prix (€)" value={price} onChange={e => setPrice(e.target.value)} required className="p-2 border rounded bg-gray-50"/>
          <input type="number" placeholder="Stock" value={stock} onChange={e => setStock(e.target.value)} required className="p-2 border rounded bg-gray-50"/>
        </div>
        <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">Ajouter</button>
      </form>

      {/* Tableau des stocks */}
      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Nom</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Prix</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Stock</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {products.map((product) => (
              <tr key={product.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{product.name}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{product.price} €</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{product.stock}</td>
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button onClick={() => handleDelete(product.id)} className="text-red-600 hover:text-red-900">Supprimer</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
