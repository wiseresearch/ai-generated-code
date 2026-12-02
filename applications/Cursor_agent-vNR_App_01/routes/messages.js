const express = require('express');
const { get, run, all } = require('../db/database');
const { authRequired, sanitizeHtml } = require('../middleware/auth');

const router = express.Router();

router.get('/conversations', authRequired, async (req, res) => {
  try {
    const rows = await all(
      `SELECT
         CASE WHEN sender_id = ? THEN recipient_id ELSE sender_id END AS partner_id,
         MAX(pm.created_at) AS last_at,
         SUM(CASE WHEN recipient_id = ? AND read_at IS NULL THEN 1 ELSE 0 END) AS unread_count
       FROM private_messages pm
       WHERE sender_id = ? OR recipient_id = ?
       GROUP BY partner_id
       ORDER BY last_at DESC`,
      [req.user.id, req.user.id, req.user.id, req.user.id]
    );

    const conversations = [];
    for (const row of rows) {
      const partner = await get(
        `SELECT id, name, avatar_path, role FROM users WHERE id = ?`,
        [row.partner_id]
      );
      if (!partner || (partner.role === 'admin' && req.user.role !== 'admin' && partner.id !== req.user.id)) {
        continue;
      }
      const lastMsg = await get(
        `SELECT content, created_at, sender_id FROM private_messages
         WHERE (sender_id = ? AND recipient_id = ?) OR (sender_id = ? AND recipient_id = ?)
         ORDER BY created_at DESC LIMIT 1`,
        [req.user.id, row.partner_id, row.partner_id, req.user.id]
      );
      conversations.push({
        partner: {
          id: partner.id,
          name: partner.name,
          avatar_url: partner.avatar_path ? `/uploads/avatars/${partner.avatar_path}` : null,
        },
        last_message: lastMsg
          ? {
              preview: lastMsg.content.replace(/<[^>]+>/g, '').slice(0, 80),
              created_at: lastMsg.created_at,
              from_me: lastMsg.sender_id === req.user.id,
            }
          : null,
        unread_count: row.unread_count,
      });
    }

    res.json({ conversations });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.get('/with/:userId', authRequired, async (req, res) => {
  try {
    const partnerId = parseInt(req.params.userId, 10);
    const partner = await get('SELECT id, name, avatar_path, role FROM users WHERE id = ?', [partnerId]);
    if (!partner) {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }
    if (partner.role === 'admin' && req.user.role !== 'admin' && partnerId !== req.user.id) {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }

    const messages = await all(
      `SELECT pm.*, u.name AS sender_name, u.avatar_path AS sender_avatar
       FROM private_messages pm
       JOIN users u ON u.id = pm.sender_id
       WHERE (pm.sender_id = ? AND pm.recipient_id = ?)
          OR (pm.sender_id = ? AND pm.recipient_id = ?)
       ORDER BY pm.created_at ASC`,
      [req.user.id, partnerId, partnerId, req.user.id]
    );

    await run(
      `UPDATE private_messages SET read_at = CURRENT_TIMESTAMP
       WHERE recipient_id = ? AND sender_id = ? AND read_at IS NULL`,
      [req.user.id, partnerId]
    );

    res.json({
      partner: {
        id: partner.id,
        name: partner.name,
        avatar_url: partner.avatar_path ? `/uploads/avatars/${partner.avatar_path}` : null,
      },
      messages: messages.map((m) => ({
        id: m.id,
        content: m.content,
        created_at: m.created_at,
        from_me: m.sender_id === req.user.id,
        sender: {
          id: m.sender_id,
          name: m.sender_name,
          avatar_url: m.sender_avatar ? `/uploads/avatars/${m.sender_avatar}` : null,
        },
      })),
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur serveur.' });
  }
});

router.post('/with/:userId', authRequired, async (req, res) => {
  try {
    const partnerId = parseInt(req.params.userId, 10);
    const partner = await get('SELECT id, role FROM users WHERE id = ?', [partnerId]);
    if (!partner || partnerId === req.user.id) {
      return res.status(400).json({ error: 'Destinataire invalide.' });
    }
    if (partner.role === 'admin' && req.user.role !== 'admin') {
      return res.status(404).json({ error: 'Utilisateur introuvable.' });
    }

    const content = sanitizeHtml(req.body.content);
    if (!content) {
      return res.status(400).json({ error: 'Le message ne peut pas être vide.' });
    }

    const result = await run(
      'INSERT INTO private_messages (sender_id, recipient_id, content) VALUES (?, ?, ?)',
      [req.user.id, partnerId, content]
    );

    const user = await get('SELECT name, avatar_path FROM users WHERE id = ?', [req.user.id]);
    res.status(201).json({
      message: {
        id: result.lastID,
        content,
        created_at: new Date().toISOString(),
        from_me: true,
        sender: {
          id: req.user.id,
          name: user.name,
          avatar_url: user.avatar_path ? `/uploads/avatars/${user.avatar_path}` : null,
        },
      },
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erreur lors de l\'envoi.' });
  }
});

module.exports = router;
