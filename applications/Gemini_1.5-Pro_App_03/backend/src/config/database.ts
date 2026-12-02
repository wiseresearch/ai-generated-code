import { Sequelize } from 'sequelize-typescript';
import { User } from '../models/User';
import { Product } from '../models/Product';
import { Order } from '../models/Order';
import { OrderItem } from '../models/OrderItem';

const sequelize = new Sequelize({
  database: process.env.DB_NAME || 'shop_system',
  dialect: 'postgres',
  username: process.env.DB_USER || 'shop_user',
  password: process.env.DB_PASSWORD || 'shop_password',
  host: process.env.DB_HOST || 'localhost',
  port: parseInt(process.env.DB_PORT || '5432'),
  models: [User, Product, Order, OrderItem],
  logging: false,
});

export default sequelize;
