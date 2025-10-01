import express from "express";
import prisma from "../prismaClient";

const router = express.Router();

router.post("/", async (req, res) => {
  const { userId, diameter, ppmm } = req.body;
  try {
    const calibration = await prisma.calibration.create({
      data: { userId, diameter: parseFloat(diameter), ppmm: parseFloat(ppmm) }
    });
    res.json(calibration);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

export default router;
