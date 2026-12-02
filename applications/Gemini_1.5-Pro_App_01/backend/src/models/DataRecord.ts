import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn } from "typeorm";

@Entity()
export class DataRecord {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column()
  title!: string;

  @Column()
  category!: string;

  @Column("float")
  value!: number;

  @Column({ default: "active" })
  status!: string;

  @CreateDateColumn()
  createdAt!: Date;
}
