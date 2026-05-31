import express from "express"
import portsRouter from "./routes/ports.routes.js";
import {errorHandler} from "./utils/apIError.js";
const app = express();
const PORT= 3000;


app.use(express.json());
app.get("/",(_req, res)=>{
    res.json({message:"Ports API running"});
});

app.use((req,_res,next)=>{
    console.log(`[${new Date().toISOString()}] ${req.method} ${req.url}`);
    next();
});
app.use("/ports",portsRouter);

app.use((_req, res) => {
    res.status(404).json({
        success: false,
        error: "Router not found"
    });
});

app.use(errorHandler);

app.listen(PORT,()=>{
    console.log(`Ports API running on http://localhost:${PORT}`);
});

