print("Initializing Fed-X Backend...") 

import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
import subprocess
from pathlib import Path
import sys
import os
import json
import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import io
from architecture import get_model

# --- Configuration ---
METRICS_FILE = "fl_metrics.json"
MODEL_FILE = "global_model.pth"
SERVER_SCRIPT = "server.py"
CLIENT_A_SCRIPT = "Hospital_A/client_A.py"
CLIENT_B_SCRIPT = "Hospital_B/client_B.py"
DEVICE = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
DASHBOARD_PATH = Path(__file__).parent / "index.html" 

app = FastAPI(title="Fed-X API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

training_processes = []

@app.get("/")
def health_check():
    return {"status": "online", "system": "Fed-X Orchestrator"}

@app.get("/dashboard", include_in_schema=False)
async def dashboard_ui():
    """Serves the main dashboard HTML page."""
    if not DASHBOARD_PATH.exists():
        # Fallback to a simple HTML error if the file is missing
        return HTMLResponse(
            content="""
            <body style="background: #1f2937; color: white; padding: 2rem;">
                <h1>404 Not Found</h1>
                <p>The <code>index.html</code> dashboard file is missing. 
                Please ensure it is in the same directory as <code>app.py</code>.</p>
                <a href="/api/health" style="color: #60a5fa;">Check API Health</a>
            </body>
            """,
            status_code=404
        )
    # Correctly use FileResponse to serve the static HTML content
    return FileResponse(DASHBOARD_PATH, media_type="text/html")

@app.post("/train/start")
def start_training():
    global training_processes
    if training_processes:
        stop_training()
    
    if os.path.exists(METRICS_FILE):
        os.remove(METRICS_FILE)

    print("Launching Server Process...")
    p_server = subprocess.Popen([sys.executable, SERVER_SCRIPT])
    training_processes.append(p_server)
    
    print("Launching Client A...")
    p_a = subprocess.Popen([sys.executable, CLIENT_A_SCRIPT])
    training_processes.append(p_a)
    
    print("Launching Client B...")
    p_b = subprocess.Popen([sys.executable, CLIENT_B_SCRIPT])
    training_processes.append(p_b)
    
    return {"message": "Federated Protocol Initialized", "pid_server": p_server.pid}

@app.post("/train/stop")
def stop_training():
    global training_processes
    for p in training_processes:
        p.terminate()
    training_processes = []
    return {"message": "Protocol Terminated"}

@app.get("/metrics")
def get_metrics():
    if not os.path.exists(METRICS_FILE):
        return []
    try:
        if os.path.getsize(METRICS_FILE) == 0:
            return []
        with open(METRICS_FILE, 'r') as f:
            data = json.load(f)
        return data
    except Exception:
        return []

@app.post("/predict")
async def predict_image(file: UploadFile = File(...)):
    if not os.path.exists(MODEL_FILE):
        raise HTTPException(status_code=400, detail="Model not trained yet.")

    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    
    transform = transforms.Compose([
        transforms.Grayscale(num_output_channels=1),
        transforms.Resize((28, 28)),
        transforms.ToTensor()
    ])
    
    img_t = transform(image).unsqueeze(0).to(DEVICE)
    
    model = get_model().to(DEVICE)
    try:
        model.load_state_dict(torch.load(MODEL_FILE, map_location=DEVICE))
    except:
        model.load_state_dict(torch.load(MODEL_FILE, map_location=torch.device('cpu')))
        
    model.eval()
    
    with torch.no_grad():
        outputs = model(img_t)
        probs = F.softmax(outputs, dim=1)
        
    normal_prob = probs[0][0].item()
    pneumonia_prob = probs[0][1].item()
    
    prediction = "PNEUMONIA" if pneumonia_prob > normal_prob else "NORMAL"
    confidence = max(normal_prob, pneumonia_prob)
    
    return {
        "diagnosis": prediction,
        "confidence": confidence,
        "probabilities": {
            "Normal": normal_prob,
            "Pneumonia": pneumonia_prob
        }
    }

