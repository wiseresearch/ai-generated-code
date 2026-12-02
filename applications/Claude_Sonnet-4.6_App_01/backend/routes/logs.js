const express = require('express');
const router = express.Router();
const Log = require('../models/Log');
const { requireAuth, requireAdmin } = require('../middleware/auth');

router.get('/', requireAuth, requireAdmin, async (req, res) => {
  try {
    const { limit=50, offset=0, user_id, action } = req.query;
    return res.json(await Log.findAll({ limit:parseInt(limit), offset:parseInt(offset), user_id, action }));
  } catch(err) { console.error(err); return res.status(500).json({ error:'Erreur serveur' }); }
});

router.get('/stats', requireAuth, requireAdmin, async (req, res) => {
  try {
    const [total, byDay, byAction] = await Promise.all([
      Log.count(), Log.activityByDay(30), Log.actionBreakdown()
    ]);
    return res.json({ total, by_day:byDay, by_action:byAction });
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

module.exports = router;
