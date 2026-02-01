# OldBrother - Remote Screenshot Monitor

A client-server system for remotely monitoring Windows machines via periodic screenshots.

## Project Structure

- `client/`: Scripts to run on the remote machine (the machine being monitored).
- `server/`: Web service to run on the monitoring machine (where you view images).

## Prerequisites

- Python 3.7+
- Windows (for the client screenshot functionality)

## Installation

1. Clone the repository or copy the files.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Server (Monitoring Machine)

Start the web server:

```bash
python server/main.py
```

- Access the dashboard at `http://localhost:8000`.
- The server will listen on port 8000 by default.

### 2. Client (Remote Machine)

1. Navigate to the `client/` directory.
2. Configure `config.json` (optional, defaults provided):
   - `server_url`: URL of the server (e.g., `http://YOUR_SERVER_IP:8000/api/upload`).
   - `instance_id`: Unique name for this machine.
   - `interval_seconds`: Time between screenshots.
   - `crop_rect`: Region to capture (x, y, width, height). Set to `null` for full screen.
3. Run the screenshot script:

   ```bash
   python client/screenshot.py
   ```

## License

MIT
