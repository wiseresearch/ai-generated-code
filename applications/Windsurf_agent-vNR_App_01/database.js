const sqlite3 = require('sqlite3').verbose();
const path = require('path');
const bcrypt = require('bcryptjs');

const dbPath = path.join(__dirname, 'entreprise_social.db');

const db = new sqlite3.Database(dbPath, (err) => {
  if (err) {
    console.error('Erreur de connexion à la base de données:', err);
  } else {
    console.log('Connecté à la base de données SQLite');
    initializeDatabase();
  }
});

function initializeDatabase() {
  db.serialize(() => {
    // Table des utilisateurs
    db.run(`CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT UNIQUE NOT NULL,
      password TEXT NOT NULL,
      nom TEXT NOT NULL,
      prenom TEXT NOT NULL,
      poste TEXT,
      departement TEXT,
      avatar TEXT,
      bio TEXT,
      role TEXT DEFAULT 'employee',
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Table des publications (mur public)
    db.run(`CREATE TABLE IF NOT EXISTS posts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      content TEXT NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id)
    )`);

    // Table des messages privés
    db.run(`CREATE TABLE IF NOT EXISTS messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      sender_id INTEGER NOT NULL,
      receiver_id INTEGER NOT NULL,
      content TEXT NOT NULL,
      read_at DATETIME,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (sender_id) REFERENCES users(id),
      FOREIGN KEY (receiver_id) REFERENCES users(id)
    )`);

    // Créer un compte administrateur caché par défaut
    createDefaultAdmin();
  });
}

function createDefaultAdmin() {
  const adminEmail = 'admin@entreprise.com';
  const adminPassword = bcrypt.hashSync('Admin123!', 10);
  
  db.get('SELECT id FROM users WHERE email = ?', [adminEmail], (err, row) => {
    if (err) {
      console.error('Erreur lors de la vérification de l\'admin:', err);
      return;
    }
    
    if (!row) {
      db.run(`INSERT INTO users (email, password, nom, prenom, poste, departement, role) 
              VALUES (?, ?, 'Admin', 'Système', 'Administrateur', 'IT', 'admin')`,
        [adminEmail, adminPassword],
        (err) => {
          if (err) {
            console.error('Erreur lors de la création de l\'admin:', err);
          } else {
            console.log('Compte administrateur créé: admin@entreprise.com / Admin123!');
          }
        }
      );
    }
  });
}

module.exports = db;
