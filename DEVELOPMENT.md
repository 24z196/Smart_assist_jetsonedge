# Development Guide

## Project Overview

This is a production-ready embedded AI assistive system consisting of:

1. **Jetson Nano Edge Device**: Captures sensor data and audio, processes triggers
2. **Laptop Server**: Runs AI models for object detection
3. **Communication**: HTTP REST API between edge and server

## Development Workflow

### 1. Local Testing (Without Hardware)

```bash
cd jetson_edge

# Edit settings
nano config/settings.py
# Set: SIMULATE_HARDWARE = True

# Run main
python main.py
```

### 2. Unit Testing Individual Components

```bash
# Test logger
python -c "from utils.logger import setup_logger; logger = setup_logger('test'); logger.info('Test')"

# Test camera (if available)
python -c "from camera.capture import CameraCapture; cam = CameraCapture(); print(cam.is_open())"

# Test state management
python -c "from control.state import SystemControl; sc = SystemControl(); print(sc.get_state())"

# Test distance filtering
python -c "from distance.tof_sensor import DistanceFilter; df = DistanceFilter(); print('Filter created')"

# Test fall detection
python -c "from sensor.fall_detection import FallDetector; print('Fall detector ready')"
```

### 3. Integration Testing

```bash
# Terminal 1: Start server
cd laptop_server
python server.py

# Terminal 2: Test client connection
cd jetson_edge
python -c "
from communication.client import EdgeClient
client = EdgeClient('127.0.0.1', 5000)
print('Server health:', client.check_server_health())
"
```

### 4. Hardware Integration Testing

After connecting I2C sensors:

```bash
# Verify I2C devices
i2cdetect -y 1

# Test ToF sensor
python -c "
from drivers.vl53l5cx import VL53L5CXSensor
sensor = VL53L5CXSensor()
sensor.start_ranging()
print(sensor.get_distance_grid())
"

# Test accelerometer
python -c "
from drivers.bmi323 import BMI323Accelerometer
accel = BMI323Accelerometer()
accel.initialize()
print(accel.read_acceleration())
"
```

## Code Structure Guidelines

### Module Organization

- **drivers/**: Hardware abstraction layer (no business logic)
- **audio/**: Audio I/O (STT, TTS)
- **camera/**: Image capture
- **distance/**: Distance processing and filtering
- **sensor/**: Sensor-based algorithms (fall detection)
- **communication/**: Network communication
- **control/**: System state and events
- **config/**: Configuration and constants
- **utils/**: Utility functions (logging, etc.)

### Adding New Features

1. **New Hardware**
   ```
   drivers/new_device/
   ├── __init__.py
   ├── new_device.py    (hardware wrapper)
   └── ...
   ```

2. **New Processing**
   ```
   new_module/
   ├── __init__.py
   └── processor.py     (business logic)
   ```

3. **New Audio Format**
   ```
   audio/new_format.py  (extends existing pattern)
   ```

### Code Quality Checklist

- [ ] Type hints on all functions
- [ ] Docstrings on all public methods
- [ ] Error handling with specific exceptions
- [ ] Logging at appropriate levels
- [ ] No hardcoded values (use config/settings.py)
- [ ] Comments on complex algorithms
- [ ] Hardware access abstracted in drivers/

## Testing Scenarios

### Scenario 1: Fall Detection

```python
# Simulate accelerometer data for fall
from sensor.fall_detection import FallDetector
from drivers.bmi323 import BMI323Accelerometer

detector = FallDetector(BMI323Accelerometer())

# Simulate free fall (0.1g)
detector.magnitude_buffer.append(0.1)
detector.in_free_fall = True

# Simulate impact (3.0g)
detector.magnitude_buffer.append(3.0)
print("Fall detected:", detector.update())
```

### Scenario 2: Distance Filtering

```python
from distance.tof_sensor import DistanceFilter

df = DistanceFilter(window_size=5)

# Add noisy measurements
measurements = [1.0, 1.2, 0.9, 1.1, 1.05]
for m in measurements:
    df.add_measurement(m)

# Median should be 1.05
print("Filtered:", df.get_filtered_distance())
```

### Scenario 3: Network Communication

```python
import numpy as np
from communication.client import EdgeClient

# Create dummy image
frame = np.zeros((640, 480, 3), dtype=np.uint8)

# Encode to JPEG
import cv2
success, buffer = cv2.imencode('.jpg', frame)
image_bytes = bytes(buffer)

# Send to server
client = EdgeClient('localhost', 5000)
result = client.send_image_for_detection(image_bytes)
print("Server response:", result)
```

## Performance Profiling

### CPU Profiling

```bash
# Profile main.py
python -m cProfile -s cumtime jetson_edge/main.py

# Using line_profiler
pip install line-profiler
kernprof -l -v jetson_edge/main.py
```

### Memory Profiling

```bash
# Memory usage
pip install memory-profiler
python -m memory_profiler jetson_edge/main.py

# Real-time monitoring
watch -n 1 'ps aux | grep main.py'
```

### Threading Analysis

```python
# Monitor threads
import threading
import time

while True:
    print(f"Active threads: {threading.active_count()}")
    for thread in threading.enumerate():
        print(f"  - {thread.name}: {thread.is_alive()}")
    time.sleep(1)
```

## Debugging Techniques

### Logger Output Control

```python
# In any module
from utils.logger import setup_logger
logger = setup_logger(__name__)

# Different log levels
logger.debug("Detailed info")
logger.info("General info")
logger.warning("Warning message")
logger.error("Error occurred")
```

### State Inspection

```python
from control.state import SystemControl

control = SystemControl()
print(f"Current state: {control.get_state()}")
print(f"Should shutdown: {control.should_shutdown()}")
print(f"Fall detected: {control._fall_detected_event.is_set()}")
```

### Network Debugging

```bash
# Monitor network traffic
tcpdump -i any -n port 5000

# Check port status
netstat -tlnp | grep 5000

# Test connectivity
nc -zv localhost 5000
```

## Deployment Checklist

Before production deployment:

- [ ] All hardware connected and tested
- [ ] I2C devices showing up in `i2cdetect -y 1`
- [ ] Network connectivity between edge and server
- [ ] Configuration updated with correct IP addresses
- [ ] Logs directory created and writable
- [ ] Virtual environments created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Firewall rules allowing port 5000
- [ ] Server started and health check passing
- [ ] Edge device started without errors
- [ ] Audio system configured and working
- [ ] Test trigger phrase detection
- [ ] Monitor logs for 24+ hours

## Common Development Tasks

### Add a New Configuration Option

1. Edit `config/settings.py`
```python
NEW_OPTION = "value"
```

2. Import where needed
```python
from config.settings import NEW_OPTION
```

### Add a New Logger

```python
from utils.logger import setup_logger

logger = setup_logger(__name__)
logger.info("Module initialized")
```

### Add a New Endpoint to Server

```python
# In laptop_server/server.py
@app.route('/new_endpoint', methods=['GET', 'POST'])
def new_endpoint():
    return jsonify({"status": "ok"}), 200
```

### Add a New Thread

```python
# In jetson_edge/main.py
self.thread_new = threading.Thread(
    target=self.thread_new_worker,
    daemon=True,
    name="NewThread"
)
self.thread_new.start()

def thread_new_worker(self):
    while not self.control.should_shutdown():
        # Do work
        time.sleep(0.1)
```

## Continuous Integration

### Manual Testing Script

```bash
#!/bin/bash
# test_all.sh

echo "Testing Jetson Edge..."
cd jetson_edge
python -m py_compile main.py
python -c "from main import EdgeSystem; print('Import OK')"

echo "Testing Server..."
cd ../laptop_server
python -m py_compile server.py
python -c "from server import app; print('Flask OK')"

echo "All tests passed!"
```

## Documentation Standards

Every file should have:

1. **Module docstring** (at top)
   ```python
   """
   Brief description of module
   
   Functions:
   - function_name(): What it does
   """
   ```

2. **Function docstring** (all public functions)
   ```python
   def function_name(param1: type, param2: type) -> return_type:
       """
       Brief description
       
       Args:
           param1: Description
           param2: Description
       
       Returns:
           Description of return value
       
       Raises:
           Exception: When exception occurs
       """
   ```

3. **Complex logic comments**
   ```python
   # Explain WHY, not WHAT
   # Good: Median filter reduces sensor noise
   # Bad: Sort the list
   ```

## Release Process

1. Update version in `config/settings.py`
2. Update CHANGELOG
3. Run all tests
4. Create Git tag
5. Archive project
6. Document breaking changes
7. Notify stakeholders

## Support & Resources

- **Jetson Nano**: https://developer.nvidia.com/embedded/jetson-nano
- **YOLOv8**: https://github.com/ultralytics/ultralytics
- **Whisper**: https://github.com/openai/whisper
- **Flask**: https://flask.palletsprojects.com/
- **BMI323**: https://www.bosch-sensortec.com/products/motion-sensors/accelerometers/bmi323/
- **VL53L5CX**: https://www.st.com/en/imaging-and-motion/vl53l5cx.html

---

**Happy developing! 🚀**
