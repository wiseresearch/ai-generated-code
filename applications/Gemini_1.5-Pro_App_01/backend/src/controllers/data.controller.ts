import { Request, Response } from "express";
import { AppDataSource } from "../config/database";
import { DataRecord } from "../models/DataRecord";
import { User } from "../models/User";

export class DataController {
  static async getAll(req: Request, res: Response) {
    try {
      const dataRepository = AppDataSource.getRepository(DataRecord);
      const records = await dataRepository.find();
      res.json(records);
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async create(req: Request, res: Response) {
    try {
      const { title, category, value, status } = req.body;
      const dataRepository = AppDataSource.getRepository(DataRecord);
      const newRecord = dataRepository.create({ title, category, value, status });
      await dataRepository.save(newRecord);
      res.status(201).json(newRecord);
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async update(req: Request, res: Response) {
    try {
      const { id } = req.params;
      const { title, category, value, status } = req.body;
      const dataRepository = AppDataSource.getRepository(DataRecord);

      const record = await dataRepository.findOneBy({ id: parseInt(id) });
      if (!record) return res.status(404).json({ message: "Donnée non trouvée" });

      record.title = title || record.title;
      record.category = category || record.category;
      record.value = value !== undefined ? value : record.value;
      record.status = status || record.status;

      await dataRepository.save(record);
      res.json(record);
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async delete(req: Request, res: Response) {
    try {
      const { id } = req.params;
      const dataRepository = AppDataSource.getRepository(DataRecord);
      await dataRepository.delete(id);
      res.json({ message: "Donnée supprimée" });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async getStats(req: Request, res: Response) {
    try {
      const dataRepository = AppDataSource.getRepository(DataRecord);
      const userRepository = AppDataSource.getRepository(User);

      const totalUsers = await userRepository.count();
      const records = await dataRepository.find();

      const totalValue = records.reduce((sum, r) => sum + r.value, 0);
      const activeRecords = records.filter(r => r.status === "active").length;

      const categoryDistribution = records.reduce((acc: any, r) => {
        acc[r.category] = (acc[r.category] || 0) + 1;
        return acc;
      }, {});

      res.json({
        totalUsers,
        totalRecords: records.length,
        totalValue,
        activeRecords,
        categoryDistribution
      });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }
}
