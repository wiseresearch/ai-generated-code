import { Router } from "express";
import { UserController } from "../controllers/user.controller";
import { authenticateToken, requireAdmin } from "../middleware/auth";

const router = Router();

router.use(authenticateToken, requireAdmin);

router.get("/", UserController.getAll);
router.put("/:id/role", UserController.updateRole);
router.delete("/:id", UserController.delete);

export default router;
