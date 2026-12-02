const express = require('express');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { get, run, all } = require('../db/database');
const { authRequired, adminRequired, publicUser } = require('../middleware/auth');

const router = express.Router();

const AVATAR_DIR = path.join(__dirname, '..', 'uploads', 'avatars');
if (!fs.existsSync(AVATAR_DIR)) {
  fs.mkdirSync(AVATAR_DIR, { recursive: true });
}

const storage = multer.diskStorage({
  destination: AVATAR_DIR,
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    cb(null, `user-${req.user.id}-${Date.now()}${ext}`);
  },
});

const upload = multer({
  storage,
  limits: { fileSize: 2 * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    const allowed = ['.jpg', '.jpeg', '.png', '.gif', '.webp'];
    const ext = path.extname(file.originalname).toLowerCase();
    if (allowed.includes(ext)) cb(null, true);
    else cb(new Error('Format d\'image non supporté.'));
  },
});

router.get('/', authRequired, async (req, res) => {
  try {
    const isAdmin = req.user.role === 'admin';
    const rows = await all(
      isAdmin
        ? 'SELECT id, name, avatar_path, created_at FROM users ORDER BY name'
        : `SELECT id, name, avatar_path, created_at FROM users
           WHERE role = 'user' ORDER BY name`
    );
    res.json({
      users: rows.map((r) => publicUser(r, req.user.role)),
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.get('/admin/all', authRequired, adminRequired, async (req, res) => {
  try {
    const rows = await all('SELECT * FROM users ORDER BY created_at DESC');
    res.json({ users: rows.map((r) => publicUser(r, 'admin')) });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.get('/:id', authRequired, async (req, res) => {
  try {
    const user = await get('SELECT * FROM users WHERE id = ?', [req.params.id]);
    if (!user) {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }
    if (user.role === 'admin' && req.user.role !== 'admin' && req.user.id !== user.id) {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }
    res.json({ user: publicUser(user, req.user.role) });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.put('/me', authRequired, upload.single('avatar'), async (req, res) => {
  try {
    const { name, bio, department } = req.body;
    const current = await get('SELECT * FROM users WHERE id = ?', [req.user.id]);
    if (!current) {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }

    let avatarPath = current.avatar_path;
    if (req.file) {
      if (avatarPath) {
        const oldPath = path.join(AVATAR_DIR, avatarPath);
        if (fs.existsSync(oldPath)) fs.unlinkSync(oldPath);
      }
      avatarPath = req.file.filename;
    }

    await run(
      `UPDATE users SET name = ?, bio = ?, department = ?, avatar_path = ? WHERE id = ?`,
      [
        (name || current.name).trim(),
        (bio ?? current.bio).trim(),
        (department ?? current.department).trim(),
        avatarPath,
        req.user.id,
      ]
    );

    const updated = await get('SELECT * FROM users WHERE id = ?', [req.user.id]);
    res.json({
      user: {
        ...publicUser(updated, updated.role),
        email: updated.email,
        bio: updated.bio,
        department: updated.department,
        is_admin: updated.role === 'admin',
      },
    });
  } catch (err) {
    console.error(err);
    if (err.message?.includes('Format')) {
      return res.status(400).json({ error: err.message });
    }
    res.status(500).json({ error: 'Erreur lors de la mise à jour du profil.' });
  }
});

module.exports = router;
