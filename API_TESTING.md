# API Testing Guide

## Overview

This guide provides practical examples for testing both the Jetson Edge client and Laptop Server.

## Server API Endpoints

### 1. Health Check

**Purpose**: Verify server is running and models are loaded

```bash
curl http://localhost:5000/health
```

**Response**:
```json
{
  "status": "healthy",
  "yolo_loaded": true,
  "tutor_initialized": true
}
```

**Python**:
```python
import requests

response = requests.get('http://localhost:5000/health')
print(response.json())
```

### 2. Server Status

**Purpose**: Get server information

```bash
curl http://localhost:5000/status
```

**Response**:
```json
{
  "server": "online",
  "detection_model": "yolov8n",
  "device": "cuda",
  "ai_tutor": "placeholder"
}
```

### 3. Object Detection (Primary Endpoint)

**Purpose**: Send image for detection

```bash
# Using curl with image file
curl -X POST -F "image=@test_image.jpg" http://localhost:5000/detect
```

**Response**:
```json
{
  "label": "chair",
  "confidence": 0.95
}
```

**Python - Simple**:
```python
import requests

with open('test_image.jpg', 'rb') as f:
    files = {'image': f}
    response = requests.post('http://localhost:5000/detect', files=files)
    print(response.json())
```

**Python - With Error Handling**:
```python
import requests
import json

def detect_object(image_path, server_url='http://localhost:5000'):
    """
    Send image to server for object detection
    
    Args:
        image_path: Path to image file
        server_url: Server base URL
    
    Returns:
        Detection result or None
    """
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(
                f'{server_url}/detect',
                files=files,
                timeout=10
            )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Server error: {response.status_code}")
            return None
    
    except requests.exceptions.Timeout:
        print("Request timeout")
        return None
    except requests.exceptions.ConnectionError:
        print("Failed to connect to server")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

# Usage
result = detect_object('frame.jpg')
if result:
    print(f"Detected: {result['label']} (confidence: {result['confidence']})")
```

**Using httpx (async)**:
```python
import asyncio
import httpx

async def detect_async(image_path):
    async with httpx.AsyncClient() as client:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = await client.post(
                'http://localhost:5000/detect',
                files=files,
                timeout=10.0
            )
        return response.json()

# Usage
result = asyncio.run(detect_async('frame.jpg'))
print(result)
```

## Client Testing (Jetson Edge)

### 1. Test Communication Client

```python
from communication.client import EdgeClient

# Create client
client = EdgeClient(host='localhost', port=5000)

# Check server health
is_healthy = client.check_server_health()
print(f"Server healthy: {is_healthy}")

# Get server status
status = client.get_server_status()
print(f"Status: {status}")
```

### 2. Test State Management

```python
from control.state import SystemControl, SystemState

# Create control
control = SystemControl()

# Check initial state
print(f"Initial state: {control.get_state()}")

# Change state
control.set_state(SystemState.PROCESSING)
print(f"New state: {control.get_state()}")

# Test fall detection signal
control.signal_fall_detected()
print(f"Fall detected? {control.wait_fall_detected(timeout=1)}")

# Clear and check
control.clear_fall_detected()
print(f"Fall detected after clear? {control.wait_fall_detected(timeout=0.1)}")
```

### 3. Test Fall Detection

```python
from sensor.fall_detection import FallDetector
from drivers.bmi323 import BMI323Accelerometer

# Create detector with mock accelerometer
accel = BMI323Accelerometer()
detector = FallDetector(accel)

# Simulate magnitude readings
# Scenario: free fall followed by impact
test_sequence = [
    0.9,    # Normal gravity
    0.8,    # Normal gravity
    0.3,    # FREE FALL (< 0.4)
    0.2,    # FREE FALL
    0.1,    # FREE FALL
    3.5,    # IMPACT (> 2.5) - FALL DETECTED
]

for i, magnitude in enumerate(test_sequence):
    # Mock the accelerometer reading
    accel._last_acceleration = (magnitude/1.7, magnitude/1.7, magnitude/1.7)
    
    fall_detected = detector.update()
    print(f"Step {i+1}: magnitude={magnitude:.1f}, fall_detected={fall_detected}")
```

### 4. Test Distance Filtering

```python
from distance.tof_sensor import DistanceFilter
import random

# Create filter
filter = DistanceFilter(window_size=5)

# Simulate noisy distance readings
print("Adding noisy measurements:")
noisy_readings = [
    1.0, 1.05, 0.98, 1.1, 0.95,  # Window 1
    1.2, 1.15, 1.05, 1.1, 1.08,  # Window 2
]

for reading in noisy_readings:
    filter.add_measurement(reading)
    filtered = filter.get_filtered_distance()
    buffer_len = len(filter.distance_buffer)
    print(f"Raw: {reading:.2f}m, Filtered: {filtered:.2f}m, Buffer: {buffer_len}")
```

### 5. Test Audio Components

**Whisper STT**:
```python
from audio.stt_whisper import WhisperSTT

stt = WhisperSTT(model="tiny")  # Use tiny for testing

# Load model
if stt.load_model():
    # Test transcription
    text = stt.transcribe_file("audio/sample.wav")
    print(f"Transcribed: {text}")
    
    # Test trigger detection
    if text:
        is_trigger = stt.detect_trigger_phrase(text, "help")
        print(f"Contains trigger: {is_trigger}")
else:
    print("Failed to load model")
```

**Edge TTS**:
```python
from audio.tts_edge import EdgeTTS

tts = EdgeTTS(voice="en-US-AriaNeural", rate=1.0)

# Synthesize message
text = "Welcome to the assistive system"
audio_path = tts.synthesize(text)

if audio_path:
    print(f"Audio saved: {audio_path}")
    # Play audio (requires audio system setup)
    tts.play_audio(audio_path)
else:
    print("Synthesis failed")
```

## Batch Testing

### Test All Endpoints

```bash
#!/bin/bash
# test_api.sh

SERVER="http://localhost:5000"

echo "=== Testing Smart Assistive System API ==="
echo

# Test 1: Health check
echo "1. Health Check"
curl -s "$SERVER/health" | python -m json.tool
echo

# Test 2: Status
echo "2. Server Status"
curl -s "$SERVER/status" | python -m json.tool
echo

# Test 3: Detection with sample image
echo "3. Object Detection"
if [ -f "test_image.jpg" ]; then
    curl -s -X POST -F "image=@test_image.jpg" "$SERVER/detect" | python -m json.tool
else
    echo "No test_image.jpg found"
fi
echo

# Test 4: Large file (should fail with 413)
echo "4. Large File Test (should fail)"
dd if=/dev/zero of=large.bin bs=1M count=20 2>/dev/null
curl -s -X POST -F "image=@large.bin" "$SERVER/detect" | python -m json.tool
rm large.bin

echo
echo "=== Testing Complete ==="
```

### Load Testing

```python
import requests
import concurrent.futures
import time
from pathlib import Path

def send_request(image_path, server_url):
    """Send single request and return response time"""
    start = time.time()
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(
                f'{server_url}/detect',
                files=files,
                timeout=10
            )
        elapsed = time.time() - start
        return elapsed, response.status_code == 200
    except Exception as e:
        return time.time() - start, False

def load_test(image_path, server_url, num_requests=10, workers=4):
    """Run load test with concurrent requests"""
    print(f"Load testing with {num_requests} requests, {workers} workers")
    
    times = []
    successes = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(send_request, image_path, server_url)
            for _ in range(num_requests)
        ]
        
        for future in concurrent.futures.as_completed(futures):
            elapsed, success = future.result()
            times.append(elapsed)
            successes += success
    
    # Print statistics
    print(f"\nResults:")
    print(f"  Successful: {successes}/{num_requests}")
    print(f"  Min time: {min(times):.3f}s")
    print(f"  Max time: {max(times):.3f}s")
    print(f"  Avg time: {sum(times)/len(times):.3f}s")
    print(f"  Throughput: {num_requests/sum(times):.1f} req/s")

# Run test
load_test("test_image.jpg", "http://localhost:5000", num_requests=20, workers=4)
```

## Network Testing

### Check Server Connectivity

```bash
# From Jetson Nano to Server

# 1. Ping
ping 192.168.1.100

# 2. Check port
nc -zv 192.168.1.100 5000

# 3. Test HTTP
curl http://192.168.1.100:5000/health

# 4. Monitor network traffic
tcpdump -i any -n port 5000 -v
```

### Network Diagnostics

```python
import socket
import requests

def check_connectivity(host, port):
    """Check if server is reachable"""
    try:
        socket.create_connection((host, port), timeout=2)
        return True
    except socket.error:
        return False

def get_server_latency(server_url):
    """Measure round-trip latency"""
    import time
    start = time.time()
    try:
        requests.get(f'{server_url}/health', timeout=5)
        return (time.time() - start) * 1000  # ms
    except:
        return None

# Usage
host = "192.168.1.100"
port = 5000

print(f"Server reachable: {check_connectivity(host, port)}")
latency = get_server_latency(f"http://{host}:{port}")
if latency:
    print(f"Latency: {latency:.1f}ms")
else:
    print("Cannot measure latency")
```

## Error Scenarios

### Test Error Handling

```python
import requests

server_url = "http://localhost:5000"

# Test 1: No image
print("Test 1: Missing image")
response = requests.post(f'{server_url}/detect')
print(f"Status: {response.status_code}, Response: {response.json()}")

# Test 2: Invalid image format
print("\nTest 2: Invalid image format")
files = {'image': ('test.txt', b'not an image', 'text/plain')}
response = requests.post(f'{server_url}/detect', files=files)
print(f"Status: {response.status_code}")

# Test 3: Non-existent endpoint
print("\nTest 3: Non-existent endpoint")
response = requests.get(f'{server_url}/nonexistent')
print(f"Status: {response.status_code}, Response: {response.json()}")

# Test 4: Server timeout
print("\nTest 4: Connection timeout")
try:
    response = requests.get(f'{server_url}/health', timeout=0.001)
except requests.exceptions.Timeout:
    print("Timeout (expected)")
```

## Performance Testing

### Measure Detection Speed

```python
import cv2
import time
from communication.client import EdgeClient

# Load test image
image = cv2.imread('test_image.jpg')
success, image_bytes = cv2.imencode('.jpg', image)

client = EdgeClient()

# Measure latency
times = []
for i in range(10):
    start = time.time()
    result = client.send_image_for_detection(image_bytes)
    elapsed = time.time() - start
    times.append(elapsed)
    print(f"Request {i+1}: {elapsed*1000:.1f}ms")

print(f"\nAverage: {sum(times)/len(times)*1000:.1f}ms")
print(f"Min: {min(times)*1000:.1f}ms")
print(f"Max: {max(times)*1000:.1f}ms")
```

---

## Summary

### Quick Reference

| Component | Test Command |
|-----------|--------------|
| Server Health | `curl http://localhost:5000/health` |
| Server Status | `curl http://localhost:5000/status` |
| Object Detection | `curl -X POST -F "image=@test.jpg" http://localhost:5000/detect` |
| Fall Detection | `python -c "from sensor.fall_detection import FallDetector; print('OK')"` |
| State Management | `python -c "from control.state import SystemControl; print('OK')"` |
| Connectivity | `ping 192.168.1.100 && nc -zv 192.168.1.100 5000` |

### Debugging Commands

```bash
# View server logs
tail -f laptop_server/logs/app.log

# View edge logs  
tail -f jetson_edge/logs/smart_assist.log

# Monitor network
netstat -tnp | grep 5000

# Check processes
ps aux | grep python

# Kill process
pkill -f "python server.py"
```

---

**Test thoroughly before production deployment! 🧪**
