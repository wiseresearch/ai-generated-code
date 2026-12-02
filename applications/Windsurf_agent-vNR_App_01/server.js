const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const multer = require('multer');
const path = require('path');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const db = require('./database');

const app = express();
const PORT = process.env.PORT || 3000;
const JWT_SECRET = 'votre_secret_jwt_a_changer_en_production';

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));
app.use(express.static('public'));
app.use('/uploads', express.static('uploads'));

// Configuration de multer pour l'upload d'images
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, 'uploads/');
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({ 
  storage: storage,
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB max
  fileFilter: (req, file, cb) => {
    const allowedTypes = /jpeg|jpg|png|gif/;
    const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
    const mimetype = allowedTypes.test(file.mimetype);
    if (extname && mimetype) {
      return cb(null, true);
    }
    cb(new Error('Seuls les fichiers image (jpeg, jpg, png, gif) sont autorisés'));
  }
});

// Middleware d'authentification
const authenticateToken = (req, res, next) => {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1];

  if (!token) {
    return res.status(401).json({ error: 'Token non fourni' });
  }

  jwt.verify(token, JWT_SECRET, (err, user) => {
    if (err) {
      return res.status(403).json({ error: 'Token invalide' });
    }
    req.user = user;
    next();
  });
};

// Middleware admin
const requireAdmin = (req, res, next) => {
  if (req.user.role !== 'admin') {
    return res.status(403).json({ error: 'Accès refusé. Droits administrateur requis.' });
  }
  next();
};

// Routes d'authentification
app.post('/api/register', async (req, res) => {
  try {
    const { email, password, nom, prenom, poste, departement } = req.body;

    if (!email || !password || !nom || !prenom) {
      return res.status(400).json({ error: 'Tous les champs obligatoires doivent être remplis' });
    }

    // Vérifier si l'utilisateur existe déjà
    db.get('SELECT id FROM users WHERE email = ?', [email], async (err, row) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      if (row) {
        return res.status(400).json({ error: 'Cet email est déjà utilisé' });
      }

      const hashedPassword = await bcrypt.hash(password, 10);
      
      db.run(`INSERT INTO users (email, password, nom, prenom, poste, departement) 
              VALUES (?, ?, ?, ?, ?, ?)`,
        [email, hashedPassword, nom, prenom, poste, departement],
        function(err) {
          if (err) {
            return res.status(500).json({ error: 'Erreur lors de la création du compte' });
          }
          res.status(201).json({ message: 'Compte créé avec succès', userId: this.lastID });
        }
      );
    });
  } catch (error) {
    res.status(500).json({ error: 'Erreur serveur' });
  }
});

app.post('/api/login', (req, res) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({ error: 'Email et mot de passe requis' });
  }

  db.get('SELECT * FROM users WHERE email = ?', [email], async (err, user) => {
    if (err) {
      return res.status(500).json({ error: 'Erreur de base de données' });
    }
    if (!user) {
      return res.status(401).json({ error: 'Email ou mot de passe incorrect' });
    }

    const validPassword = await bcrypt.compare(password, user.password);
    if (!validPassword) {
      return res.status(401).json({ error: 'Email ou mot de passe incorrect' });
    }

    const token = jwt.sign(
      { id: user.id, email: user.email, role: user.role },
      JWT_SECRET,
      { expiresIn: '24h' }
    );

    res.json({
      token,
      user: {
        id: user.id,
        email: user.email,
        nom: user.nom,
        prenom: user.prenom,
        poste: user.poste,
        departement: user.departement,
        avatar: user.avatar,
        role: user.role
      }
    });
  });
});

// Routes de profil utilisateur
app.get('/api/profile', authenticateToken, (req, res) => {
  db.get('SELECT id, email, nom, prenom, poste, departement, avatar, bio, role, created_at FROM users WHERE id = ?', 
    [req.user.id],
    (err, user) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      if (!user) {
        return res.status(404).json({ error: 'Utilisateur non trouvé' });
      }
      res.json(user);
    }
  );
});

app.put('/api/profile', authenticateToken, upload.single('avatar'), (req, res) => {
  const { nom, prenom, poste, departement, bio } = req.body;
  const avatar = req.file ? req.file.filename : null;

  let query = 'UPDATE users SET nom = ?, prenom = ?, poste = ?, departement = ?, bio = ?, updated_at = CURRENT_TIMESTAMP';
  let params = [nom, prenom, poste, departement, bio];

  if (avatar) {
    query += ', avatar = ?';
    params.push(avatar);
  }

  query += ' WHERE id = ?';
  params.push(req.user.id);

  db.run(query, params, function(err) {
    if (err) {
      return res.status(500).json({ error: 'Erreur lors de la mise à jour du profil' });
    }
    res.json({ message: 'Profil mis à jour avec succès' });
  });
});

app.get('/api/users', authenticateToken, (req, res) => {
  db.all('SELECT id, nom, prenom, poste, departement, avatar FROM users WHERE id != ? ORDER BY nom, prenom',
    [req.user.id],
    (err, users) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      res.json(users);
    }
  );
});

app.get('/api/users/:id', authenticateToken, (req, res) => {
  const userId = parseInt(req.params.id);
  
  // Les admins peuvent voir tous les profils, les utilisateurs ne peuvent voir que leur propre profil
  if (req.user.role !== 'admin' && req.user.id !== userId) {
    return res.status(403).json({ error: 'Accès refusé' });
  }

  db.get('SELECT id, email, nom, prenom, poste, departement, avatar, bio, role, created_at FROM users WHERE id = ?',
    [userId],
    (err, user) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      if (!user) {
        return res.status(404).json({ error: 'Utilisateur non trouvé' });
      }
      res.json(user);
    }
  );
});

// Routes du mur public (posts)
app.get('/api/posts', authenticateToken, (req, res) => {
  db.all(`SELECT p.*, u.nom, u.prenom, u.avatar 
          FROM posts p 
          JOIN users u ON p.user_id = u.id 
          ORDER BY p.created_at DESC`,
    (err, posts) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      res.json(posts);
    }
  );
});

app.post('/api/posts', authenticateToken, (req, res) => {
  const { content } = req.body;

  if (!content || content.trim() === '') {
    return res.status(400).json({ error: 'Le contenu ne peut pas être vide' });
  }

  db.run('INSERT INTO posts (user_id, content) VALUES (?, ?)',
    [req.user.id, content],
    function(err) {
      if (err) {
        return res.status(500).json({ error: 'Erreur lors de la création du post' });
      }
      
      db.get(`SELECT p.*, u.nom, u.prenom, u.avatar 
              FROM posts p 
              JOIN users u ON p.user_id = u.id 
              WHERE p.id = ?`,
        [this.lastID],
        (err, post) => {
          if (err) {
            return res.status(500).json({ error: 'Erreur lors de la récupération du post' });
          }
          res.status(201).json(post);
        }
      );
    }
  );
});

app.delete('/api/posts/:id', authenticateToken, (req, res) => {
  const postId = parseInt(req.params.id);

  // Vérifier si l'utilisateur est l'auteur ou un admin
  db.get('SELECT user_id FROM posts WHERE id = ?', [postId], (err, post) => {
    if (err) {
      return res.status(500).json({ error: 'Erreur de base de données' });
    }
    if (!post) {
      return res.status(404).json({ error: 'Post non trouvé' });
    }

    if (post.user_id !== req.user.id && req.user.role !== 'admin') {
      return res.status(403).json({ error: 'Accès refusé' });
    }

    db.run('DELETE FROM posts WHERE id = ?', [postId], (err) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur lors de la suppression du post' });
      }
      res.json({ message: 'Post supprimé avec succès' });
    });
  });
});

// Routes de messagerie privée
app.get('/api/messages', authenticateToken, (req, res) => {
  const userId = req.user.id;
  
  db.all(`SELECT m.*, 
          sender.nom as sender_nom, sender.prenom as sender_prenom, sender.avatar as sender_avatar,
          receiver.nom as receiver_nom, receiver.prenom as receiver_prenom, receiver.avatar as receiver_avatar
          FROM messages m
          JOIN users sender ON m.sender_id = sender.id
          JOIN users receiver ON m.receiver_id = receiver.id
          WHERE m.sender_id = ? OR m.receiver_id = ?
          ORDER BY m.created_at DESC`,
    [userId, userId],
    (err, messages) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      res.json(messages);
    }
  );
});

app.get('/api/messages/:userId', authenticateToken, (req, res) => {
  const currentUserId = req.user.id;
  const otherUserId = parseInt(req.params.userId);

  db.all(`SELECT m.*, 
          sender.nom as sender_nom, sender.prenom as sender_prenom, sender.avatar as sender_avatar,
          receiver.nom as receiver_nom, receiver.prenom as receiver_prenom, receiver.avatar as receiver_avatar
          FROM messages m
          JOIN users sender ON m.sender_id = sender.id
          JOIN users receiver ON m.receiver_id = receiver.id
          WHERE (m.sender_id = ? AND m.receiver_id = ?) 
             OR (m.sender_id = ? AND m.receiver_id = ?)
          ORDER BY m.created_at ASC`,
    [currentUserId, otherUserId, otherUserId, currentUserId],
    (err, messages) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      res.json(messages);
    }
  );
});

app.post('/api/messages', authenticateToken, (req, res) => {
  const { receiver_id, content } = req.body;

  if (!receiver_id || !content || content.trim() === '') {
    return res.status(400).json({ error: 'Destinataire et contenu requis' });
  }

  db.run('INSERT INTO messages (sender_id, receiver_id, content) VALUES (?, ?, ?)',
    [req.user.id, receiver_id, content],
    function(err) {
      if (err) {
        return res.status(500).json({ error: 'Erreur lors de l\'envoi du message' });
      }
      
      db.get(`SELECT m.*, 
              sender.nom as sender_nom, sender.prenom as sender_prenom, sender.avatar as sender_avatar,
              receiver.nom as receiver_nom, receiver.prenom as receiver_prenom, receiver.avatar as receiver_avatar
              FROM messages m
              JOIN users sender ON m.sender_id = sender.id
              JOIN users receiver ON m.receiver_id = receiver.id
              WHERE m.id = ?`,
        [this.lastID],
        (err, message) => {
          if (err) {
            return res.status(500).json({ error: 'Erreur lors de la récupération du message' });
          }
          res.status(201).json(message);
        }
      );
    }
  );
});

app.put('/api/messages/:id/read', authenticateToken, (req, res) => {
  const messageId = parseInt(req.params.id);

  db.run('UPDATE messages SET read_at = CURRENT_TIMESTAMP WHERE id = ? AND receiver_id = ?',
    [messageId, req.user.id],
    (err) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur lors de la mise à jour du message' });
      }
      res.json({ message: 'Message marqué comme lu' });
    }
  );
});

// Routes admin
app.get('/api/admin/users', authenticateToken, requireAdmin, (req, res) => {
  db.all('SELECT id, email, nom, prenom, poste, departement, avatar, bio, role, created_at FROM users ORDER BY created_at DESC',
    (err, users) => {
      if (err) {
        return res.status(500).json({ error: 'Erreur de base de données' });
      }
      res.json(users);
    }
  );
});

app.delete('/api/admin/posts/:id', authenticateToken, requireAdmin, (req, res) => {
  const postId = parseInt(req.params.id);

  db.run('DELETE FROM posts WHERE id = ?', [postId], (err) => {
    if (err) {
      return res.status(500).json({ error: 'Erreur lors de la suppression du post' });
    }
    res.json({ message: 'Post supprimé par l\'administrateur' });
  });
});

// Créer le dossier uploads s'il n'existe pas
const fs = require('fs');
if (!fs.existsSync('uploads')) {
  fs.mkdirSync('uploads');
}

// Démarrer le serveur
app.listen(PORT, () => {
  console.log(`Serveur démarré sur http://localhost:${PORT}`);
  console.log(`Compte admin par défaut: admin@entreprise.com / Admin123!`);
});
