const pool = require('../config/db');

const Log = {
  async create({ user_id, username, action, resource, details, ip_address }) {
    await pool.query(
      `INSERT INTO activity_logs (user_id,username,action,resource,details,ip_address)
       VALUES ($1,$2,$3,$4,$5,$6)`,
      [user_id||null, username||null, action, resource||null, details||null, ip_address||null]
    );
  },
  async findAll({ limit=50, offset=0, user_id, action } = {}) {
    let q = `SELECT l.*, u.email FROM activity_logs l
             LEFT JOIN users u ON l.user_id=u.id WHERE 1=1`;
    const params = [];
    if (user_id) { params.push(user_id); q += ` AND l.user_id=$${params.length}`; }
    if (action) { params.push(`%${action}%`); q += ` AND l.action ILIKE $${params.length}`; }
    params.push(limit); q += ` ORDER BY l.created_at DESC LIMIT $${params.length}`;
    params.push(offset); q += ` OFFSET $${params.length}`;
    const { rows } = await pool.query(q, params);
    return rows;
  },
  async count() {
    const { rows } = await pool.query('SELECT COUNT(*) as total FROM activity_logs');
    return parseInt(rows[0].total);
  },
  async activityByDay(days=30) {
    const { rows } = await pool.query(`
      SELECT DATE(created_at) as date, COUNT(*) as count
      FROM activity_logs
      WHERE created_at > NOW()-INTERVAL '${days} days'
      GROUP BY DATE(created_at)
      ORDER BY date
    `);
    return rows;
  },
  async actionBreakdown() {
    const { rows } = await pool.query(`
      SELECT action, COUNT(*) as count
      FROM activity_logs
      GROUP BY action ORDER BY count DESC LIMIT 10
    `);
    return rows;
  },
};
module.exports = Log;
