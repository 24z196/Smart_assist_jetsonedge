# Deployment & Getting Started Checklist

## 📋 Pre-Deployment Checklist

### Hardware Prerequisites
- [ ] **Jetson Nano** (4GB recommended, Ubuntu 18.04+)
- [ ] **Laptop/Server** (Windows, macOS, or Linux)
- [ ] **Network connection** between devices
- [ ] **USB Camera** (connected to Jetson)
- [ ] **BMI323 Accelerometer** (I2C connected to Jetson)
- [ ] **VL53L5CX ToF Sensor** (I2C connected to Jetson)
- [ ] **Microphone** (optional, for real-time voice input)
- [ ] **Speaker** (optional, for audio output)

### Software Prerequisites
- [ ] Python 3.7+ on Jetson Nano
- [ ] Python 3.8+ on Laptop
- [ ] `pip` and `venv` available
- [ ] Internet connection (for initial model downloads)
- [ ] Git (for version control)
- [ ] 8GB+ free disk space on Jetson
- [ ] 10GB+ free disk space on Laptop

### Network Setup
- [ ] Find Jetson Nano IP: `hostname -I`
- [ ] Find Laptop IP
- [ ] Verify ping connectivity: `ping <device_ip>`
- [ ] Firewall rule for port 5000 (if needed)

---

## 🚀 Step-by-Step Installation

### Phase 1: Setup Jetson Nano (Edge Device)

#### Step 1a: Clone/Copy Project
```bash
# Option 1: Copy from USB
cp -r /media/usb/smart_assist_system ~

# Option 2: Clone from Git (if you upload to GitHub)
git clone https://github.com/yourusername/smart_assist_system.git
cd smart_assist_system/jetson_edge
```

#### Step 1b: Verify Python
```bash
python3 --version
# Expected: Python 3.7 or higher

which python3
# Should show: /usr/bin/python3
```

#### Step 1c: Create Virtual Environment
```bash
cd jetson_edge
python3 -m venv venv
source venv/bin/activate
# Prompt should show: (venv) $
```

#### Step 1d: Upgrade Pip
```bash
pip install --upgrade pip
pip --version
# Should be recent version (20.0+)
```

#### Step 1e: Install Dependencies
```bash
# This may take 5-10 minutes on first run
pip install -r requirements.txt

# Verify major packages installed
python -c "import cv2; print('OpenCV OK')"
python -c "import numpy; print('NumPy OK')"
python -c "import requests; print('Requests OK')"
```

#### Step 1f: Configure for Your Network
```bash
# Edit configuration
nano config/settings.py

# Find and update:
SERVER_HOST = "192.168.X.XXX"  # Your laptop IP

# Save: Ctrl+O, Enter, Ctrl+X
```

#### Step 1g: Test Jetson Setup
```bash
# Test imports
python3 -c "from main import EdgeSystem; print('✓ Main imports OK')"

# Try running (will wait for server)
# python3 main.py  # Press Ctrl+C to stop
```

### Phase 2: Setup Laptop Server

#### Step 2a: Copy Project to Laptop
```bash
# Copy smart_assist_system to your laptop
# Recommended location: ~/smart_assist_system
cd ~/smart_assist_system/laptop_server
```

#### Step 2b: Verify Python
```bash
python --version
# Expected: Python 3.8 or higher

which python
```

#### Step 2c: Create Virtual Environment
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate
```

#### Step 2d: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt

# Note: First YOLO run will download model (~35MB)
# Note: First detection run may take 30+ seconds while warming up GPU
```

#### Step 2e: Test Server Setup
```bash
# Test imports
python -c "from server import app; print('✓ Flask imports OK')"

# Test YOLO (this will download model)
python -c "from detection.yolo_detect import YOLODetector; print('✓ YOLO OK')"
```

### Phase 3: Verify Hardware (Optional but Recommended)

#### Step 3a: Check I2C Devices (Jetson)
```bash
# Install tools if needed
sudo apt-get install -y i2c-tools

# Scan I2C bus 1
i2cdetect -y 1

# You should see:
# 0x29: VL53L5CX ToF sensor
# 0x69: BMI323 accelerometer
# (Address may vary - check with sensor datasheet)
```

#### Step 3b: Check Camera
```bash
# List video devices
ls -la /dev/video*

# Should show: /dev/video0 or similar

# Test with OpenCV
python3 << 'EOF'
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("✓ Camera OK")
    cap.release()
else:
    print("✗ Camera failed")
EOF
```

#### Step 3c: Check Audio (Optional)
```bash
# List audio devices
arecord -l

# Test audio playback
speaker-test -t sine -f 1000 -l 1
```

---

## ✅ Pre-Start Verification

Complete these before starting the system:

### On Jetson Nano
```bash
# 1. Virtual environment active
# Verify: (venv) appears in prompt

# 2. Configuration updated
grep "SERVER_HOST" config/settings.py

# 3. Dependencies installed
pip list | grep -E "opencv|numpy|requests"

# 4. Test file readable
cat config/settings.py | head -5
```

### On Laptop
```bash
# 1. Virtual environment active
# Verify: (venv) appears in prompt

# 2. Dependencies installed
pip list | grep -E "Flask|ultralytics|torch"

# 3. Port 5000 available
netstat -tuln | grep 5000
# Should show: nothing (port is available)
```

---

## 🎬 Running the System

### Terminal 1: Start Server (Laptop)

```bash
cd ~/smart_assist_system/laptop_server

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows

# Start server
python server.py
```

**Expected output**:
```
INFO - Starting Smart Assistive System Server
INFO - Initializing detection models...
INFO - Loading YOLOv8 model: yolov8n.pt (this may take a moment)...
INFO - YOLOv8 model loaded successfully
INFO - AI tutor initialized
INFO - Starting Flask server on 0.0.0.0:5000
```

**✓ Server is ready** when you see: `WARNING in app.flaskapp - This is a development server. Do not use it in production directly.`

### Terminal 2: Test Server Health (Before Starting Edge)

```bash
# In a new terminal on laptop
curl http://localhost:5000/health

# Expected response:
# {"status": "healthy", "yolo_loaded": true, "tutor_initialized": true}
```

### Terminal 3: Start Jetson Edge Device

```bash
cd ~/smart_assist_system/jetson_edge

# Activate virtual environment
source venv/bin/activate

# Start edge device
python main.py
```

**Expected output**:
```
INFO - Initializing Smart Assistive System (Jetson Nano)
INFO - Edge system initialized successfully
INFO - All hardware initialized successfully
INFO - All worker threads started
INFO - System running. Press Ctrl+C to exit.
```

### Terminal 4: Monitor Logs (Optional)

```bash
# In another Jetson terminal
tail -f logs/smart_assist.log

# You should see ongoing logs:
# INFO - Fall detection thread started
# INFO - Voice listener thread started
# INFO - Main processing thread started
```

---

## 🧪 Quick Functional Test

### Test 1: Server Connectivity

```bash
# From Jetson, test server connection
ping <laptop_ip>

# Should see successful pings
```

### Test 2: Object Detection

```bash
# From laptop, test detection with sample image
curl -X POST -F "image=@/path/to/test_image.jpg" http://localhost:5000/detect

# Response should be:
# {"label": "<object_name>", "confidence": <0-1>}
```

### Test 3: Voice Trigger (Simulated)

```bash
# Create a test audio file with "help" spoken
# Place at: jetson_edge/audio/input.wav

# System should:
# 1. Detect "help"
# 2. Capture image
# 3. Send to server
# 4. Receive label
# 5. Speak response

# Watch logs:
tail -f jetson_edge/logs/smart_assist.log
```

### Test 4: Fall Detection

```bash
# The system continuously monitors for falls
# System should log:
# WARNING - FALL EVENT DETECTED

# Check logs:
tail -f jetson_edge/logs/smart_assist.log | grep "FALL"
```

---

## 🛑 Stopping the System

### Clean Shutdown

```bash
# In each terminal running a component, press:
Ctrl+C

# Expected output:
# INFO - Keyboard interrupt received
# INFO - Shutting down system...
# INFO - All worker threads stopped
# INFO - System shutdown complete
```

### Force Stop (If Needed)

```bash
# Find Python processes
ps aux | grep python

# Kill specific process
kill -9 <PID>

# Or kill all Python processes for project
pkill -f main.py
pkill -f server.py
```

---

## 📊 Monitoring & Troubleshooting

### Check Logs

```bash
# View live logs on Jetson
tail -f ~/smart_assist_system/jetson_edge/logs/smart_assist.log

# View last 100 lines
tail -n 100 ~/smart_assist_system/jetson_edge/logs/smart_assist.log

# Search for errors
grep ERROR ~/smart_assist_system/jetson_edge/logs/smart_assist.log
```

### Monitor System Resources

```bash
# On Jetson, monitor CPU/Memory
top -n 1

# Kill heavy processes if needed
killall -9 python3
```

### Test Individual Components

```bash
# Test fall detection
cd jetson_edge
python3 << 'EOF'
from sensor.fall_detection import FallDetector
from drivers.bmi323 import BMI323Accelerometer
detector = FallDetector(BMI323Accelerometer())
print("✓ Fall detector initialized")
EOF

# Test distance processing
python3 << 'EOF'
from distance.tof_sensor import DistanceFilter
df = DistanceFilter()
for i in range(5):
    df.add_measurement(1.0 + i*0.1)
print(f"✓ Distance filter: {df.get_filtered_distance():.2f}m")
EOF

# Test speech-to-text
python3 << 'EOF'
from audio.stt_whisper import WhisperSTT
stt = WhisperSTT()
print("✓ Whisper STT initialized")
EOF
```

---

## 📝 Configuration Quick Reference

### Change Trigger Phrase

```bash
# jetson_edge/config/settings.py
TRIGGER_PHRASE = "hello"  # Change from "help"
```

### Change Server Address

```bash
# jetson_edge/config/settings.py
SERVER_HOST = "192.168.1.100"  # Your laptop IP
SERVER_PORT = 5000
```

### Change Audio Model

```bash
# jetson_edge/config/settings.py
WHISPER_MODEL = "tiny"    # Faster
WHISPER_MODEL = "base"    # Balanced (default)
WHISPER_MODEL = "small"   # Better accuracy
```

### Enable Simulation Mode (No Hardware)

```bash
# jetson_edge/config/settings.py
SIMULATE_HARDWARE = True

# Now you can run without actual sensors
```

---

## 🚨 Common Issues & Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| Connection refused | Check server is running: `curl http://localhost:5000/health` |
| Camera not found | Check: `ls -la /dev/video*` |
| I2C not found | Run: `i2cdetect -y 1` |
| Memory error | Reduce image size or use `SIMULATE_HARDWARE = True` |
| Slow Whisper | Change to tiny model: `WHISPER_MODEL = "tiny"` |
| Port 5000 in use | Kill other process: `lsof -i :5000` then `kill -9 <PID>` |
| ModuleNotFoundError | Activate virtual environment: `source venv/bin/activate` |
| Import errors | Reinstall: `pip install --force-reinstall -r requirements.txt` |

---

## 📞 Support & Documentation

- **Full Documentation**: See [README.md](./README.md)
- **Quick Start**: See [QUICKSTART.md](./QUICKSTART.md)
- **Development Guide**: See [DEVELOPMENT.md](./DEVELOPMENT.md)
- **API Testing**: See [API_TESTING.md](./API_TESTING.md)
- **Configuration**: See [CONFIG_REFERENCE.md](./CONFIG_REFERENCE.md)

---

## ✨ Success Indicators

### System is working correctly when:

✅ Server shows: "Starting Flask server on 0.0.0.0:5000"  
✅ Edge device shows: "System running. Press Ctrl+C to exit."  
✅ `curl http://localhost:5000/health` returns 200 OK  
✅ `curl http://server:5000/status` returns device info  
✅ Logs appear in `jetson_edge/logs/smart_assist.log`  
✅ Speaking "help" triggers object detection  
✅ System speaks detected object and distance  

---

## 🎉 You're Ready!

Once all checks pass, your Smart Assistive System is ready for:
- ✅ Demonstration
- ✅ Testing
- ✅ Development
- ✅ Deployment
- ✅ Further customization

**Next Steps**:
1. Customize configuration for your use case
2. Integrate actual hardware (if not using simulation)
3. Add custom processing logic
4. Deploy to production environment

---

**Last Updated**: April 25, 2026  
**Version**: 1.0 - Production Ready  

🚀 **Happy deploying!**
