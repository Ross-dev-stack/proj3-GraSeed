import express from "express";
import cors from "cors";
import calibrations from "./routes/calibrations";
import seedProcesses from "./routes/seedProcesses";

const app = express();
app.use(cors());
app.use(express.json());

app.use("/api/calibrations", calibrations);
app.use("/api/seedProcesses", seedProcesses);

app.listen(3001, () => console.log("Node API running on port 3001"));
