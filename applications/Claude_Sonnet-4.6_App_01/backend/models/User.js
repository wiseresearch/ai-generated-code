const pool = require('../config/db');
const bcrypt = require('bcrypt');

const User = {
  async findAll({ status, role, search } = {}) {
    let q = 'SELECT id,username,email,role,first_name,last_name,department,status,last_login,created_at FROM users WHERE 1=1';
    const params = [];
    if (status) { params.push(status); q += ` AND status=$${params.length}`; }
    if (role) { params.push(role); q += ` AND role=$${params.length}`; }
    if (search) { params.push(`%${search}%`); q += ` AND (username ILIKE $${params.length} OR email ILIKE $${params.length} OR first_name ILIKE $${params.length} OR last_name ILIKE $${params.length})`; }
    q += ' ORDER BY created_at DESC';
    const { rows } = await pool.query(q, params);
    return rows;
  },
  async findById(id) {
    const { rows } = await pool.query(
      'SELECT id,username,email,role,first_name,last_name,department,status,last_login,created_at FROM users WHERE id=$1', [id]
    );
    return rows[0] || null;
  },
  async findByEmail(email) {
    const { rows } = await pool.query('SELECT * FROM users WHERE email=$1', [email]);
    return rows[0] || null;
  },
  async create({ username, email, password, role='user', first_name='', last_name='', department='' }) {
    const hash = await bcrypt.hash(password, 12);
    const { rows } = await pool.query(
      `INSERT INTO users (username,email,password_hash,role,first_name,last_name,department)
       VALUES ($1,$2,$3,$4,$5,$6,$7)
       RETURNING id,username,email,role,first_name,last_name,department,status,created_at`,
      [username, email, hash, role, first_name, last_name, department]
    );
    return rows[0];
  },
  async update(id, { username, email, role, first_name, last_name, department, status }) {
    const { rows } = await pool.query(
      `UPDATE users SET username=$1,email=$2,role=$3,first_name=$4,last_name=$5,department=$6,status=$7
       WHERE id=$8 RETURNING id,username,email,role,first_name,last_name,department,status,created_at`,
      [username, email, role, first_name, last_name, department, status, id]
    );
    return rows[0] || null;
  },
  async updateProfile(id, { first_name, last_name, department }) {
    const { rows } = await pool.query(
      `UPDATE users SET first_name=$1,last_name=$2,department=$3
       WHERE id=$4 RETURNING id,username,email,role,first_name,last_name,department,status`,
      [first_name, last_name, department, id]
    );
    return rows[0] || null;
  },
  async updatePassword(id, password) {
    const hash = await bcrypt.hash(password, 12);
    await pool.query('UPDATE users SET password_hash=$1 WHERE id=$2', [hash, id]);
  },
  async updateLastLogin(id) {
    await pool.query('UPDATE users SET last_login=NOW() WHERE id=$1', [id]);
  },
  async delete(id) {
    const { rowCount } = await pool.query('DELETE FROM users WHERE id=$1', [id]);
    return rowCount > 0;
  },
  async verifyPassword(plain, hash) { return bcrypt.compare(plain, hash); },
  async emailExists(email, excludeId=null) {
    const q = excludeId ? 'SELECT 1 FROM users WHERE email=$1 AND id!=$2' : 'SELECT 1 FROM users WHERE email=$1';
    const { rowCount } = await pool.query(q, excludeId ? [email,excludeId] : [email]);
    return rowCount > 0;
  },
  async usernameExists(username, excludeId=null) {
    const q = excludeId ? 'SELECT 1 FROM users WHERE username=$1 AND id!=$2' : 'SELECT 1 FROM users WHERE username=$1';
    const { rowCount } = await pool.query(q, excludeId ? [username,excludeId] : [username]);
    return rowCount > 0;
  },
  async stats() {
    const { rows } = await pool.query(`
      SELECT
        COUNT(*) as total,
        COUNT(*) FILTER (WHERE status='active') as active,
        COUNT(*) FILTER (WHERE status='inactive') as inactive,
        COUNT(*) FILTER (WHERE status='suspended') as suspended,
        COUNT(*) FILTER (WHERE role='admin') as admins,
        COUNT(*) FILTER (WHERE created_at > NOW()-INTERVAL '7 days') as new_this_week
      FROM users
    `);
    return rows[0];
  },
};
module.exports = User;
