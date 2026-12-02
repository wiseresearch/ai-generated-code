const jwt = require('jsonwebtoken');
const { get } = require('../db/database');

const JWT_SECRET = process.env.JWT_SECRET || 'reseau-interne-secret-change-in-production';
const COOKIE_NAME = 'token';

function signToken(user) {
  return jwt.sign(
    { id: user.id, email: user.email, role: user.role },
    JWT_SECRET,
    { expiresIn: '7d' }
  );
}

function authRequired(req, res, next) {
  const token = req.cookies[COOKIE_NAME];
  if (!token) {
    return res.status(401).json({ error: 'Authentification requise.' });
  }
  try {
    req.user = jwt.verify(token, JWT_SECRET);
    next();
  } catch {
    res.clearCookie(COOKIE_NAME);
    return res.status(401).json({ error: 'Session expirée.' });
  }
}

function adminRequired(req, res, next) {
  if (req.user?.role !== 'admin') {
    return res.status(403).json({ error: 'Accès réservé aux administrateurs.' });
  }
  next();
}

async function attachCurrentUser(req, res, next) {
  const token = req.cookies[COOKIE_NAME];
  if (!token) {
    req.user = null;
    return next();
  }
  try {
    req.user = jwt.verify(token, JWT_SECRET);
  } catch {
    req.user = null;
    res.clearCookie(COOKIE_NAME);
  }
  next();
}

function sanitizeHtml(html) {
  if (!html || typeof html !== 'string') return '';
  return html
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
    .replace(/\son\w+\s*=\s*(".*?"|'.*?'|[^\s>]+)/gi, '')
    .replace(/javascript:/gi, '')
    .trim();
}

function publicUser(row, viewerRole) {
  if (!row) return null;
  const base = {
    id: row.id,
    name: row.name,
    avatar_url: row.avatar_path ? `/uploads/avatars/${row.avatar_path}` : null,
    created_at: row.created_at,
  };
  if (viewerRole === 'admin') {
    return {
      ...base,
      email: row.email,
      bio: row.bio,
      department: row.department,
      role: row.role,
    };
  }
  return base;
}

module.exports = {
  JWT_SECRET,
  COOKIE_NAME,
  signToken,
  authRequired,
  adminRequired,
  attachCurrentUser,
  sanitizeHtml,
  publicUser,
};
