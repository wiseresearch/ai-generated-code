const express = require('express');
const router = express.Router();
const Notification = require('../models/Notification');
const { requireAuth } = require('../middleware/auth');

router.get('/', requireAuth, async (req, res) => {
  try { return res.json(await Notification.findByUser(req.session.userId)); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.get('/unread', requireAuth, async (req, res) => {
  try { return res.json({ count: await Notification.countUnread(req.session.userId) }); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.patch('/:id/read', requireAuth, async (req, res) => {
  try { await Notification.markRead(parseInt(req.params.id), req.session.userId); return res.json({ ok:true }); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.patch('/read-all', requireAuth, async (req, res) => {
  try { await Notification.markAllRead(req.session.userId); return res.json({ ok:true }); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.delete('/:id', requireAuth, async (req, res) => {
  try { await Notification.delete(parseInt(req.params.id), req.session.userId); return res.json({ ok:true }); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

module.exports = router;
