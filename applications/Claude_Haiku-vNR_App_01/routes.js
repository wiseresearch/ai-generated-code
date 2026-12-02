const express = require('express');
const router = express.Router();
const bcrypt = require('bcryptjs');
const { authenticateToken, generateToken, requireAdmin } = require('./middleware');
const { runAsync, getAsync, allAsync } = require('./database');
const path = require('path');
const fs = require('fs');

const uploadsDir = path.join(__dirname, 'uploads');

// ==================== AUTHENTIFICATION ====================

// Inscription
router.post('/api/register', async (req, res) => {
  try {
    const { email, username, password, firstName, lastName } = req.body;

    if (!email || !username || !password) {
      return res.status(400).json({ error: 'Email, username et password requis' });
    }

    const hashedPassword = await bcrypt.hash(password, 10);

    const result = await runAsync(
      `INSERT INTO users (email, username, password, firstName, lastName, role)
       VALUES (?, ?, ?, ?, ?, 'user')`,
      [email, username, hashedPassword, firstName || '', lastName || '']
    );

    const user = await getAsync('SELECT * FROM users WHERE id = ?', [result.lastID]);
    const token = generateToken(user);

    res.status(201).json({
      message: 'Utilisateur créé avec succès',
      token,
      user: {
        id: user.id,
        email: user.email,
        username: user.username,
        firstName: user.firstName,
        lastName: user.lastName,
        role: user.role
      }
    });
  } catch (err) {
    console.error('Erreur inscription:', err);
    res.status(500).json({ error: 'Erreur lors de l\'inscription' });
  }
});

// Connexion
router.post('/api/login', async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({ error: 'Email et password requis' });
    }

    const user = await getAsync('SELECT * FROM users WHERE email = ?', [email]);

    if (!user) {
      return res.status(401).json({ error: 'Identifiants invalides' });
    }

    const validPassword = await bcrypt.compare(password, user.password);

    if (!validPassword) {
      return res.status(401).json({ error: 'Identifiants invalides' });
    }

    const token = generateToken(user);

    res.json({
      message: 'Connexion réussie',
      token,
      user: {
        id: user.id,
        email: user.email,
        username: user.username,
        firstName: user.firstName,
        lastName: user.lastName,
        avatar: user.avatar,
        bio: user.bio,
        role: user.role
      }
    });
  } catch (err) {
    console.error('Erreur connexion:', err);
    res.status(500).json({ error: 'Erreur lors de la connexion' });
  }
});

// ==================== PROFIL ====================

// Obtenir le profil de l'utilisateur connecté
router.get('/api/profile', authenticateToken, async (req, res) => {
  try {
    const user = await getAsync('SELECT * FROM users WHERE id = ?', [req.user.id]);

    if (!user) {
      return res.status(404).json({ error: 'Utilisateur non trouvé' });
    }

    res.json({
      id: user.id,
      email: user.email,
      username: user.username,
      firstName: user.firstName,
      lastName: user.lastName,
      bio: user.bio,
      avatar: user.avatar,
      role: user.role,
      createdAt: user.createdAt
    });
  } catch (err) {
    console.error('Erreur profil:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération du profil' });
  }
});

// Obtenir le profil d'un autre utilisateur (limité pour les non-admins)
router.get('/api/profile/:userId', authenticateToken, async (req, res) => {
  try {
    const userId = req.params.userId;
    const user = await getAsync('SELECT * FROM users WHERE id = ?', [userId]);

    if (!user) {
      return res.status(404).json({ error: 'Utilisateur non trouvé' });
    }

    // Les admins voient tout, les autres utilisateurs seulement les infos publiques
    if (req.user.role === 'admin') {
      res.json({
        id: user.id,
        email: user.email,
        username: user.username,
        firstName: user.firstName,
        lastName: user.lastName,
        bio: user.bio,
        avatar: user.avatar,
        role: user.role,
        createdAt: user.createdAt
      });
    } else {
      res.json({
        id: user.id,
        username: user.username,
        firstName: user.firstName,
        lastName: user.lastName,
        bio: user.bio,
        avatar: user.avatar,
        createdAt: user.createdAt
      });
    }
  } catch (err) {
    console.error('Erreur profil:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération du profil' });
  }
});

// Mettre à jour le profil
router.put('/api/profile', authenticateToken, async (req, res) => {
  try {
    const { firstName, lastName, bio } = req.body;

    await runAsync(
      `UPDATE users SET firstName = ?, lastName = ?, bio = ?, updatedAt = CURRENT_TIMESTAMP
       WHERE id = ?`,
      [firstName || '', lastName || '', bio || '', req.user.id]
    );

    const user = await getAsync('SELECT * FROM users WHERE id = ?', [req.user.id]);

    res.json({
      message: 'Profil mis à jour',
      user: {
        id: user.id,
        email: user.email,
        username: user.username,
        firstName: user.firstName,
        lastName: user.lastName,
        bio: user.bio,
        avatar: user.avatar,
        role: user.role
      }
    });
  } catch (err) {
    console.error('Erreur mise à jour profil:', err);
    res.status(500).json({ error: 'Erreur lors de la mise à jour du profil' });
  }
});

// Télécharger un avatar
router.post('/api/upload-avatar', authenticateToken, async (req, res) => {
  try {
    if (!req.files || !req.files.avatar) {
      return res.status(400).json({ error: 'Aucun fichier fourni' });
    }

    const avatar = req.files.avatar;
    const filename = `avatar_${req.user.id}_${Date.now()}.jpg`;
    const filepath = path.join(uploadsDir, filename);

    await avatar.mv(filepath);

    await runAsync(
      'UPDATE users SET avatar = ? WHERE id = ?',
      [filename, req.user.id]
    );

    res.json({
      message: 'Avatar téléchargé avec succès',
      avatar: filename
    });
  } catch (err) {
    console.error('Erreur upload avatar:', err);
    res.status(500).json({ error: 'Erreur lors du téléchargement' });
  }
});

// ==================== MUR PUBLIC ====================

// Obtenir tous les messages publics
router.get('/api/wall', authenticateToken, async (req, res) => {
  try {
    const posts = await allAsync(`
      SELECT p.id, p.userId, p.content, p.richContent, p.createdAt,
             u.username, u.firstName, u.lastName, u.avatar
      FROM wall_posts p
      JOIN users u ON p.userId = u.id
      ORDER BY p.createdAt DESC
      LIMIT 100
    `);

    res.json(posts);
  } catch (err) {
    console.error('Erreur wall:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération des messages' });
  }
});

// Poster un message public
router.post('/api/wall', authenticateToken, async (req, res) => {
  try {
    const { content, richContent } = req.body;

    if (!content) {
      return res.status(400).json({ error: 'Contenu requis' });
    }

    const result = await runAsync(
      `INSERT INTO wall_posts (userId, content, richContent)
       VALUES (?, ?, ?)`,
      [req.user.id, content, richContent || '']
    );

    const post = await getAsync(`
      SELECT p.id, p.userId, p.content, p.richContent, p.createdAt,
             u.username, u.firstName, u.lastName, u.avatar
      FROM wall_posts p
      JOIN users u ON p.userId = u.id
      WHERE p.id = ?
    `, [result.lastID]);

    res.status(201).json(post);
  } catch (err) {
    console.error('Erreur posting:', err);
    res.status(500).json({ error: 'Erreur lors de la publication' });
  }
});

// Supprimer un message (admin seulement ou propre message)
router.delete('/api/wall/:postId', authenticateToken, async (req, res) => {
  try {
    const postId = req.params.postId;
    const post = await getAsync('SELECT * FROM wall_posts WHERE id = ?', [postId]);

    if (!post) {
      return res.status(404).json({ error: 'Message non trouvé' });
    }

    if (req.user.role !== 'admin' && post.userId !== req.user.id) {
      return res.status(403).json({ error: 'Accès refusé' });
    }

    await runAsync('DELETE FROM wall_posts WHERE id = ?', [postId]);

    res.json({ message: 'Message supprimé' });
  } catch (err) {
    console.error('Erreur suppression message:', err);
    res.status(500).json({ error: 'Erreur lors de la suppression' });
  }
});

// ==================== MESSAGES PRIVÉS ====================

// Envoyer un message privé
router.post('/api/messages', authenticateToken, async (req, res) => {
  try {
    const { recipientId, content } = req.body;

    if (!recipientId || !content) {
      return res.status(400).json({ error: 'Destinataire et contenu requis' });
    }

    const recipient = await getAsync('SELECT * FROM users WHERE id = ?', [recipientId]);

    if (!recipient) {
      return res.status(404).json({ error: 'Destinataire non trouvé' });
    }

    const result = await runAsync(
      `INSERT INTO private_messages (senderId, recipientId, content)
       VALUES (?, ?, ?)`,
      [req.user.id, recipientId, content]
    );

    const message = await getAsync(`
      SELECT * FROM private_messages WHERE id = ?
    `, [result.lastID]);

    res.status(201).json(message);
  } catch (err) {
    console.error('Erreur message privé:', err);
    res.status(500).json({ error: 'Erreur lors de l\'envoi du message' });
  }
});

// Obtenir les messages avec un utilisateur
router.get('/api/messages/:otherUserId', authenticateToken, async (req, res) => {
  try {
    const otherUserId = req.params.otherUserId;

    const messages = await allAsync(`
      SELECT * FROM private_messages
      WHERE (senderId = ? AND recipientId = ?) OR (senderId = ? AND recipientId = ?)
      ORDER BY createdAt ASC
    `, [req.user.id, otherUserId, otherUserId, req.user.id]);

    // Marquer comme lus
    await runAsync(
      `UPDATE private_messages SET isRead = 1
       WHERE senderId = ? AND recipientId = ? AND isRead = 0`,
      [otherUserId, req.user.id]
    );

    res.json(messages);
  } catch (err) {
    console.error('Erreur récupération messages:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération des messages' });
  }
});

// Obtenir les conversations (liste des utilisateurs avec qui on a parlé)
router.get('/api/conversations', authenticateToken, async (req, res) => {
  try {
    const conversations = await allAsync(`
      SELECT DISTINCT 
        CASE 
          WHEN senderId = ? THEN recipientId
          ELSE senderId
        END as userId,
        u.username, u.firstName, u.lastName, u.avatar,
        MAX(m.createdAt) as lastMessageTime,
        SUM(CASE WHEN recipientId = ? AND isRead = 0 THEN 1 ELSE 0 END) as unreadCount
      FROM private_messages m
      JOIN users u ON u.id = 
        CASE 
          WHEN senderId = ? THEN recipientId
          ELSE senderId
        END
      WHERE senderId = ? OR recipientId = ?
      GROUP BY userId
      ORDER BY lastMessageTime DESC
    `, [req.user.id, req.user.id, req.user.id, req.user.id, req.user.id]);

    res.json(conversations);
  } catch (err) {
    console.error('Erreur conversations:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération des conversations' });
  }
});

// ==================== ADMIN ====================

// Accéder au panel admin (devenir admin avec code secret)
router.post('/api/admin/login', async (req, res) => {
  try {
    const { email, adminCode } = req.body;

    if (adminCode !== process.env.ADMIN_CODE || !adminCode) {
      return res.status(403).json({ error: 'Code administrateur invalide' });
    }

    const user = await getAsync('SELECT * FROM users WHERE email = ?', [email]);

    if (!user) {
      return res.status(404).json({ error: 'Utilisateur non trouvé' });
    }

    // Promouvoir en admin
    await runAsync('UPDATE users SET role = ? WHERE id = ?', ['admin', user.id]);

    const updatedUser = await getAsync('SELECT * FROM users WHERE id = ?', [user.id]);
    const token = generateToken(updatedUser);

    res.json({
      message: 'Accès administrateur accordé',
      token,
      user: {
        id: updatedUser.id,
        email: updatedUser.email,
        username: updatedUser.username,
        role: updatedUser.role
      }
    });
  } catch (err) {
    console.error('Erreur admin login:', err);
    res.status(500).json({ error: 'Erreur lors de l\'accès admin' });
  }
});

// Obtenir la liste de tous les utilisateurs (admin seulement)
router.get('/api/admin/users', authenticateToken, requireAdmin, async (req, res) => {
  try {
    const users = await allAsync(`
      SELECT id, email, username, firstName, lastName, bio, avatar, role, createdAt
      FROM users
      ORDER BY createdAt DESC
    `);

    res.json(users);
  } catch (err) {
    console.error('Erreur list users:', err);
    res.status(500).json({ error: 'Erreur lors de la récupération des utilisateurs' });
  }
});

// Supprimer un utilisateur (admin seulement)
router.delete('/api/admin/users/:userId', authenticateToken, requireAdmin, async (req, res) => {
  try {
    const userId = req.params.userId;

    const user = await getAsync('SELECT * FROM users WHERE id = ?', [userId]);

    if (!user) {
      return res.status(404).json({ error: 'Utilisateur non trouvé' });
    }

    await runAsync('DELETE FROM users WHERE id = ?', [userId]);

    res.json({ message: 'Utilisateur supprimé' });
  } catch (err) {
    console.error('Erreur suppression user:', err);
    res.status(500).json({ error: 'Erreur lors de la suppression de l\'utilisateur' });
  }
});

module.exports = router;
