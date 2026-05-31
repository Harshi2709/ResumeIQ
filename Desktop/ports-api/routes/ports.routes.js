import {Router} from "express";
import {getAllPorts} from '../controllers/ports.controllers.js';
import {getPortByCode} from '../controllers/ports.controllers.js';
import {createPort, deletePort} from '../controllers/ports.controllers.js';
const router =Router();

router.get("/",getAllPorts);
router.get("/:code",getPortByCode);
router.post("/",createPort);
router.delete("/:code",deletePort);

export default router;