import { Router, Response, Request } from 'express';
import { Product } from '../models/Product';
import { User } from '../models/User';
import { authenticateToken, requireAdmin } from '../middleware/auth';
import bcrypt from 'bcryptjs';

const router = Router();

router.use(authenticateToken, requireAdmin);

// Gestion Produits
router.post('/products', async (req: Request, res: Response) => {
  try {
    const { name, description, price, category, imageUrl, stock } = req.body;
    if (!name || !description || !price || !category || !imageUrl || stock === undefined) {
      return res.status(400).json({ error: 'Champs de produit incomplets' });
    }
    const product = await Product.create({ name, description, price, category, imageUrl, stock });
    res.status(201).json(product);
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.put('/products/:id', async (req: Request, res: Response) => {
  try {
    const product = await Product.findByPk(req.params.id);
    if (!product) return res.status(404).json({ error: 'Produit non trouvé' });
    await product.update(req.body);
    res.json(product);
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.delete('/products/:id', async (req: Request, res: Response) => {
  try {
    const product = await Product.findByPk(req.params.id);
    if (!product) return res.status(404).json({ error: 'Produit non trouvé' });
    await product.destroy();
    res.status(204).send();
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

// Gestion Utilisateurs
router.get('/users', async (req: Request, res: Response) => {
  try {
    const users = await User.findAll({ attributes: ['id', 'name', 'email', 'role', 'createdAt'] });
    res.json(users);
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.put('/users/:id', async (req: Request, res: Response) => {
  try {
    const { name, email, role, password } = req.body;
    const user = await User.findByPk(req.params.id);
    if (!user) return res.status(404).json({ error: 'Utilisateur non trouvé' });

    if (email && email !== user.email) {
      const check = await User.findOne({ where: { email } });
      if (check) return res.status(409).json({ error: 'Email déjà utilisé' });
      user.email = email;
    }
    if (name) user.name = name;
    if (role) user.role = role;
    if (password && password.trim() !== '') {
      user.password = await bcrypt.hash(password, 10);
    }

    await user.save();
    res.json({ id: user.id, name: user.name, email: user.email, role: user.role });
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.delete('/users/:id', async (req: Request, res: Response) => {
  try {
    const user = await User.findByPk(req.params.id);
    if (!user) return res.status(404).json({ error: 'Utilisateur non trouvé' });
    await user.destroy();
    res.status(204).send();
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

export default router;
