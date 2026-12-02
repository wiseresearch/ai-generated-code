import './globals.css';

export const metadata = {
  title: 'Ecommerce Platform',
  description: 'Ecommerce platform copilot'
};

export default function RootLayout({ children }) {
  return (
    <html lang="fr">
      <body>
        <header style={{ padding: '1rem', borderBottom: '1px solid #ddd' }}>
          <a href="/" style={{ marginRight: '1rem' }}>Accueil</a>
          <a href="/products" style={{ marginRight: '1rem' }}>Produits</a>
          <a href="/cart" style={{ marginRight: '1rem' }}>Panier</a>
          <a href="/orders" style={{ marginRight: '1rem' }}>Commandes</a>
          <a href="/admin" style={{ marginRight: '1rem' }}>Admin</a>
          <a href="/login" style={{ marginRight: '1rem' }}>Connexion</a>
          <a href="/register">Inscription</a>
        </header>
        <main style={{ padding: '1rem' }}>{children}</main>
      </body>
    </html>
  );
}
