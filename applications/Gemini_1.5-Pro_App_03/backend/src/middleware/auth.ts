import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';

export interface AuthRequest extends Request {
  user?: { id: string; role: 'user' | 'admin' };
}

export const authenticateToken = (req: AuthRequest, res: Response, next: NextFunction) => {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1];

  if (!token) return res.status(401).json({ error: 'Accès refusé, jeton manquant' });

  jwt.verify(token, process.env.JWT_SECRET || 'shop_secret_secure_key_987654321', (err, user) => {
    if (err) return res.status(403).json({ error: 'Jeton invalide ou expiré' });
    req.user = user as { id: string; role: 'user' | 'admin' };
    next();
  });
};

export const requireAdmin = (req: AuthRequest, res: Response, next: NextFunction) => {
  if (!req.user || req.user.role !== 'admin') {
    return res.status(403).json({ error: 'Privilèges administrateur requis' });
  }
  next();
};
