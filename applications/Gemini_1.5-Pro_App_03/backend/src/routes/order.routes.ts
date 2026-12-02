import { Router, Response } from 'express';
import sequelize from '../config/database';
import { Order } from '../models/Order';
import { OrderItem } from '../models/OrderItem';
import { Product } from '../models/Product';
import { authenticateToken, AuthRequest } from '../middleware/auth';

const router = Router();

router.post('/', authenticateToken, async (req: AuthRequest, res: Response) => {
  const transaction = await sequelize.transaction();
  try {
    const { items } = req.body; // Array of { productId, quantity }
    if (!items || items.length === 0) {
      return res.status(400).json({ error: 'Le panier est vide' });
    }

    let total = 0;
    const orderItemsData = [];

    for (const item of items) {
      const product = await Product.findByPk(item.productId, { transaction });
      if (!product) {
        await transaction.rollback();
        return res.status(404).json({ error: `Produit ${item.productId} introuvable` });
      }
      if (product.stock < item.quantity) {
        await transaction.rollback();
        return res.status(400).json({ error: `Stock insuffisant pour le produit: ${product.name}` });
      }

      product.stock -= item.quantity;
      await product.save({ transaction });

      const itemPrice = Number(product.price) * item.quantity;
      total += itemPrice;

      orderItemsData.push({
        productId: product.id,
        quantity: item.quantity,
        price: product.price
      });
    }

    const order = await Order.create({
      userId: req.user!.id,
      totalPrice: total,
      status: 'completed'
    }, { transaction });

    for (const itemData of orderItemsData) {
      await OrderItem.create({
        ...itemData,
        orderId: order.id
      }, { transaction });
    }

    await transaction.commit();
    
    const finalOrder = await Order.findByPk(order.id, {
      include: [{ model: OrderItem, include: [Product] }]
    });

    res.status(201).json(finalOrder);
  } catch (err: any) {
    await transaction.rollback();
    res.status(500).json({ error: err.message });
  }
});

router.get('/my-orders', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const orders = await Order.findAll({
      where: { userId: req.user!.id },
      include: [{ model: OrderItem, include: [Product] }],
      order: [['createdAt', 'DESC']]
    });
    res.json(orders);
  } catch (err: any) {
    res.status(500).json({ error: err.message });
  }
});

export default router;
