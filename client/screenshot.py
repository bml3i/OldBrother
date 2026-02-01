import time
import json
import requests
import io
from pathlib import Path
from PIL import ImageGrab
import sys

# Load config
CONFIG_PATH = Path(__file__).parent / "config.json"

def load_config():
    if not CONFIG_PATH.exists():
        print(f"Config file not found at {CONFIG_PATH}, using defaults.")
        return {
            "server_url": "http://localhost:8000/api/upload",
            "instance_id": "default-instance",
            "interval_seconds": 300,
            "crop_rect": None
        }
    
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

def capture_and_upload():
    config = load_config()
    server_url = config.get("server_url")
    instance_id = config.get("instance_id")
    crop_rect = config.get("crop_rect") # {"x": 0, "y": 0, "width": 100, "height": 100} or None
    
    print(f"Capturing for instance: {instance_id}")
    
    try:
        # Capture screenshot
        if crop_rect:
            bbox = (
                crop_rect["x"], 
                crop_rect["y"], 
                crop_rect["x"] + crop_rect["width"], 
                crop_rect["y"] + crop_rect["height"]
            )
            print(f"Capturing region: {bbox}")
            img = ImageGrab.grab(bbox=bbox)
        else:
            print("Capturing full screen")
            img = ImageGrab.grab()
        
        # Save to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        # Upload
        files = {'file': ('screenshot.png', img_byte_arr, 'image/png')}
        data = {'instance_id': instance_id}
        
        print(f"Uploading to {server_url}...")
        response = requests.post(server_url, files=files, data=data)
        
        if response.status_code == 200:
            print("Upload successful:", response.json())
        else:
            print(f"Upload failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Error during capture/upload: {e}")

def main():
    print("Starting capture job...")
    while True:
        config = load_config()
        interval = config.get("interval_seconds", 300)
        
        capture_and_upload()
        
        print(f"Sleeping for {interval} seconds...")
        time.sleep(interval)

if __name__ == "__main__":
    main()
