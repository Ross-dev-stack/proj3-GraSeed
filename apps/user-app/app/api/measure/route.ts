import { NextResponse } from "next/server";
import { prisma } from "@repo/db";

export async function POST(req: Request) {
  const body = await req.json();

  // Call Flask API
  const res = await fetch("http://localhost:5000/measure", {
    method: "POST",
    body: new URLSearchParams({
      ppmm: body.ppmm,
      input_file: body.inputFile,
      output_file: body.outputFile,
      unique_id: body.uniqueId,
    }),
  });

  const data = await res.json();

  // Save in DB
  await prisma.measurement.create({
    data: {
      userId: body.userId,
      uniqueId: body.uniqueId,
      ppmm: body.ppmm,
      outputFile: body.outputFile,
      rawLog: data.stdout,
    },
  });

  return NextResponse.json(data);
}
