const express = require('express');
const prisma = require('../prisma');
const { authRequired, adminRequired } = require('../middleware/auth');
const bcrypt = require('bcryptjs');

const router = express.Router();

router.use(authRequired, adminRequired);

router.get('/users', async (req, res) => {
  const users = await prisma.user.findMany({
    select: { id: true, email: true, name: true, role: true, createdAt: true }
  });
  res.json(users);
});

router.put('/users/:id/role', async (req, res) => {
  const id = Number(req.params.id);
  const { role } = req.body;
  if (!['USER', 'ADMIN'].includes(role)) {
    return res.status(400).json({ message: 'Invalid role' });
  }
  const user = await prisma.user.update({
    where: { id },
    data: { role }
  });
  res.json({ id: user.id, email: user.email, role: user.role });
});

router.post('/users', async (req, res) => {
  const { email, password, name, role } = req.body;
  const hash = await bcrypt.hash(password, 10);
  const user = await prisma.user.create({
    data: {
      email,
      password: hash,
      name,
      role: role === 'ADMIN' ? 'ADMIN' : 'USER'
    }
  });
  res.status(201).json({ id: user.id, email: user.email, role: user.role });
});

router.delete('/users/:id', async (req, res) => {
  const id = Number(req.params.id);
  await prisma.user.delete({ where: { id } });
  res.status(204).end();
});

module.exports = router;
