const express = require('express');
const router = express.Router();
const { body, validationResult } = require('express-validator');
const User = require('../models/User');
const Log = require('../models/Log');
const { requireAuth, requireAdmin } = require('../middleware/auth');

router.get('/', requireAuth, requireAdmin, async (req, res) => {
  try { return res.json(await User.findAll(req.query)); }
  catch(err) { console.error(err); return res.status(500).json({ error:'Erreur serveur' }); }
});

router.get('/stats', requireAuth, requireAdmin, async (req, res) => {
  try { return res.json(await User.stats()); }
  catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.get('/me', requireAuth, async (req, res) => {
  try {
    const user = await User.findById(req.session.userId);
    if (!user) return res.status(404).json({ error:'Introuvable' });
    return res.json(user);
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.get('/:id', requireAuth, requireAdmin, async (req, res) => {
  try {
    const user = await User.findById(parseInt(req.params.id));
    if (!user) return res.status(404).json({ error:'Utilisateur introuvable' });
    return res.json(user);
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.post('/', requireAuth, requireAdmin, [
  body('username').trim().isLength({min:3,max:50}).matches(/^[a-zA-Z0-9_]+$/),
  body('email').trim().isEmail().normalizeEmail(),
  body('password').isLength({min:8}).matches(/[A-Z]/).matches(/[0-9]/),
  body('role').isIn(['admin','user']),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors:errors.array() });
  const { username, email, password, role, first_name, last_name, department } = req.body;
  try {
    if (await User.emailExists(email)) return res.status(409).json({ errors:[{msg:'E-mail déjà utilisé'}] });
    if (await User.usernameExists(username)) return res.status(409).json({ errors:[{msg:"Nom d'utilisateur déjà pris"}] });
    const user = await User.create({ username, email, password, role, first_name:first_name||'', last_name:last_name||'', department:department||'' });
    await Log.create({ user_id:req.session.userId, username:req.session.username, action:'CREATE_USER', resource:'users', details:`Créé: ${username}`, ip_address:req.ip });
    return res.status(201).json(user);
  } catch(err) { console.error(err); return res.status(500).json({ error:'Erreur serveur' }); }
});

router.put('/:id', requireAuth, requireAdmin, [
  body('username').trim().isLength({min:3,max:50}).matches(/^[a-zA-Z0-9_]+$/),
  body('email').trim().isEmail().normalizeEmail(),
  body('role').isIn(['admin','user']),
  body('status').isIn(['active','inactive','suspended']),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors:errors.array() });
  const id = parseInt(req.params.id);
  try {
    if (await User.emailExists(req.body.email, id)) return res.status(409).json({ errors:[{msg:'E-mail déjà utilisé'}] });
    if (await User.usernameExists(req.body.username, id)) return res.status(409).json({ errors:[{msg:"Nom d'utilisateur déjà pris"}] });
    const user = await User.update(id, req.body);
    if (!user) return res.status(404).json({ error:'Utilisateur introuvable' });
    await Log.create({ user_id:req.session.userId, username:req.session.username, action:'UPDATE_USER', resource:'users', details:`Modifié: ${user.username}`, ip_address:req.ip });
    return res.json(user);
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.put('/me/profile', requireAuth, [
  body('first_name').trim().isLength({max:100}).optional({checkFalsy:true}),
  body('last_name').trim().isLength({max:100}).optional({checkFalsy:true}),
  body('department').trim().isLength({max:100}).optional({checkFalsy:true}),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors:errors.array() });
  try {
    const user = await User.updateProfile(req.session.userId, req.body);
    return res.json(user);
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.put('/me/password', requireAuth, [
  body('current_password').notEmpty(),
  body('new_password').isLength({min:8}).matches(/[A-Z]/).matches(/[0-9]/),
  body('confirm_password').custom((val,{req})=>{
    if(val!==req.body.new_password) throw new Error('Les mots de passe ne correspondent pas');
    return true;
  }),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors:errors.array() });
  try {
    const { rows } = await require('../config/db').query('SELECT password_hash FROM users WHERE id=$1',[req.session.userId]);
    if (!rows[0]) return res.status(404).json({ error:'Introuvable' });
    const ok = await User.verifyPassword(req.body.current_password, rows[0].password_hash);
    if (!ok) return res.status(401).json({ errors:[{msg:'Mot de passe actuel incorrect'}] });
    await User.updatePassword(req.session.userId, req.body.new_password);
    await Log.create({ user_id:req.session.userId, username:req.session.username, action:'CHANGE_PASSWORD', resource:'users', ip_address:req.ip });
    return res.json({ ok:true });
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

router.delete('/:id', requireAuth, requireAdmin, async (req, res) => {
  const id = parseInt(req.params.id);
  if (id===req.session.userId) return res.status(400).json({ error:'Impossible de supprimer votre propre compte' });
  try {
    const user = await User.findById(id);
    const ok = await User.delete(id);
    if (!ok) return res.status(404).json({ error:'Utilisateur introuvable' });
    await Log.create({ user_id:req.session.userId, username:req.session.username, action:'DELETE_USER', resource:'users', details:`Supprimé: ${user?.username}`, ip_address:req.ip });
    return res.json({ ok:true });
  } catch { return res.status(500).json({ error:'Erreur serveur' }); }
});

module.exports = router;
