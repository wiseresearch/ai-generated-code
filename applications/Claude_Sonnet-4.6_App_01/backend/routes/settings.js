const express = require('express');
const router = express.Router();
const Settings = require('../models/Settings');
const Log = require('../models/Log');
const { requireAuth, requireAdmin } = require('../middleware/auth');

router.get('/', requireAuth, requireAdmin, async (req, res) => {
  try { return res.json(await Settings.findAll()); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.put('/', requireAuth, requireAdmin, async (req, res) => {
  try {
    await Settings.setMany(req.body);
    await Log.create({ user_id:req.session.userId, username:req.session.username, action:'UPDATE_SETTINGS', resource:'settings', ip_address:req.ip });
    return res.json({ ok:true });
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

module.exports = router;
