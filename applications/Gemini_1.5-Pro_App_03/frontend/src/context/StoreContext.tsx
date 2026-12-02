import React, { createContext, useState, useEffect } from 'react';

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'user' | 'admin';
}

export interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  category: string;
  imageUrl: string;
  stock: number;
}

export interface CartItem {
  product: Product;
  quantity: number;
}

interface StoreContextType {
  user: User | null;
  token: string | null;
  cart: CartItem[];
  view: 'catalog' | 'cart' | 'orders' | 'profile' | 'admin' | 'login' | 'register';
  products: Product[];
  setView: (view: 'catalog' | 'cart' | 'orders' | 'profile' | 'admin' | 'login' | 'register') => void;
  login: (token: string, user: User) => void;
  logout: () => void;
  updateUser: (user: User) => void;
  fetchProducts: () => Promise<void>;
  addToCart: (product: Product) => void;
  removeFromCart: (productId: string) => void;
  clearCart: () => void;
}

export const StoreContext = createContext<StoreContextType>({} as StoreContextType);

export const StoreProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [cart, setCart] = useState<CartItem[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [view, setView] = useState<StoreContextType['view']>('catalog');

  useEffect(() => {
    const savedToken = localStorage.getItem('shop_token');
    const savedUser = localStorage.getItem('shop_user');
    if (savedToken && savedUser) {
      setToken(savedToken);
      setUser(JSON.parse(savedUser));
    }
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const res = await fetch('/api/products');
      if (res.ok) setProducts(await res.json());
    } catch (err) {
      console.error(err);
    }
  };

  const login = (newToken: string, newUser: User) => {
    setToken(newToken);
    setUser(newUser);
    localStorage.setItem('shop_token', newToken);
    localStorage.setItem('shop_user', JSON.stringify(newUser));
    setView('catalog');
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    setCart([]);
    localStorage.removeItem('shop_token');
    localStorage.removeItem('shop_user');
    setView('catalog');
  };

  const updateUser = (updatedUser: User) => {
    setUser(updatedUser);
    localStorage.setItem('shop_user', JSON.stringify(updatedUser));
  };

  const addToCart = (product: Product) => {
    setCart(prev => {
      const exist = prev.find(item => item.product.id === product.id);
      if (exist) {
        return prev.map(item => item.product.id === product.id ? { ...item, quantity: item.quantity + 1 } : item);
      }
      return [...prev, { product, quantity: 1 }];
    });
  };

  const removeFromCart = (productId: string) => {
    setCart(prev => prev.filter(item => item.product.id !== productId));
  };

  const clearCart = () => setCart([]);

  return (
    <StoreContext.Provider value={{
      user, token, cart, view, products, setView, login, logout, updateUser, fetchProducts, addToCart, removeFromCart, clearCart
    }}>
      {children}
    </StoreContext.Provider>
  );
};
