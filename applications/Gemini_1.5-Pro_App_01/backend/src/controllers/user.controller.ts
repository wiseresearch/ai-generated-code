import { Request, Response } from "express";
import { AppDataSource } from "../config/database";
import { User } from "../models/User";

export class UserController {
  static async getAll(req: Request, res: Response) {
    try {
      const userRepository = AppDataSource.getRepository(User);
      const users = await userRepository.find({ select: ["id", "name", "email", "role", "createdAt"] });
      res.json(users);
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async updateRole(req: Request, res: Response) {
    try {
      const { id } = req.params;
      const { role } = req.body;
      const userRepository = AppDataSource.getRepository(User);

      const user = await userRepository.findOneBy({ id: parseInt(id) });
      if (!user) return res.status(404).json({ message: "Utilisateur non trouvé" });

      user.role = role;
      await userRepository.save(user);
      res.json({ message: "Rôle mis à jour" });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async delete(req: Request, res: Response) {
    try {
      const { id } = req.params;
      const userRepository = AppDataSource.getRepository(User);
      await userRepository.delete(id);
      res.json({ message: "Utilisateur supprimé" });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }
}
