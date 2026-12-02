const pool = require('../config/db');

const Settings = {
  async findAll() {
    const { rows } = await pool.query('SELECT * FROM system_settings ORDER BY key');
    return rows;
  },
  async get(key) {
    const { rows } = await pool.query('SELECT * FROM system_settings WHERE key=$1', [key]);
    return rows[0] || null;
  },
  async set(key, value) {
    const { rows } = await pool.query(
      `INSERT INTO system_settings (key,value,updated_at) VALUES ($1,$2,NOW())
       ON CONFLICT (key) DO UPDATE SET value=$2,updated_at=NOW() RETURNING *`,
      [key, value]
    );
    return rows[0];
  },
  async setMany(settings) {
    for (const [key, value] of Object.entries(settings)) {
      await Settings.set(key, String(value));
    }
  },
};
module.exports = Settings;
