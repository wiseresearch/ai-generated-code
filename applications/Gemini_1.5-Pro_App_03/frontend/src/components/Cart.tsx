import React, { useState, useEffect } from 'react';

interface CartItem {
  id: number;
  name: string;
  price: number;
  quantity: number;
}

export const Cart: React.FC = () => {
  const [cartItems, setCartItems] = useState<CartItem[]>([]);
  const token = localStorage.getItem('token');

  useEffect(() => {
    const localCart = JSON.parse(localStorage.getItem('cart') || '[]');
    // Récupère la liste des produits pour lier les détails (nom, prix)
    fetch('http://localhost:5002/api/products')
      .then((res) => res.json())
      .then((products) => {
        const fullCart = localCart.map((item: any) => {
          const prod = products.find((p: any) => p.id === item.productId);
          return {
            id: item.productId,
            name: prod ? prod.name : 'Produit inconnu',
            price: prod ? prod.price : 0,
            quantity: item.quantity,
          };
        });
        setCartItems(fullCart);
      });
  }, []);

  const handleCheckout = async () => {
    if (cartItems.length === 0) return;
    try {
      const response = await fetch('http://localhost:5002/api/orders', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          items: cartItems.map((item) => ({ productId: item.id, quantity: item.quantity })),
        }),
      });

      if (response.ok) {
        alert('Commande validée avec succès !');
        localStorage.removeItem('cart');
        setCartItems([]);
      } else {
        alert('Erreur lors de la validation de la commande.');
      }
    } catch (err) {
      console.error(err);
    }
  };

  const total = cartItems.reduce((acc, item) => acc + item.price * item.quantity, 0);

  return (
    <div className="p-4 max-w-2xl mx-auto bg-white rounded-lg shadow-sm mt-6">
      <h2 className="text-2xl font-bold mb-4 text-gray-900">Mon Panier</h2>
      {cartItems.length === 0 ? (
        <p className="text-gray-500">Votre panier est vide.</p>
      ) : (
        <div className="space-y-4">
          {cartItems.map((item) => (
            <div key={item.id} className="flex justify-between items-center border-b pb-2">
              <div>
                <h4 className="font-medium text-gray-800">{item.name}</h4>
                <p className="text-sm text-gray-500">
                  {item.price} € x {item.quantity}
                </p>
              </div>
              <span className="font-bold text-gray-900">{item.price * item.quantity} €</span>
            </div>
          ))}
          <div className="flex justify-between font-bold text-lg pt-4">
            <span>Total :</span>
            <span className="text-blue-600">{total.toFixed(2)} €</span>
          </div>
          <button
            onClick={handleCheckout}
            className="w-full mt-4 bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-4 rounded transition-colors"
          >
            Valider et payer la commande
          </button>
        </div>
      )}
    </div>
  );
};
