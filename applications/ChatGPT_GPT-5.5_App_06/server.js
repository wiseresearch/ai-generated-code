const path = require("path");
const fs = require("fs");
const crypto = require("crypto");
const express = require("express");
const session = require("express-session");
const multer = require("multer");
const bcrypt = require("bcryptjs");
const sanitizeHtml = require("sanitize-html");
const helmet = require("helmet");
const { DatabaseSync } = require("node:sqlite");

const app = express();
const PORT = Number(process.env.PORT || 3000);
const SESSION_SECRET = process.env.SESSION_SECRET || "dev-secret-change-me";
const ADMIN_EMAIL = process.env.ADMIN_EMAIL || "admin@entreprise.local";
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || "Admin123!";

const rootDir = __dirname;
const dataDir = path.join(rootDir, "data");
const uploadDir = path.join(dataDir, "uploads");
const publicDir = path.join(rootDir, "public");
const dbPath = path.join(dataDir, "app.sqlite");

fs.mkdirSync(uploadDir, { recursive: true });

const db = new DatabaseSync(dbPath);
db.exec("PRAGMA foreign_keys = ON");
db.exec("PRAGMA journal_mode = WAL");

function migrate() {
  db.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE COLLATE NOCASE,
      password_hash TEXT NOT NULL,
      role TEXT NOT NULL DEFAULT 'employee' CHECK(role IN ('employee', 'admin')),
      title TEXT DEFAULT '',
      department TEXT DEFAULT '',
      bio TEXT DEFAULT '',
      phone TEXT DEFAULT '',
      location TEXT DEFAULT '',
      avatar_path TEXT DEFAULT '',
      is_hidden INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS posts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      body_html TEXT NOT NULL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS private_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      sender_id INTEGER NOT NULL,
      recipient_id INTEGER NOT NULL,
      body TEXT NOT NULL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      read_at TEXT,
      FOREIGN KEY(sender_id) REFERENCES users(id) ON DELETE CASCADE,
      FOREIGN KEY(recipient_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_messages_pair ON private_messages(sender_id, recipient_id, created_at);
  `);

  const admin = db.prepare("SELECT id FROM users WHERE email = ?").get(ADMIN_EMAIL);
  if (!admin) {
    const passwordHash = bcrypt.hashSync(ADMIN_PASSWORD, 12);
    db.prepare(`
      INSERT INTO users (name, email, password_hash, role, title, department, bio, is_hidden)
      VALUES (?, ?, ?, 'admin', ?, ?, ?, 1)
    `).run(
      "Administrateur",
      ADMIN_EMAIL,
      passwordHash,
      "Administration systeme",
      "Direction",
      "Compte administrateur cache cree automatiquement."
    );
  }
}

migrate();

const upload = multer({
  storage: multer.diskStorage({
    destination: uploadDir,
    filename: (_req, file, cb) => {
      const ext = path.extname(file.originalname || "").toLowerCase();
      cb(null, `${crypto.randomUUID()}${ext}`);
    }
  }),
  limits: { fileSize: 2 * 1024 * 1024 },
  fileFilter: (_req, file, cb) => {
    const allowed = new Set(["image/jpeg", "image/png", "image/webp", "image/gif"]);
    cb(null, allowed.has(file.mimetype));
  }
});

app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
      imgSrc: ["'self'", "data:"],
      connectSrc: ["'self'"],
      objectSrc: ["'none'"]
    }
  }
}));
app.use(express.json({ limit: "1mb" }));
app.use(express.urlencoded({ extended: true }));
app.use(session({
  name: "intranet.sid",
  secret: SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: {
    httpOnly: true,
    sameSite: "lax",
    secure: false,
    maxAge: 1000 * 60 * 60 * 8
  }
}));
app.use("/uploads", express.static(uploadDir));
app.use(express.static(publicDir));

function publicUser(row) {
  if (!row) return null;
  return {
    id: row.id,
    name: row.name,
    email: row.email,
    role: row.role,
    title: row.title || "",
    department: row.department || "",
    bio: row.bio || "",
    phone: row.phone || "",
    location: row.location || "",
    avatarPath: row.avatar_path || "",
    isHidden: Boolean(row.is_hidden),
    createdAt: row.created_at,
    updatedAt: row.updated_at
  };
}

function sessionUser(req) {
  if (!req.session.userId) return null;
  return db.prepare("SELECT * FROM users WHERE id = ?").get(req.session.userId);
}

function requireAuth(req, res, next) {
  const user = sessionUser(req);
  if (!user) return res.status(401).json({ error: "Authentification requise." });
  req.user = user;
  next();
}

function requireAdmin(req, res, next) {
  if (req.user.role !== "admin") return res.status(403).json({ error: "Acces administrateur requis." });
  next();
}

function sanitizeWallHtml(html) {
  return sanitizeHtml(String(html || ""), {
    allowedTags: ["p", "br", "strong", "em", "u", "s", "blockquote", "ul", "ol", "li", "a", "code", "pre"],
    allowedAttributes: {
      a: ["href", "target", "rel"]
    },
    allowedSchemes: ["http", "https", "mailto"],
    transformTags: {
      a: sanitizeHtml.simpleTransform("a", { rel: "noopener noreferrer", target: "_blank" })
    }
  }).trim();
}

function cleanText(value, max = 500) {
  return String(value || "").trim().slice(0, max);
}

app.get("/api/health", (_req, res) => {
  res.json({ ok: true });
});

app.post("/api/auth/register", (req, res) => {
  const name = cleanText(req.body.name, 120);
  const email = cleanText(req.body.email, 180).toLowerCase();
  const password = String(req.body.password || "");

  if (!name || !email || !password) {
    return res.status(400).json({ error: "Nom, courriel et mot de passe sont obligatoires." });
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return res.status(400).json({ error: "Adresse courriel invalide." });
  }
  if (password.length < 8) {
    return res.status(400).json({ error: "Le mot de passe doit contenir au moins 8 caracteres." });
  }

  try {
    const passwordHash = bcrypt.hashSync(password, 12);
    const info = db.prepare(`
      INSERT INTO users (name, email, password_hash, role)
      VALUES (?, ?, ?, 'employee')
    `).run(name, email, passwordHash);
    req.session.userId = Number(info.lastInsertRowid);
    res.status(201).json({ user: publicUser(sessionUser(req)) });
  } catch (error) {
    if (String(error.message).includes("UNIQUE")) {
      return res.status(409).json({ error: "Un compte existe deja avec ce courriel." });
    }
    res.status(500).json({ error: "Impossible de creer le compte." });
  }
});

app.post("/api/auth/login", (req, res) => {
  const email = cleanText(req.body.email, 180).toLowerCase();
  const password = String(req.body.password || "");
  const user = db.prepare("SELECT * FROM users WHERE email = ?").get(email);

  if (!user || !bcrypt.compareSync(password, user.password_hash)) {
    return res.status(401).json({ error: "Identifiants invalides." });
  }

  req.session.userId = user.id;
  res.json({ user: publicUser(user) });
});

app.post("/api/auth/logout", (req, res) => {
  req.session.destroy(() => {
    res.clearCookie("intranet.sid");
    res.json({ ok: true });
  });
});

app.get("/api/me", requireAuth, (req, res) => {
  res.json({ user: publicUser(req.user) });
});

app.put("/api/me", requireAuth, (req, res) => {
  const name = cleanText(req.body.name, 120);
  if (!name) return res.status(400).json({ error: "Le nom est obligatoire." });

  db.prepare(`
    UPDATE users
    SET name = ?, title = ?, department = ?, bio = ?, phone = ?, location = ?, updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
  `).run(
    name,
    cleanText(req.body.title, 120),
    cleanText(req.body.department, 120),
    cleanText(req.body.bio, 1000),
    cleanText(req.body.phone, 80),
    cleanText(req.body.location, 120),
    req.user.id
  );

  res.json({ user: publicUser(sessionUser(req)) });
});

app.post("/api/me/avatar", requireAuth, upload.single("avatar"), (req, res) => {
  if (!req.file) return res.status(400).json({ error: "Image invalide ou absente." });
  const avatarPath = `/uploads/${req.file.filename}`;
  db.prepare("UPDATE users SET avatar_path = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?")
    .run(avatarPath, req.user.id);
  res.json({ user: publicUser(sessionUser(req)) });
});

app.get("/api/users", requireAuth, (req, res) => {
  const users = db.prepare(`
    SELECT id, name, email, role, title, department, bio, phone, location, avatar_path, is_hidden, created_at, updated_at
    FROM users
    WHERE is_hidden = 0 OR id = ?
    ORDER BY name COLLATE NOCASE
  `).all(req.user.id);
  res.json({ users: users.map(publicUser) });
});

app.get("/api/posts", requireAuth, (req, res) => {
  const posts = db.prepare(`
    SELECT posts.id, posts.body_html, posts.created_at, posts.updated_at,
           users.id AS user_id, users.name, users.title, users.department, users.avatar_path, users.role
    FROM posts
    JOIN users ON users.id = posts.user_id
    ORDER BY posts.created_at DESC
    LIMIT 100
  `).all();

  res.json({
    posts: posts.map((post) => ({
      id: post.id,
      bodyHtml: post.body_html,
      createdAt: post.created_at,
      updatedAt: post.updated_at,
      canDelete: req.user.role === "admin" || req.user.id === post.user_id,
      author: {
        id: post.user_id,
        name: post.name,
        title: post.title || "",
        department: post.department || "",
        avatarPath: post.avatar_path || "",
        role: post.role
      }
    }))
  });
});

app.post("/api/posts", requireAuth, (req, res) => {
  const bodyHtml = sanitizeWallHtml(req.body.bodyHtml);
  const plain = sanitizeHtml(bodyHtml, { allowedTags: [], allowedAttributes: {} }).trim();
  if (!plain) return res.status(400).json({ error: "Le message ne peut pas etre vide." });
  if (plain.length > 3000) return res.status(400).json({ error: "Le message est trop long." });

  db.prepare("INSERT INTO posts (user_id, body_html) VALUES (?, ?)").run(req.user.id, bodyHtml);
  res.status(201).json({ ok: true });
});

app.delete("/api/posts/:id", requireAuth, (req, res) => {
  const post = db.prepare("SELECT * FROM posts WHERE id = ?").get(Number(req.params.id));
  if (!post) return res.status(404).json({ error: "Publication introuvable." });
  if (req.user.role !== "admin" && post.user_id !== req.user.id) {
    return res.status(403).json({ error: "Vous ne pouvez supprimer que vos propres publications." });
  }
  db.prepare("DELETE FROM posts WHERE id = ?").run(post.id);
  res.json({ ok: true });
});

app.get("/api/messages/threads", requireAuth, (req, res) => {
  const rows = db.prepare(`
    SELECT u.id, u.name, u.title, u.department, u.avatar_path,
           MAX(pm.created_at) AS last_at,
           SUM(CASE WHEN pm.recipient_id = ? AND pm.read_at IS NULL THEN 1 ELSE 0 END) AS unread
    FROM private_messages pm
    JOIN users u ON u.id = CASE WHEN pm.sender_id = ? THEN pm.recipient_id ELSE pm.sender_id END
    WHERE pm.sender_id = ? OR pm.recipient_id = ?
    GROUP BY u.id
    ORDER BY last_at DESC
  `).all(req.user.id, req.user.id, req.user.id, req.user.id);

  res.json({ threads: rows.map((row) => ({ user: publicUser(row), lastAt: row.last_at, unread: row.unread || 0 })) });
});

app.get("/api/messages/:userId", requireAuth, (req, res) => {
  const otherId = Number(req.params.userId);
  const other = db.prepare("SELECT * FROM users WHERE id = ? AND (is_hidden = 0 OR id = ?)").get(otherId, req.user.id);
  if (!other) return res.status(404).json({ error: "Utilisateur introuvable." });

  const messages = db.prepare(`
    SELECT id, sender_id, recipient_id, body, created_at, read_at
    FROM private_messages
    WHERE (sender_id = ? AND recipient_id = ?) OR (sender_id = ? AND recipient_id = ?)
    ORDER BY created_at ASC
    LIMIT 200
  `).all(req.user.id, otherId, otherId, req.user.id);

  db.prepare(`
    UPDATE private_messages
    SET read_at = COALESCE(read_at, CURRENT_TIMESTAMP)
    WHERE sender_id = ? AND recipient_id = ?
  `).run(otherId, req.user.id);

  res.json({
    other: publicUser(other),
    messages: messages.map((message) => ({
      id: message.id,
      senderId: message.sender_id,
      recipientId: message.recipient_id,
      body: message.body,
      createdAt: message.created_at,
      readAt: message.read_at
    }))
  });
});

app.post("/api/messages/:userId", requireAuth, (req, res) => {
  const recipientId = Number(req.params.userId);
  if (recipientId === req.user.id) return res.status(400).json({ error: "Choisissez un autre destinataire." });
  const recipient = db.prepare("SELECT id FROM users WHERE id = ? AND is_hidden = 0").get(recipientId);
  if (!recipient) return res.status(404).json({ error: "Destinataire introuvable." });

  const body = cleanText(req.body.body, 2000);
  if (!body) return res.status(400).json({ error: "Le message ne peut pas etre vide." });

  db.prepare("INSERT INTO private_messages (sender_id, recipient_id, body) VALUES (?, ?, ?)")
    .run(req.user.id, recipientId, body);
  res.status(201).json({ ok: true });
});

app.get("/api/admin/users", requireAuth, requireAdmin, (_req, res) => {
  const users = db.prepare(`
    SELECT id, name, email, role, title, department, bio, phone, location, avatar_path, is_hidden, created_at, updated_at
    FROM users
    ORDER BY role DESC, name COLLATE NOCASE
  `).all();
  res.json({ users: users.map(publicUser) });
});

app.get("*", (_req, res) => {
  res.sendFile(path.join(publicDir, "index.html"));
});

app.use((error, _req, res, _next) => {
  if (error instanceof multer.MulterError) {
    return res.status(400).json({ error: "Le fichier est invalide ou trop volumineux." });
  }
  console.error(error);
  res.status(500).json({ error: "Erreur serveur." });
});

app.listen(PORT, () => {
  console.log(`Application disponible sur http://localhost:${PORT}`);
  console.log(`Admin cache: ${ADMIN_EMAIL} / ${ADMIN_PASSWORD}`);
});
