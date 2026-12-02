const express = require('express');
const { get, run, all } = require('../db/database');
const { authRequired, sanitizeHtml } = require('../middleware/auth');

const router = express.Router();

router.get('/', authRequired, async (req, res) => {
  try {
    const rows = await all(
      `SELECT p.id, p.content, p.created_at, p.user_id,
              u.name AS author_name, u.avatar_path AS author_avatar, u.role AS author_role
       FROM posts p
       JOIN users u ON u.id = p.user_id
       WHERE u.role = 'user' OR ? = 'admin'
       ORDER BY p.created_at DESC`,
      [req.user.role]
    );

    res.json({
      posts: rows
        .filter((p) => p.author_role !== 'admin' || req.user.role === 'admin')
        .map((p) => ({
          id: p.id,
          content: p.content,
          created_at: p.created_at,
          author: {
            id: p.user_id,
            name: p.author_name,
            avatar_url: p.author_avatar ? `/uploads/avatars/${p.author_avatar}` : null,
          },
          can_delete: req.user.role === 'admin' || p.user_id === req.user.id,
        })),
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.post('/', authRequired, async (req, res) => {
  try {
    const content = sanitizeHtml(req.body.content);
    if (!content) {
      return res.status(400).json({ error: 'Le message ne peut pas être vide.' });
    }

    const result = await run(
      'INSERT INTO posts (user_id, content) VALUES (?, ?)',
      [req.user.id, content]
    );

    const user = await get('SELECT name, avatar_path FROM users WHERE id = ?', [req.user.id]);
    res.status(201).json({
      post: {
        id: result.lastID,
        content,
        created_at: new Date().toISOString(),
        author: {
          id: req.user.id,
          name: user.name,
          avatar_url: user.avatar_path ? `/uploads/avatars/${user.avatar_path}` : null,
        },
        can_delete: true,
      },
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur lors de la publication.' });
  }
});

router.delete('/:id', authRequired, async (req, res) => {
  try {
    const post = await get('SELECT * FROM posts WHERE id = ?', [req.params.id]);
    if (!post) {
      return res.status(404).json({ error: 'Message introuvable.' });
    }
    if (req.user.role !== 'admin' && post.user_id !== req.user.id) {
      return res.status(403).json({ error: 'Vous ne pouvez pas supprimer ce message.' });
    }
    await run('DELETE FROM posts WHERE id = ?', [req.params.id]);
    res.json({ ok: true });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur lors de la suppression.' });
  }
});

module.exports = router;
