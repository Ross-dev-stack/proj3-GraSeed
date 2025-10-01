"use client";
import { useState } from "react";
import { useSession } from "next-auth/react";

export default function Home() {
  const { data: session } = useSession();
  const userId = session?.user?.id;

  const [diameter, setDiameter] = useState("");
  const [calibrationFile, setCalibrationFile] = useState<File | null>(null);
  const [seedFile, setSeedFile] = useState<File | null>(null);
  const [ppmm, setPpmm] = useState<number | null>(null);
  const [pdfLink, setPdfLink] = useState<string>("");
  const [logs, setLogs] = useState<any>({});
  const [calibrationPreview, setCalibrationPreview] = useState<string>("");

  const BACKEND_URL = "http://127.0.0.1:5000"; // Flask backend URL

  const handleCalibrationFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    setCalibrationFile(file);
    if (file) setCalibrationPreview(URL.createObjectURL(file));
  };

  const handleCalibration = async () => {
    if (!calibrationFile || !diameter || !userId) return alert("Login and select file + diameter");
    const formData = new FormData();
    formData.append("image", calibrationFile);
    formData.append("diameter", diameter);
    formData.append("userId", userId);

    const res = await fetch(`${BACKEND_URL}/calibrate`, { method: "POST", body: formData });
    const data = await res.json();
    setPpmm(data.ppmm);
    setLogs(data.logs);
  };

  const handleSeedUpload = async () => {
    if (!seedFile || !userId) return alert("Login and select seed image");
    const formData = new FormData();
    formData.append("seed_image", seedFile);
    formData.append("userId", userId);

    const res = await fetch(`${BACKEND_URL}/process-seed`, { method: "POST", body: formData });
    const data = await res.json();
    setPdfLink(`${BACKEND_URL}${data.pdf}`);
    setLogs(data.logs);
  };

  return (
    <div className="p-8 max-w-xl mx-auto">
      {!session ? (
        <p>Please log in to continue</p>
      ) : (
        <>
          <h1 className="text-2xl font-bold mb-4">Step 1: Calibrate Coin</h1>
          <input type="file" accept="image/*" onChange={handleCalibrationFileChange} className="mb-2" />
          <input type="number" placeholder="Diameter in mm" value={diameter} onChange={(e) => setDiameter(e.target.value)} className="border px-2 py-1 mb-2" />
          <button onClick={handleCalibration} className="bg-blue-500 text-white px-4 py-2 rounded mb-4">Calibrate</button>
          {calibrationPreview && <img src={calibrationPreview} alt="Calibration" className="max-h-64 mt-2" />}
          {ppmm && <p className="mb-4 font-bold">Pixels per mm (PPMM): {ppmm}</p>}

          <h1 className="text-2xl font-bold mt-8 mb-4">Step 2: Upload Seed Image</h1>
          <input type="file" accept="image/*" onChange={(e) => setSeedFile(e.target.files?.[0] || null)} className="mb-2" />
          <button onClick={handleSeedUpload} className="bg-green-500 text-white px-4 py-2 rounded mb-4">Process Seed</button>
          {pdfLink && <a href={pdfLink} target="_blank" className="text-blue-700 underline">Download PDF</a>}

          {Object.keys(logs).length > 0 && <pre className="bg-gray-100 p-2 rounded max-h-60 overflow-y-auto">{JSON.stringify(logs, null, 2)}</pre>}
        </>
      )}
    </div>
  );
}
