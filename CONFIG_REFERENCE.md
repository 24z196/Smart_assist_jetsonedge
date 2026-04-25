"""
Configuration Examples and Reference
Copy and modify as needed for your deployment
"""

# ============================================================================
# JETSON NANO EDGE DEVICE CONFIGURATION
# ============================================================================

# For Jetson Nano with I2C sensors on bus 1
JETSON_NANO_CONFIG = {
    # Hardware I2C addresses
    "vl53l5cx": {
        "i2c_address": 0x29,
        "i2c_bus": 1,
        "ranging_mode": "SHORT",  # or "LONG"
    },
    "bmi323": {
        "i2c_address": 0x69,  # Can also be 0x68
        "i2c_bus": 1,
    },
    
    # Camera settings
    "camera": {
        "device_id": 0,  # /dev/video0
        "resolution": (640, 480),
        "fps": 30,
        "frame_skip": 2,
    },
    
    # Audio settings
    "audio": {
        "whisper_model": "base",  # tiny, base, small
        "whisper_device": "cuda",  # Use GPU
        "trigger_phrase": "help",
        "tts_voice": "en-US-AriaNeural",
    },
    
    # Processing thresholds
    "fall_detection": {
        "free_fall_threshold": 0.4,  # g units
        "impact_threshold": 2.5,     # g units
        "window_size": 10,           # samples
    },
    
    # Server connection
    "server": {
        "host": "192.168.1.100",  # Change to your laptop IP
        "port": 5000,
        "timeout": 10,
        "detect_endpoint": "/detect",
    },
    
    # Simulation mode
    "simulation": False,  # Set True for testing without hardware
}

# ============================================================================
# LAPTOP SERVER CONFIGURATION
# ============================================================================

LAPTOP_SERVER_CONFIG = {
    # Server settings
    "server": {
        "host": "0.0.0.0",  # Listen on all interfaces
        "port": 5000,
        "debug": False,
        "threaded": True,
        "max_file_size": 16 * 1024 * 1024,  # 16MB
    },
    
    # YOLO detection settings
    "detection": {
        "model": "yolov8n.pt",  # nano for speed
        "device": "cuda",       # or "cpu"
        "confidence": 0.5,      # Confidence threshold
    },
    
    # AI tutor (placeholder)
    "tutor": {
        "enabled": False,  # Set True when implemented
        "api_key": "YOUR_API_KEY",
        "api_endpoint": "https://api.example.com",
    },
}

# ============================================================================
# NETWORK SETUP EXAMPLES
# ============================================================================

# Find Jetson Nano IP (on Jetson terminal)
JETSON_FIND_IP = """
hostname -I
# Example output: 192.168.1.50

# Or using hostname
nslookup jetson-nano.local
"""

# Find Laptop IP (on Laptop terminal)
LAPTOP_FIND_IP = """
# Windows
ipconfig

# Linux/Mac
ifconfig | grep "inet "

# Or using hostname
hostname -I  (Linux)
hostname -f  (Mac/Windows with WSL)
"""

# ============================================================================
# OPTIMIZATION PROFILES
# ============================================================================

# For devices with limited resources (1GB RAM Jetson)
LOW_RESOURCE_PROFILE = {
    "camera": {
        "resolution": (320, 240),
        "fps": 15,
        "frame_skip": 5,
    },
    "audio": {
        "whisper_model": "tiny",
    },
    "processing": {
        "fall_detection_poll": 0.1,  # 100ms instead of 50ms
        "distance_filter_window": 3,  # Smaller filter
    },
}

# For high-performance deployments
HIGH_PERFORMANCE_PROFILE = {
    "camera": {
        "resolution": (1280, 720),
        "fps": 60,
        "frame_skip": 1,
    },
    "audio": {
        "whisper_model": "small",
    },
    "detection": {
        "model": "yolov8s.pt",  # small model for better accuracy
        "device": "cuda",
    },
    "processing": {
        "fall_detection_poll": 0.02,  # 20ms
        "distance_filter_window": 10,  # Larger filter
    },
}

# ============================================================================
# DEPLOYMENT CONFIGURATIONS
# ============================================================================

# Production Jetson Setup
PRODUCTION_JETSON = """
# settings.py
DEBUG_MODE = False
SIMULATE_HARDWARE = False
SERVER_HOST = "192.168.1.100"  # Set to your laptop IP
WHISPER_MODEL = "base"
FALL_DETECTION_POLL_INTERVAL = 0.05
LOG_LEVEL = "INFO"
"""

# Production Server Setup
PRODUCTION_SERVER = """
# server.py
app.run(
    host='192.168.1.100',  # Bind to specific IP
    port=5000,
    debug=False,
    threaded=True,
    use_reloader=False
)
"""

# Development/Testing Setup
DEVELOPMENT_SETUP = """
# settings.py
DEBUG_MODE = True
SIMULATE_HARDWARE = True  # No hardware needed
SERVER_HOST = "127.0.0.1"  # Localhost
WHISPER_MODEL = "tiny"  # Faster
LOG_LEVEL = "DEBUG"
"""

# ============================================================================
# I2C SENSOR CONFIGURATION
# ============================================================================

I2C_SETUP_GUIDE = """
# Check available I2C buses
i2cdetect -l

# Scan I2C bus 1 for devices
i2cdetect -y 1

# Expected output (if sensors connected):
# 0x29: VL53L5CX ToF sensor
# 0x69: BMI323 accelerometer

# If devices not found:
# 1. Check physical I2C connections
# 2. Verify pull-up resistors on SDA/SCL
# 3. Check device I2C addresses (may be configurable)
# 4. Try higher clock speed: i2cset -y 1 0x29 ...
"""

# ============================================================================
# FIREWALL CONFIGURATION
# ============================================================================

FIREWALL_SETUP = """
# Allow port 5000 for Flask server

# Linux (UFW)
sudo ufw allow 5000/tcp
sudo ufw status

# Linux (iptables)
sudo iptables -A INPUT -p tcp --dport 5000 -j ACCEPT

# Windows Firewall
netsh advfirewall firewall add rule name="Flask 5000" dir=in action=allow protocol=tcp localport=5000

# macOS (pfctl)
sudo pfctl -e
echo "pass in proto tcp from any to any port 5000" | sudo pfctl -f -
"""

# ============================================================================
# SYSTEMD SERVICE SETUP (Production Auto-Start)
# ============================================================================

JETSON_SERVICE = """
# /etc/systemd/system/jetson-assistive.service
[Unit]
Description=Smart Assistive System - Jetson Nano Edge
After=network.target

[Service]
Type=simple
User=jetson
WorkingDirectory=/home/jetson/smart_assist_system/jetson_edge
ExecStart=/home/jetson/smart_assist_system/jetson_edge/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""

SERVER_SERVICE = """
# /etc/systemd/system/assistive-server.service
[Unit]
Description=Smart Assistive System - Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/path/to/smart_assist_system/laptop_server
ExecStart=/path/to/smart_assist_system/laptop_server/venv/bin/python server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""

SERVICE_MANAGEMENT = """
# Enable and start service
sudo systemctl enable jetson-assistive.service
sudo systemctl start jetson-assistive.service

# Check status
sudo systemctl status jetson-assistive.service

# View logs
sudo journalctl -u jetson-assistive.service -f

# Stop service
sudo systemctl stop jetson-assistive.service
"""

# ============================================================================
# ENVIRONMENT VARIABLES (Optional .env file)
# ============================================================================

SAMPLE_ENV_FILE = """
# .env (place in jetson_edge/ or laptop_server/)

# Jetson Configuration
JETSON_I2C_BUS=1
VL53L5CX_ADDRESS=0x29
BMI323_ADDRESS=0x69

# Server Configuration
SERVER_HOST=192.168.1.100
SERVER_PORT=5000
SERVER_TIMEOUT=10

# Audio Configuration
WHISPER_MODEL=base
TRIGGER_PHRASE=help

# Simulation Mode
SIMULATE_HARDWARE=False

# Logging
LOG_LEVEL=INFO
DEBUG_MODE=False
"""

# ============================================================================
# Docker Configuration (Future)
# ============================================================================

DOCKERFILE_JETSON = """
# Dockerfile.jetson
FROM nvcr.io/nvidia/l4t-base:r32.6.1

RUN apt-get update && apt-get install -y \\
    python3-pip \\
    python3-dev \\
    libffi-dev \\
    libssl-dev

WORKDIR /app
COPY jetson_edge/ .
RUN pip install --upgrade pip && \\
    pip install -r requirements.txt

ENTRYPOINT ["python3", "main.py"]
"""

DOCKERFILE_SERVER = """
# Dockerfile.server
FROM python:3.10-slim

RUN apt-get update && apt-get install -y \\
    libsm6 libxext6 libxrender-dev

WORKDIR /app
COPY laptop_server/ .
RUN pip install --upgrade pip && \\
    pip install -r requirements.txt

EXPOSE 5000
ENTRYPOINT ["python", "server.py"]
"""

# Docker Compose
DOCKER_COMPOSE = """
version: '3.8'

services:
  jetson-edge:
    build:
      context: .
      dockerfile: Dockerfile.jetson
    container_name: jetson-assistive-edge
    environment:
      SERVER_HOST: server
      SERVER_PORT: 5000
    devices:
      - /dev/video0:/dev/video0  # Camera
      - /dev/i2c-1:/dev/i2c-1    # I2C sensors
    depends_on:
      - server

  server:
    build:
      context: .
      dockerfile: Dockerfile.server
    container_name: assistive-server
    ports:
      - "5000:5000"
    environment:
      FLASK_ENV: production
"""

print(__doc__)
