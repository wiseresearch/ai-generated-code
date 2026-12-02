const express = require('express');
const router = express.Router();
const { body, validationResult } = require('express-validator');
const User = require('../models/User');
const Log = require('../models/Log');

router.post('/register', [
  body('username').trim().isLength({min:3,max:50}).matches(/^[a-zA-Z0-9_]+$/).withMessage("Nom d'utilisateur invalide"),
  body('email').trim().isEmail().normalizeEmail().withMessage('E-mail invalide'),
  body('password').isLength({min:8}).matches(/[A-Z]/).matches(/[0-9]/).withMessage('Mot de passe trop faible'),
  body('confirm_password').custom((val,{req}) => {
    if (val!==req.body.password) throw new Error('Les mots de passe ne correspondent pas');
    return true;
  }),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors: errors.array() });
  const { username, email, password, first_name, last_name, department } = req.body;
  try {
    if (await User.emailExists(email)) return res.status(409).json({ errors:[{msg:'E-mail déjà utilisé'}] });
    if (await User.usernameExists(username)) return res.status(409).json({ errors:[{msg:"Nom d'utilisateur déjà pris"}] });
    const user = await User.create({ username, email, password, first_name:first_name||'', last_name:last_name||'', department:department||'' });
    req.session.userId = user.id;
    req.session.role = user.role;
    req.session.username = user.username;
    await Log.create({ user_id:user.id, username:user.username, action:'REGISTER', resource:'auth', details:'Nouveau compte créé', ip_address:req.ip });
    return res.status(201).json({ user:{ id:user.id, username:user.username, role:user.role } });
  } catch(err) { console.error(err); return res.status(500).json({ errors:[{msg:'Erreur serveur'}] }); }
});

router.post('/login', [
  body('email').trim().isEmail().normalizeEmail(),
  body('password').notEmpty(),
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(422).json({ errors: errors.array() });
  try {
    const user = await User.findByEmail(req.body.email);
    if (!user || !(await User.verifyPassword(req.body.password, user.password_hash)))
      return res.status(401).json({ errors:[{msg:'Identifiants incorrects'}] });
    if (user.status === 'suspended')
      return res.status(403).json({ errors:[{msg:'Compte suspendu'}] });
    req.session.regenerate(async err => {
      if (err) return res.status(500).json({ errors:[{msg:'Erreur session'}] });
      req.session.userId = user.id;
      req.session.role = user.role;
      req.session.username = user.username;
      await User.updateLastLogin(user.id);
      await Log.create({ user_id:user.id, username:user.username, action:'LOGIN', resource:'auth', ip_address:req.ip });
      return res.json({ user:{ id:user.id, username:user.username, role:user.role } });
    });
  } catch(err) { console.error(err); return res.status(500).json({ errors:[{msg:'Erreur serveur'}] }); }
});

router.post('/logout', async (req, res) => {
  const { userId, username } = req.session;
  req.session.destroy(async err => {
    if (err) return res.status(500).json({ error:'Erreur déconnexion' });
    if (userId) await Log.create({ user_id:userId, username, action:'LOGOUT', resource:'auth', ip_address:req.ip });
    res.clearCookie('connect.sid');
    return res.json({ ok:true });
  });
});

router.get('/me', (req, res) => {
  if (!req.session.userId) return res.status(401).json({ error:'Non authentifié' });
  return res.json({ id:req.session.userId, username:req.session.username, role:req.session.role });
});

module.exports = router;
