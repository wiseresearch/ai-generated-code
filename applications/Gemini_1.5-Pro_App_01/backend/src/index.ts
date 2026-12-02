import "reflect-metadata";
import express from "express";
import cors from "cors";
import { AppDataSource } from "./config/database";
import authRoutes from "./routes/auth.routes";
import userRoutes from "./routes/user.routes";
import dataRoutes from "./routes/data.routes";
import bcrypt from "bcryptjs";
import { User } from "./models/User";

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

app.use("/api/auth", authRoutes);
app.use("/api/users", userRoutes);
app.use("/api/data", dataRoutes);

AppDataSource.initialize()
  .then(async () => {
    console.log("Base de données Postgres connectée.");
    
    // Seed admin par défaut si inexistant
    const userRepository = AppDataSource.getRepository(User);
    const defaultAdmin = await userRepository.findOneBy({ email: "admin@gemini.com" });
    if (!defaultAdmin) {
      const hashedPassword = await bcrypt.hash("admin123", 10);
      const admin = userRepository.create({
        name: "Admin Général",
        email: "admin@gemini.com",
        password: hashedPassword,
        role: "admin"
      });
      await userRepository.save(admin);
      console.log("Compte Admin par défaut créé : admin@gemini.com / admin123");
    }

    app.listen(PORT, () => {
      console.log(`Serveur démarré sur le port ${PORT}`);
    });
  })
  .catch((error) => console.log("Erreur lors de la connexion à la base de données:", error));
