import os
import time
from datetime import datetime
from typing import List
from fastapi import FastAPI, File, UploadFile, Form, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic: clear all instances
    print("Server starting up. Clearing all instance data...")
    try:
        if UPLOAD_DIR.exists():
            for item in UPLOAD_DIR.iterdir():
                if item.is_dir():
                    import shutil
                    shutil.rmtree(item)
            print("All instances cleared.")
    except Exception as e:
        print(f"Failed to clear instances on startup: {e}")
    yield
    # Shutdown logic

app = FastAPI(lifespan=lifespan)

# Configuration
UPLOAD_DIR = Path("server/static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="server/static"), name="static")

# Templates
templates = Jinja2Templates(directory="server/templates")

@app.post("/api/upload")
async def upload_image(
    instance_id: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Receive image upload with instance_id.
    Saves the image to server/static/uploads/{instance_id}/{timestamp}.png
    Only keeps the latest image for each instance.
    """
    if not instance_id:
        raise HTTPException(status_code=400, detail="instance_id is required")

    instance_dir = UPLOAD_DIR / instance_id
    instance_dir.mkdir(parents=True, exist_ok=True)

    # Clean up old images
    try:
        for f in instance_dir.glob("*.png"):
            f.unlink()
    except Exception as e:
        print(f"Error cleaning up old images: {e}")

    timestamp = int(time.time())
    filename = f"{timestamp}.png"
    file_path = instance_dir / filename

    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    return {
        "status": "success",
        "instance_id": instance_id,
        "filename": filename,
        "timestamp": timestamp
    }

@app.post("/api/clear")
async def clear_all_instances():
    """
    Clear all instance folders in server/static/uploads.
    """
    try:
        if UPLOAD_DIR.exists():
            for item in UPLOAD_DIR.iterdir():
                if item.is_dir():
                    import shutil
                    shutil.rmtree(item)
        return {"status": "success", "message": "All instances cleared"}
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"Failed to clear instances: {str(e)}")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """
    Home page. Could list available instances or just be a landing page.
    """
    # Get list of instances
    instances = []
    if UPLOAD_DIR.exists():
        instances = [d.name for d in UPLOAD_DIR.iterdir() if d.is_dir()]
    
    return templates.TemplateResponse("index.html", {"request": request, "instances": instances})

@app.get("/view/{instance_id}", response_class=HTMLResponse)
async def view_instance(request: Request, instance_id: str):
    """
    View images for a specific instance.
    """
    instance_dir = UPLOAD_DIR / instance_id
    if not instance_dir.exists():
         return templates.TemplateResponse("view.html", {
            "request": request, 
            "instance_id": instance_id, 
            "latest_image": None,
            "error": "Instance ID not found"
        })

    # Get the latest image
    latest_image = None
    try:
        files = sorted(instance_dir.glob("*.png"), key=lambda f: f.name, reverse=True)
        if files:
            f = files[0]
            # Convert timestamp to readable format
            ts = int(f.stem)
            dt_object = datetime.fromtimestamp(ts)
            formatted_time = dt_object.strftime("%Y-%m-%d %H:%M:%S")
            
            latest_image = {
                "url": f"/static/uploads/{instance_id}/{f.name}",
                "name": f.name,
                "timestamp": formatted_time
            }
    except Exception as e:
        pass # Handle error gracefully

    return templates.TemplateResponse("view.html", {
        "request": request, 
        "instance_id": instance_id, 
        "latest_image": latest_image
    })

if __name__ == "__main__":
    import uvicorn
    # Use 0.0.0.0 to listen on all network interfaces, allowing access from other machines
    uvicorn.run(app, host="0.0.0.0", port=7654)
