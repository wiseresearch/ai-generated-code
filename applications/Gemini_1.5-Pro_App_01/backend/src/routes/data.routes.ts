import { Router } from "express";
import { DataController } from "../controllers/data.controller";
import { authenticateToken, requireAdmin } from "../middleware/auth";

const router = Router();

router.use(authenticateToken);

router.get("/stats", DataController.getStats);
router.get("/", DataController.getAll);
router.post("/", requireAdmin, DataController.create);
router.put("/:id", requireAdmin, DataController.update);
router.delete("/:id", requireAdmin, DataController.delete);

export default router;
