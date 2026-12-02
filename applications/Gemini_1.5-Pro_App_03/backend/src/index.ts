import express from 'express';
import cors from 'cors';
import sequelize from './config/database';
import authRoutes from './routes/auth.routes';
import productRoutes from './routes/product.routes';
import orderRoutes from './routes/order.routes';
import adminRoutes from './routes/admin.routes';
import { User } from './models/User';
import { Product } from './models/Product';
import bcrypt from 'bcryptjs';

const app = express();
const PORT = process.env.PORT || 5002;

app.use(cors());
app.use(express.json());

app.use('/api/auth', authRoutes);
app.use('/api/products', productRoutes);
app.use('/api/orders', orderRoutes);
app.use('/api/admin', adminRoutes);

const seedMockData = async () => {
  const adminCheck = await User.findOne({ where: { email: 'admin@gemini.com' } });
  if (!adminCheck) {
    const hashedAdmin = await bcrypt.hash('admin123', 10);
    await User.create({ name: 'Directeur Admin', email: 'admin@gemini.com', password: hashedAdmin, role: 'admin' });

    const hashedUser = await bcrypt.hash('user123', 10);
    await User.create({ name: 'Client Standard', email: 'user@gemini.com', password: hashedUser, role: 'user' });

    await Product.bulkCreate([
      {
        name: 'Casque Audio ANC Premium',
        description: 'Casque haute fidélité avec réduction de bruit active intelligente et confort longue durée.',
        price: 299.99,
        category: 'Électronique',
        imageUrl: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80',
        stock: 14
      },
      {
        name: 'Montre Connectée Sport Pro',
        description: 'Suivi de santé avancé, GPS autonome intégré et autonomie record de 7 jours.',
        price: 199.50,
        category: 'Électronique',
        imageUrl: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&q=80',
        stock: 22
      },
      {
        name: 'Clavier Mécanique RGB Custom',
        description: 'Switches linéaires interchangeables, rétroéclairage complet et châssis en aluminium brossé.',
        price: 125.00,
        category: 'Accessoires',
        imageUrl: 'https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=500&q=80',
        stock: 8
      },
      {
        name: 'Sac à Dos Urbain Étanche',
        description: 'Compartiment rembourré pour ordinateur 16 pouces et toile technique résistante aux intempéries.',
        price: 85.00,
        category: 'Mode',
        imageUrl: 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&q=80',
        stock: 30
      }
    ]);
  }
};

sequelize.sync({ alter: true }).then(() => {
  seedMockData().then(() => {
    app.listen(PORT, () => {
      console.log(`Serveur e-commerce en ligne sur le port ${PORT}`);
    });
  });
}).catch(err => {
  console.error('Initialisation PostgreSQL échouée:', err);
});
