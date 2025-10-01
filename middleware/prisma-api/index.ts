import express from "express";
import cors from "cors";
import { PrismaClient } from "@prisma/client";

const app = express();
app.use(cors());
app.use(express.json());

const prisma = new PrismaClient();

// Insert calibration
app.post("/add-calibration", async (req, res) => {
  const { userId, diameter, ppmm } = req.body;
  if (!userId || !diameter || !ppmm) return res.status(400).json({ error: "Missing fields" });

  const calibration = await prisma.calibration.create({
    data: { diameter: parseFloat(diameter), ppmm: parseFloat(ppmm), userId },
  });
  res.json(calibration);
});

// Insert seed process
app.post("/add-seed", async (req, res) => {
  const { userId, logs, pdfPath } = req.body;
  if (!userId || !logs || !pdfPath) return res.status(400).json({ error: "Missing fields" });

  const seed = await prisma.seedProcess.create({
    data: { logs: JSON.stringify(logs), pdfPath, userId },
  });
  res.json(seed);
});

app.listen(4000, () => console.log("Prisma middleware running on port 4000"));
