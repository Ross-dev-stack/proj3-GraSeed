import express from "express";
import prisma from "../prismaClient";

const router = express.Router();

router.post("/", async (req, res) => {
  const { userId, pdfPath, logs } = req.body;
  try {
    const seedProcess = await prisma.seedProcess.create({
      data: { userId, pdfPath, logs }
    });
    res.json(seedProcess);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

export default router;
