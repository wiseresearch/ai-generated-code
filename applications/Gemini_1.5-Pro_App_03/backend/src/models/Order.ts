import { Table, Column, Model, DataType, ForeignKey, BelongsTo, HasMany } from 'sequelize-typescript';
import { User } from './User';
import { OrderItem } from './OrderItem';

@Table({ tableName: 'orders' })
export class Order extends Model {
  @Column({ type: DataType.UUID, defaultValue: DataType.UUIDV4, primaryKey: true })
  id!: string;

  @ForeignKey(() => User)
  @Column({ type: DataType.UUID, allowNull: false })
  userId!: string;

  @BelongsTo(() => User)
  user!: User;

  @Column({ type: DataType.DECIMAL(10, 2), allowNull: false })
  totalPrice!: number;

  @Column({ type: DataType.STRING, defaultValue: 'pending', allowNull: false })
  status!: string;

  @HasMany(() => OrderItem)
  items!: OrderItem[];
}
