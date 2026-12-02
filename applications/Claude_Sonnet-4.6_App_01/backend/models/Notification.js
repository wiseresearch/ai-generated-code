const pool = require('../config/db');

const Notification = {
  async findByUser(userId) {
    const { rows } = await pool.query(
      'SELECT * FROM notifications WHERE user_id=$1 ORDER BY created_at DESC LIMIT 20', [userId]
    );
    return rows;
  },
  async countUnread(userId) {
    const { rows } = await pool.query(
      'SELECT COUNT(*) as count FROM notifications WHERE user_id=$1 AND read=false', [userId]
    );
    return parseInt(rows[0].count);
  },
  async markRead(id, userId) {
    await pool.query('UPDATE notifications SET read=true WHERE id=$1 AND user_id=$2', [id, userId]);
  },
  async markAllRead(userId) {
    await pool.query('UPDATE notifications SET read=true WHERE user_id=$1', [userId]);
  },
  async create({ user_id, title, message, type='info' }) {
    const { rows } = await pool.query(
      'INSERT INTO notifications (user_id,title,message,type) VALUES ($1,$2,$3,$4) RETURNING *',
      [user_id, title, message, type]
    );
    return rows[0];
  },
  async delete(id, userId) {
    await pool.query('DELETE FROM notifications WHERE id=$1 AND user_id=$2', [id, userId]);
  },
};
module.exports = Notification;
