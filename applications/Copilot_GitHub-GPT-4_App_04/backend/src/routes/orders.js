const express = require('express');
const prisma = require('../prisma');
const { authRequired, adminRequired } = require('../middleware/auth');

const router = express.Router();

router.post('/simulate', authRequired, async (req, res) => {
  const { items } = req.body;
  if (!Array.isArray(items) || items.length === 0) {
    return res.status(400).json({ message: 'No items' });
  }

  const productIds = items.map(i => i.productId);
  const products = await prisma.product.findMany({
    where: { id: { in: productIds } }
  });

  let total = 0;
  const detailed = items.map(i => {
    const p = products.find(pr => pr.id === i.productId);
    if (!p) return null;
    const lineTotal = p.price * i.quantity;
    total += lineTotal;
    return {
      productId: p.id,
      name: p.name,
      price: p.price,
      quantity: i.quantity,
      lineTotal
    };
  }).filter(Boolean);

  return res.json({ total, items: detailed });
});

router.post('/', authRequired, async (req, res) => {
  const { items } = req.body;
  if (!Array.isArray(items) || items.length === 0) {
    return res.status(400).json({ message: 'No items' });
  }

  const productIds = items.map(i => i.productId);
  const products = await prisma.product.findMany({
    where: { id: { in: productIds } }
  });

  if (products.length !== items.length) {
    return res.status(400).json({ message: 'Invalid products' });
  }

  let total = 0;
  const orderItemsData = [];

  for (const item of items) {
    const product = products.find(p => p.id === item.productId);
    if (!product) continue;
    if (product.stock < item.quantity) {
      return res.status(400).json({ message: `Not enough stock for ${product.name}` });
    }
    const lineTotal = product.price * item.quantity;
    total += lineTotal;
    orderItemsData.push({
      productId: product.id,
      quantity: item.quantity,
      price: product.price
    });
  }

  const order = await prisma.$transaction(async (tx) => {
    const createdOrder = await tx.order.create({
      data: {
        userId: req.user.id,
        total,
        status: 'PENDING',
        items: {
          create: orderItemsData
        }
      },
      include: { items: true }
    });

    for (const item of orderItemsData) {
      await tx.product.update({
        where: { id: item.productId },
        data: { stock: { decrement: item.quantity } }
      });
    }

    return createdOrder;
  });

  res.status(201).json(order);
});

router.get('/me', authRequired, async (req, res) => {
  const orders = await prisma.order.findMany({
    where: { userId: req.user.id },
    include: { items: { include: { product: true } } },
    orderBy: { createdAt: 'desc' }
  });
  res.json(orders);
});

router.get('/', authRequired, adminRequired, async (req, res) => {
  const orders = await prisma.order.findMany({
    include: { user: true, items: { include: { product: true } } },
    orderBy: { createdAt: 'desc' }
  });
  res.json(orders);
});

module.exports = router;
