from flask import Flask, request, jsonify
import os, subprocess, uuid
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# storage folders
BASE = os.path.join(os.getcwd(), "storage")
UPLOAD = os.path.join(BASE, "uploads")
PDFS = os.path.join(BASE, "pdfs")
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(PDFS, exist_ok=True)

PRISMA_URL = "http://127.0.0.1:4000"  # Node middleware

def run_script(script, args):
    result = subprocess.run(["python", os.path.join("scripts", script)] + args, capture_output=True, text=True)
    return {"stdout": result.stdout, "stderr": result.stderr, "status": "success" if result.returncode == 0 else "error"}

@app.route("/calibrate", methods=["POST"])
def calibrate():
    file = request.files["image"]
    diameter = request.form["diameter"]
    userId = request.form["userId"]
    temp_path = os.path.join(UPLOAD, "temp_coin.png")
    file.save(temp_path)

    result = run_script("calibrate.py", [diameter, str(uuid.uuid4()), temp_path, "temp_calibrated.png"])
    os.remove(temp_path)

    try:
        ppmm = float(result["stdout"].strip())
    except:
        ppmm = None

    # Send to Node middleware
    if ppmm:
        requests.post(f"{PRISMA_URL}/add-calibration", json={"userId": userId, "diameter": diameter, "ppmm": ppmm})

    return jsonify({"ppmm": ppmm, "logs": result})

@app.route("/process-seed", methods=["POST"])
def process_seed():
    file = request.files["seed_image"]
    userId = request.form["userId"]
    seed_path = os.path.join(UPLOAD, "current_seed.png")
    file.save(seed_path)

    unique_id = str(uuid.uuid4())
    scripts = [
        ("measure_seed.py", [seed_path, os.path.join(PDFS, "measurement.xlsx"), unique_id]),
        ("colourcluster.py", ["5","100","3", seed_path, os.path.join(PDFS,"color_clustered.png"), os.path.join(PDFS,"color1.xlsx"), os.path.join(PDFS,"color2.xlsx")]),
        ("morph_cluster.py", [seed_path, os.path.join(PDFS,"morph_clustered.png"), unique_id]),
        ("generatepdf.py", [UPLOAD, os.path.join(PDFS, f"report_{unique_id}.pdf"), unique_id])
    ]

    logs = {}
    for script, args in scripts:
        logs[script] = run_script(script, args)

    pdf_file = f"/pdfs/report_{unique_id}.pdf"

    # Send to Node middleware
    requests.post(f"{PRISMA_URL}/add-seed", json={"userId": userId, "logs": logs, "pdfPath": pdf_file})

    return jsonify({"status": "success", "pdf": pdf_file, "logs": logs})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
