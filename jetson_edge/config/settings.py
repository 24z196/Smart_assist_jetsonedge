"""
Configuration settings for Smart Assistive System (Jetson Nano)
"""

# ============================================================================
# HARDWARE CONFIGURATION
# ============================================================================

# VL53L5CX ToF Sensor
VL53L5CX_I2C_ADDRESS = 0x29
VL53L5CX_I2C_BUS = 1  # I2C bus number on Jetson Nano
VL53L5CX_RANGING_MODE = "SHORT"  # SHORT or LONG

# BMI323 Accelerometer
BMI323_I2C_ADDRESS = 0x69
BMI323_I2C_BUS = 1

# Camera
CAMERA_DEVICE_ID = 0  # /dev/video0
CAMERA_RESOLUTION = (640, 480)
CAMERA_FPS = 30
CAMERA_FRAME_SKIP = 2  # Process every Nth frame for efficiency

# ============================================================================
# AUDIO CONFIGURATION
# ============================================================================

# Whisper STT
WHISPER_MODEL = "base"  # Options: tiny, base, small, medium, large
WHISPER_DEVICE = "cuda"  # Use CUDA for GPU acceleration on Jetson
WHISPER_LANGUAGE = "en"
STT_INPUT_FILE = "audio/input.wav"  # Placeholder file path

# Edge TTS
TTS_VOICE = "en-US-AriaNeural"  # Azure Neural voice (local fallback available)
TTS_RATE = 1.0
TTS_OUTPUT_DIR = "audio/output"

# ============================================================================
# PROCESSING CONFIGURATION
# ============================================================================

# Distance Filter
DISTANCE_FILTER_WINDOW_SIZE = 5
DISTANCE_FILTER_MIN_RANGE = 0.1  # 10 cm minimum
DISTANCE_FILTER_MAX_RANGE = 4.0  # 4 meters maximum

# Fall Detection Thresholds
FALL_DETECTION_FREE_FALL_THRESHOLD = 0.4  # 0.4g
FALL_DETECTION_IMPACT_THRESHOLD = 2.5    # 2.5g
FALL_DETECTION_WINDOW_SIZE = 10  # number of samples

# Speech Recognition
TRIGGER_PHRASE = "help"  # Activation trigger
CONFIDENCE_THRESHOLD = 0.7

# ============================================================================
# COMMUNICATION CONFIGURATION
# ============================================================================

# Server Connection
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000
SERVER_DETECT_ENDPOINT = "/detect"
SERVER_TIMEOUT = 10  # seconds

# Image Upload
MAX_IMAGE_SIZE = (640, 480)  # Resize for efficient transmission
JPEG_QUALITY = 80

# ============================================================================
# THREADING CONFIGURATION
# ============================================================================

# Fall Detection Thread
FALL_DETECTION_PRIORITY = 10  # Higher priority
FALL_DETECTION_POLL_INTERVAL = 0.05  # 50ms

# Voice Listener Thread
VOICE_LISTENER_POLL_INTERVAL = 0.1  # 100ms

# Main Processing Thread
MAIN_PROCESSING_POLL_INTERVAL = 0.2  # 200ms

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FILE = "logs/smart_assist.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_MAX_BYTES = 10485760  # 10MB
LOG_BACKUP_COUNT = 5

# ============================================================================
# SYSTEM CONFIGURATION
# ============================================================================

# Device Mode
DEBUG_MODE = False
SIMULATE_HARDWARE = False  # Set True to run without actual hardware

# Timeouts
HARDWARE_INIT_TIMEOUT = 5.0  # seconds
NETWORK_TIMEOUT = 10.0  # seconds

# Retry Logic
MAX_RETRIES = 3
RETRY_DELAY = 1.0  # seconds
