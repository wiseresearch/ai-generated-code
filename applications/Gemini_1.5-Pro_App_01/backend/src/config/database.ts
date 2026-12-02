import { DataSource } from "typeorm";
import { User } from "../models/User";
import { DataRecord } from "../models/DataRecord";

export const AppDataSource = new DataSource({
  type: "postgres",
  host: process.env.DB_HOST || "localhost",
  port: parseInt(process.env.DB_PORT || "5432"),
  username: process.env.DB_USER || "admin_user",
  password: process.env.DB_PASSWORD || "admin_password",
  database: process.env.DB_NAME || "admin_system",
  synchronize: true,
  logging: false,
  entities: [User, DataRecord],
  subscribers: [],
  migrations: [],
});
