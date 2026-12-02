import React, { useState, useEffect } from 'react';

interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  stock: number;
}

export const Catalog: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:5002/api/products')
      .then((res) => res.json())
      .then((data) => {
        setProducts(data);
        setLoading(false);
      })
      .catch((err) => console.error('Erreur catalogue:', err));
  }, []);

  const addToCart = (productId: number) => {
    const token = localStorage.getItem('token');
    // Logique simplifiée : gestion via localStorage du panier
    const cart = JSON.parse(localStorage.getItem('cart') || '[]');
    const existingIndex = cart.findIndex((item: any) => item.productId === productId);
    
    if (existingIndex > -1) {
      cart[existingIndex].quantity += 1;
    } else {
      cart.push({ productId, quantity: 1 });
    }
    localStorage.setItem('cart', JSON.stringify(cart));
    alert('Produit ajouté au panier !');
  };

  if (loading) return <p className="text-center p-6 text-gray-500">Chargement du catalogue...</p>;

  return (
    <div className="p-4">
      <h2 className="text-2xl font-bold mb-6 text-gray-900">Notre Catalogue</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {products.map((product) => (
          <div key={product.id} className="bg-white border rounded-lg shadow-sm p-4 flex flex-col justify-between">
            <div>
              <h3 className="text-lg font-bold text-gray-800">{product.name}</h3>
              <p className="text-gray-600 text-sm mt-1">{product.description}</p>
            </div>
            <div className="mt-4">
              <div className="flex justify-between items-center mb-4">
                <span className="text-xl font-extrabold text-blue-600">{product.price} €</span>
                <span className={`text-xs px-2 py-1 rounded ${product.stock > 0 ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                  {product.stock > 0 ? `${product.stock} disponibles` : 'Rupture'}
                </span>
              </div>
              <button
                disabled={product.stock <= 0}
                onClick={() => addToCart(product.id)}
                className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
              >
                {product.stock > 0 ? 'Ajouter au panier' : 'Indisponible'}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
