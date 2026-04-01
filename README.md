<<<<<<< HEAD
# ⚡ SysPulse — Advanced Server Monitoring Dashboard

A real-time server monitoring dashboard built with Flask + WebSockets, featuring a sleek dark terminal UI.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Flask](https://img.shields.io/badge/Flask-SocketIO-green) ![Docker](https://img.shields.io/badge/Docker-ready-blue)

## ✨ Features

| Feature | Details |
|---|---|
| 🔴 **Live Updates** | WebSocket-powered — stats refresh every 2 seconds automatically |
| 🧠 **CPU Monitoring** | Overall usage, per-core breakdown, frequency, logical/physical count |
| 💾 **Memory** | RAM + Swap usage with GB breakdown |
| 💿 **Disk** | All mounted partitions with usage bars |
| 🌐 **Network** | Bytes sent/received, packet counts, interface IPs |
| 🔄 **Top Processes** | Live top 8 processes sorted by CPU usage |
| 🐳 **Docker** | Lists all containers with status via Docker SDK |
| ⚠️ **Alerts** | Automatic warnings when CPU >85%, Memory >90%, Disk >90% |
| 📊 **History Charts** | 30-point rolling line charts for CPU, Memory, Swap |

## 🚀 Quick Start

### Option 1: Run directly
```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

### Option 2: Docker Compose (recommended)
```bash
docker-compose up -d
# Open http://localhost:5000
```

### Option 3: Docker
```bash
docker build -t syspulse .
docker run -p 5000:5000 -v /var/run/docker.sock:/var/run/docker.sock syspulse
```

## ⚙️ Configuration

Edit the alert thresholds in `app.py`:
```python
ALERT_THRESHOLDS = {
    'cpu': 85,      # % CPU to trigger warning
    'memory': 90,   # % Memory to trigger critical
    'disk': 90      # % Disk to trigger critical
}
```

## 📡 API Endpoint

A REST endpoint is also available:
```
GET /api/stats  →  Returns full JSON snapshot of all metrics
```

## 🗂 Project Structure

```
syspulse/
├── app.py              # Flask + SocketIO backend
├── templates/
│   └── index.html      # Dashboard UI (single file, no build step)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🛠 Tech Stack

- **Backend**: Python 3.11, Flask, Flask-SocketIO, psutil, Docker SDK
- **Frontend**: Vanilla JS, Chart.js, Socket.IO client
- **Fonts**: JetBrains Mono + Syne
- **Transport**: WebSockets (eventlet)
=======
# Server-Monitoring-app
>>>>>>> 76ac907c7f0a6649b12fca30616e8e50679e0153
