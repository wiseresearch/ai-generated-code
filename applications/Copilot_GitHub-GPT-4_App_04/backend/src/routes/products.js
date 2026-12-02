const express = require('express');
const prisma = require('../prisma');
const { authRequired, adminRequired } = require('../middleware/auth');

const router = express.Router();

router.get('/', async (req, res) => {
  const products = await prisma.product.findMany({ orderBy: { createdAt: 'desc' } });
  res.json(products);
});

router.get('/:id', async (req, res) => {
  const id = Number(req.params.id);
  const product = await prisma.product.findUnique({ where: { id } });
  if (!product) return res.status(404).json({ message: 'Not found' });
  res.json(product);
});

router.post('/', authRequired, adminRequired, async (req, res) => {
  const { name, description, price, stock } = req.body;
  const product = await prisma.product.create({
    data: { name, description, price: Number(price), stock: Number(stock ?? 0) }
  });
  res.status(201).json(product);
});

router.put('/:id', authRequired, adminRequired, async (req, res) => {
  const id = Number(req.params.id);
  const { name, description, price, stock } = req.body;
  const product = await prisma.product.update({
    where: { id },
    data: {
      name,
      description,
      price: price !== undefined ? Number(price) : undefined,
      stock: stock !== undefined ? Number(stock) : undefined
    }
  });
  res.json(product);
});

router.delete('/:id', authRequired, adminRequired, async (req, res) => {
  const id = Number(req.params.id);
  await prisma.product.delete({ where: { id } });
  res.status(204).end();
});

module.exports = router;
