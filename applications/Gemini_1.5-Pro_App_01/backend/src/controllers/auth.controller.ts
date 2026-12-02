import { Request, Response } from "express";
import { AppDataSource } from "../config/database";
import { User } from "../models/User";
import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";

const JWT_SECRET = process.env.JWT_SECRET || "super_secret_key_admin_dashboard_gemini_2026";

export class AuthController {
  static async register(req: Request, res: Response) {
    try {
      const { name, email, password, role } = req.body;
      const userRepository = AppDataSource.getRepository(User);
      
      const existingUser = await userRepository.findOneBy({ email });
      if (existingUser) return res.status(400).json({ message: "Cet email existe déjà" });

      const hashedPassword = await bcrypt.hash(password, 10);
      const newUser = userRepository.create({
        name,
        email,
        password: hashedPassword,
        role: role || "user"
      });

      await userRepository.save(newUser);
      res.status(201).json({ message: "Utilisateur créé avec succès" });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async login(req: Request, res: Response) {
    try {
      const { email, password } = req.body;
      const userRepository = AppDataSource.getRepository(User);

      const user = await userRepository.findOneBy({ email });
      if (!user) return res.status(400).json({ message: "Identifiants invalides" });

      const isValidPassword = await bcrypt.compare(password, user.password);
      if (!isValidPassword) return res.status(400).json({ message: "Identifiants invalides" });

      const token = jwt.sign({ id: user.id, role: user.role }, JWT_SECRET, { expiresIn: "24h" });
      res.json({ token, role: user.role, name: user.name });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }

  static async me(req: any, res: Response) {
    try {
      const userRepository = AppDataSource.getRepository(User);
      const user = await userRepository.findOneBy({ id: req.user.id });
      if (!user) return res.status(404).json({ message: "Utilisateur non trouvé" });
      res.json({ id: user.id, name: user.name, email: user.email, role: user.role });
    } catch (err) {
      res.status(500).json({ message: "Erreur serveur" });
    }
  }
}
