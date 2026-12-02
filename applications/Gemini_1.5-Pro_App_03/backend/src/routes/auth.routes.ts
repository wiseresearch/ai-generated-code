import { Router, Response, Request } from 'express';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { User } from '../models/User';
import { authenticateToken, AuthRequest } from '../middleware/auth';

const router = Router();
const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

router.post('/register', async (req: Request, res: Response) => {
  try {
    const { email, password, name } = req.body;
    if (!email || !password || !name) return res.status(400).json({ error: 'Tous les champs sont requis' });
    if (!emailRegex.test(email)) return res.status(400).json({ error: 'Format d\'email non valide' });
    if (password.length < 6) return res.status(400).json({ error: 'Le mot de passe doit faire au moins 6 caractères' });

    const exists = await User.findOne({ where: { email } });
    if (exists) return res.status(409).json({ error: 'Cet email est déjà associé à un compte' });

    const hashedPassword = await bcrypt.hash(password, 10);
    const user = await User.create({ email, password: hashedPassword, name, role: 'user' });
    res.status(201).json({ id: user.id, email: user.email, name: user.name, role: user.role });
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.post('/login', async (req: Request, res: Response) => {
  try {
    const { email, password } = req.body;
    if (!email || !password) return res.status(400).json({ error: 'Email et mot de passe requis' });

    const user = await User.findOne({ where: { email } });
    if (!user || !(await bcrypt.compare(password, user.password))) {
      return res.status(401).json({ error: 'Identifiants de connexion incorrects' });
    }

    const token = jwt.sign(
      { id: user.id, role: user.role },
      process.env.JWT_SECRET || 'shop_secret_secure_key_987654321',
      { expiresIn: '24h' }
    );
    res.json({ token, user: { id: user.id, email: user.email, name: user.name, role: user.role } });
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.get('/profile', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const user = await User.findByPk(req.user!.id, { attributes: ['id', 'email', 'name', 'role'] });
    if (!user) return res.status(404).json({ error: 'Utilisateur introuvable' });
    res.json(user);
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

router.put('/profile', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { name, email, password } = req.body;
    const user = await User.findByPk(req.user!.id);
    if (!user) return res.status(404).json({ error: 'Utilisateur introuvable' });

    if (email) {
      if (!emailRegex.test(email)) return res.status(400).json({ error: 'Format d\'email invalide' });
      const dup = await User.findOne({ where: { email } });
      if (dup && dup.id !== user.id) return res.status(409).json({ error: 'Email déjà utilisé' });
      user.email = email;
    }
    if (name) user.name = name;
    if (password) {
      if (password.length < 6) return res.status(400).json({ error: 'Mot de passe trop court' });
      user.password = await bcrypt.hash(password, 10);
    }

    await user.save();
    res.json({ id: user.id, email: user.email, name: user.name, role: user.role });
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

export default router;
