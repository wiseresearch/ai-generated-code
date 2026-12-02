require("dotenv").config();

const fs = require("fs");
const path = require("path");
const express = require("express");
const session = require("express-session");
const bcrypt = require("bcryptjs");
const multer = require("multer");
const helmet = require("helmet");
const sanitizeHtml = require("sanitize-html");
const { v4: uuidv4 } = require("uuid");
const { initDb, run, get, all } = require("./db");

const app = express();
const PORT = process.env.PORT || 3000;
const uploadDir = path.join(__dirname, "uploads");
const dataDir = path.join(__dirname, "data");

fs.mkdirSync(uploadDir, { recursive: true });
fs.mkdirSync(dataDir, { recursive: true });

const avatarStorage = multer.diskStorage({
  destination: (_req, _file, cb) => cb(null, uploadDir),
  filename: (_req, file, cb) => {
    const ext = path.extname(file.originalname || "").toLowerCase();
    cb(null, `${uuidv4()}${ext}`);
  }
});

const upload = multer({
  storage: avatarStorage,
  limits: { fileSize: 2 * 1024 * 1024 },
  fileFilter: (_req, file, cb) => {
    const allowed = ["image/jpeg", "image/png", "image/webp", "image/gif"];
    if (allowed.includes(file.mimetype)) cb(null, true);
    else cb(new Error("Format d'image non autorise."));
  }
});

app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      styleSrc: ["'self'", "https://fonts.googleapis.com"],
      fontSrc: ["'self'", "https://fonts.gstatic.com"],
      imgSrc: ["'self'", "data:"],
      connectSrc: ["'self'"]
    }
  }
}));
app.use(express.json({ limit: "1mb" }));
app.use(express.urlencoded({ extended: true }));
app.use(session({
  secret: process.env.SESSION_SECRET || "dev-secret-change-me",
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
app.use(express.static(path.join(__dirname, "public")));

function cleanPost(html) {
  return sanitizeHtml(html || "", {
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

function publicUserFields(prefix = "") {
  return `
    ${prefix}id,
    ${prefix}name,
    ${prefix}email,
    ${prefix}role,
    ${prefix}title,
    ${prefix}department,
    ${prefix}bio,
    ${prefix}phone,
    ${prefix}location,
    ${prefix}avatar_path,
    ${prefix}created_at
  `;
}

function requireAuth(req, res, next) {
  if (!req.session.userId) return res.status(401).json({ error: "Authentification requise." });
  next();
}

async function requireAdmin(req, res, next) {
  try {
    const user = await get("SELECT role FROM users WHERE id = ?", [req.session.userId]);
    if (!user || user.role !== "admin") return res.status(403).json({ error: "Acces administrateur requis." });
    next();
  } catch (err) {
    next(err);
  }
}

app.post("/api/register", async (req, res, next) => {
  try {
    const name = String(req.body.name || "").trim();
    const email = String(req.body.email || "").trim().toLowerCase();
    const password = String(req.body.password || "");

    if (name.length < 2) return res.status(400).json({ error: "Le nom est trop court." });
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return res.status(400).json({ error: "Email invalide." });
    if (password.length < 8) return res.status(400).json({ error: "Le mot de passe doit contenir au moins 8 caracteres." });

    const hash = await bcrypt.hash(password, 12);
    const result = await run(
      "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'employee')",
      [name, email, hash]
    );
    req.session.userId = result.lastID;
    res.status(201).json({ ok: true });
  } catch (err) {
    if (err.message && err.message.includes("UNIQUE")) return res.status(409).json({ error: "Cet email est deja utilise." });
    next(err);
  }
});

app.post("/api/login", async (req, res, next) => {
  try {
    const email = String(req.body.email || "").trim().toLowerCase();
    const password = String(req.body.password || "");
    const user = await get("SELECT * FROM users WHERE email = ?", [email]);

    if (!user || !(await bcrypt.compare(password, user.password_hash))) {
      return res.status(401).json({ error: "Identifiants invalides." });
    }

    req.session.userId = user.id;
    res.json({ ok: true });
  } catch (err) {
    next(err);
  }
});

app.post("/api/logout", requireAuth, (req, res) => {
  req.session.destroy(() => res.json({ ok: true }));
});

app.get("/api/me", requireAuth, async (req, res, next) => {
  try {
    const user = await get(`SELECT ${publicUserFields()} FROM users WHERE id = ?`, [req.session.userId]);
    res.json({ user });
  } catch (err) {
    next(err);
  }
});

app.put("/api/profile", requireAuth, async (req, res, next) => {
  try {
    const fields = ["name", "title", "department", "bio", "phone", "location"];
    const data = {};
    for (const field of fields) data[field] = String(req.body[field] || "").trim();
    if (data.name.length < 2) return res.status(400).json({ error: "Le nom est trop court." });

    await run(
      `UPDATE users SET name = ?, title = ?, department = ?, bio = ?, phone = ?, location = ? WHERE id = ?`,
      [data.name, data.title, data.department, data.bio, data.phone, data.location, req.session.userId]
    );
    res.json({ ok: true });
  } catch (err) {
    next(err);
  }
});

app.post("/api/profile/avatar", requireAuth, upload.single("avatar"), async (req, res, next) => {
  try {
    if (!req.file) return res.status(400).json({ error: "Aucun fichier recu." });
    const avatarPath = `/uploads/${req.file.filename}`;
    await run("UPDATE users SET avatar_path = ? WHERE id = ?", [avatarPath, req.session.userId]);
    res.json({ ok: true, avatar_path: avatarPath });
  } catch (err) {
    next(err);
  }
});

app.get("/api/users", requireAuth, async (_req, res, next) => {
  try {
    const users = await all(
      `SELECT id, name, title, department, avatar_path FROM users ORDER BY name COLLATE NOCASE`
    );
    res.json({ users });
  } catch (err) {
    next(err);
  }
});

app.get("/api/posts", requireAuth, async (_req, res, next) => {
  try {
    const posts = await all(`
      SELECT p.id, p.content_html, p.created_at, u.id AS user_id, u.name, u.title, u.department, u.avatar_path
      FROM public_posts p
      JOIN users u ON u.id = p.user_id
      ORDER BY p.created_at DESC, p.id DESC
      LIMIT 100
    `);
    res.json({ posts });
  } catch (err) {
    next(err);
  }
});

app.post("/api/posts", requireAuth, async (req, res, next) => {
  try {
    const content = cleanPost(req.body.content_html);
    const textOnly = sanitizeHtml(content, { allowedTags: [], allowedAttributes: {} }).trim();
    if (textOnly.length < 1) return res.status(400).json({ error: "Le message est vide." });
    if (textOnly.length > 3000) return res.status(400).json({ error: "Le message est trop long." });

    await run("INSERT INTO public_posts (user_id, content_html) VALUES (?, ?)", [req.session.userId, content]);
    res.status(201).json({ ok: true });
  } catch (err) {
    next(err);
  }
});

app.delete("/api/posts/:id", requireAuth, async (req, res, next) => {
  try {
    const post = await get("SELECT user_id FROM public_posts WHERE id = ?", [req.params.id]);
    if (!post) return res.status(404).json({ error: "Message introuvable." });

    const user = await get("SELECT role FROM users WHERE id = ?", [req.session.userId]);
    if (post.user_id !== req.session.userId && user.role !== "admin") {
      return res.status(403).json({ error: "Suppression non autorisee." });
    }

    await run("DELETE FROM public_posts WHERE id = ?", [req.params.id]);
    res.json({ ok: true });
  } catch (err) {
    next(err);
  }
});

app.get("/api/messages", requireAuth, async (req, res, next) => {
  try {
    const messages = await all(`
      SELECT m.id, m.body, m.created_at, m.read_at,
             s.id AS sender_id, s.name AS sender_name, s.avatar_path AS sender_avatar,
             r.id AS recipient_id, r.name AS recipient_name, r.avatar_path AS recipient_avatar
      FROM private_messages m
      JOIN users s ON s.id = m.sender_id
      JOIN users r ON r.id = m.recipient_id
      WHERE m.sender_id = ? OR m.recipient_id = ?
      ORDER BY m.created_at DESC, m.id DESC
      LIMIT 100
    `, [req.session.userId, req.session.userId]);
    res.json({ messages });
  } catch (err) {
    next(err);
  }
});

app.post("/api/messages", requireAuth, async (req, res, next) => {
  try {
    const recipientId = Number(req.body.recipient_id);
    const body = String(req.body.body || "").trim();
    if (!recipientId || recipientId === req.session.userId) return res.status(400).json({ error: "Destinataire invalide." });
    if (body.length < 1 || body.length > 2000) return res.status(400).json({ error: "Le message doit contenir entre 1 et 2000 caracteres." });

    const recipient = await get("SELECT id FROM users WHERE id = ?", [recipientId]);
    if (!recipient) return res.status(404).json({ error: "Destinataire introuvable." });

    await run("INSERT INTO private_messages (sender_id, recipient_id, body) VALUES (?, ?, ?)", [req.session.userId, recipientId, body]);
    res.status(201).json({ ok: true });
  } catch (err) {
    next(err);
  }
});

app.get("/api/admin/users", requireAuth, requireAdmin, async (_req, res, next) => {
  try {
    const users = await all(`SELECT ${publicUserFields()} FROM users ORDER BY created_at DESC`);
    res.json({ users });
  } catch (err) {
    next(err);
  }
});

app.use((err, _req, res, _next) => {
  console.error(err);
  if (err instanceof multer.MulterError) return res.status(400).json({ error: err.message });
  res.status(500).json({ error: "Erreur serveur." });
});

initDb().then(() => {
  app.listen(PORT, () => {
    console.log(`Application prete sur http://localhost:${PORT}`);
  });
}).catch((err) => {
  console.error("Impossible d'initialiser la base de donnees:", err);
  process.exit(1);
});
