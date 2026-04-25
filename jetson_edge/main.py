"""
Smart Assistive System - Jetson Nano Edge Device
Main entry point

Architecture:
- Thread 1: Fall Detection (HIGH PRIORITY - 50ms poll)
- Thread 2: Voice Listener (100ms poll)
- Thread 3: Main Processing Loop (200ms poll)

Processing Flow:
1. Listen for trigger phrase ("help")
2. On trigger: read distance, capture frame, send to server
3. Receive object label from server
4. Speak output: "Object is X meters away" and "Y is detected"
"""

import threading
import time
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    FALL_DETECTION_POLL_INTERVAL,
    VOICE_LISTENER_POLL_INTERVAL,
    MAIN_PROCESSING_POLL_INTERVAL,
    TRIGGER_PHRASE,
    SIMULATE_HARDWARE,
    DEBUG_MODE
)
from utils.logger import setup_logger
from control.state import SystemControl, SystemState
from camera.capture import CameraCapture
from drivers.vl53l5cx import VL53L5CXSensor
from drivers.bmi323 import BMI323Accelerometer
from distance.tof_sensor import ToFSensorProcessor
from sensor.fall_detection import FallDetector
from audio.stt_whisper import WhisperSTT
from audio.tts_edge import EdgeTTS
from communication.client import EdgeClient

# Initialize logger
logger = setup_logger(__name__)


class EdgeSystem:
    """
    Main edge device system controller
    Orchestrates all components and threads
    """
    
    def __init__(self):
        """Initialize edge system"""
        logger.info("Initializing Smart Assistive System (Jetson Nano)")
        
        # System control
        self.control = SystemControl()
        
        # Hardware components
        self.tof_sensor = VL53L5CXSensor()
        self.accelerometer = BMI323Accelerometer()
        self.camera = CameraCapture()
        
        # Processing components
        self.tof_processor = ToFSensorProcessor(self.tof_sensor)
        self.fall_detector = FallDetector(self.accelerometer)
        
        # Audio components
        self.stt = WhisperSTT(model="base", device="cuda")
        self.tts = EdgeTTS()
        
        # Communication
        self.client = EdgeClient()
        
        # Thread handles
        self.thread_fall_detection = None
        self.thread_voice_listener = None
        self.thread_main_processing = None
        
        logger.info("Edge system initialized successfully")
    
    def initialize_hardware(self) -> bool:
        """
        Initialize all hardware components
        
        Returns:
            True if all hardware initialized, False otherwise
        """
        logger.info("Initializing hardware components...")
        
        if SIMULATE_HARDWARE:
            logger.warning("SIMULATION MODE: Hardware not actually initialized")
            return True
        
        success = True
        
        # Initialize accelerometer
        if not self.accelerometer.initialize():
            logger.error("Failed to initialize accelerometer")
            success = False
        
        # Start ToF sensor ranging
        if not self.tof_sensor.start_ranging():
            logger.error("Failed to start ToF sensor")
            success = False
        
        # Open camera
        if not self.camera.open():
            logger.error("Failed to open camera")
            success = False
        
        # Check server connectivity
        if not self.client.check_server_health():
            logger.error("Server not reachable")
            success = False
        
        if success:
            logger.info("All hardware initialized successfully")
        return success
    
    def thread_fall_detection_worker(self):
        """
        High-priority fall detection thread
        Continuously monitors accelerometer for fall events
        """
        logger.info("Fall detection thread started")
        
        try:
            while not self.control.should_shutdown():
                # Update fall detection with latest accelerometer data
                if self.fall_detector.update():
                    logger.warning("FALL DETECTED - Triggering alert")
                    self.control.signal_fall_detected()
                
                time.sleep(FALL_DETECTION_POLL_INTERVAL)
        except Exception as e:
            logger.error(f"Fall detection thread error: {e}")
            self.control.set_state(SystemState.ERROR)
        finally:
            logger.info("Fall detection thread stopped")
    
    def thread_voice_listener_worker(self):
        """
        Voice listening thread
        Detects trigger phrase from audio input
        """
        logger.info("Voice listener thread started")
        
        try:
            # Load Whisper model
            if not self.stt.load_model():
                logger.error("Failed to load Whisper model")
                return
            
            while not self.control.should_shutdown():
                # PLACEHOLDER: Actual audio capture implementation
                # In production:
                # 1. Capture audio from microphone
                # 2. Save to temporary file or buffer
                # 3. Transcribe with Whisper
                # 4. Check for trigger phrase
                
                # For now, simulate by checking placeholder file
                import os
                if os.path.exists("audio/input.wav"):
                    transcribed = self.stt.transcribe_file("audio/input.wav")
                    
                    if transcribed and self.stt.detect_trigger_phrase(transcribed, TRIGGER_PHRASE):
                        logger.info(f"Trigger phrase detected: '{transcribed}'")
                        self.control.signal_trigger_detected()
                
                time.sleep(VOICE_LISTENER_POLL_INTERVAL)
        except Exception as e:
            logger.error(f"Voice listener thread error: {e}")
            self.control.set_state(SystemState.ERROR)
        finally:
            logger.info("Voice listener thread stopped")
    
    def thread_main_processing_worker(self):
        """
        Main processing thread
        Handles image capture, distance measurement, and server communication
        
        Triggered by:
        - Trigger phrase detection
        - Fall detection
        """
        logger.info("Main processing thread started")
        
        try:
            while not self.control.should_shutdown():
                # Check for processing triggers
                fall_triggered = self.control.wait_fall_detected(timeout=0.1)
                trigger_triggered = self.control.wait_trigger_detected(timeout=0.1)
                
                if fall_triggered or trigger_triggered:
                    logger.info("Processing triggered")
                    self.control.set_state(SystemState.PROCESSING)
                    
                    # Process and send to server
                    self.process_and_respond()
                    
                    # Clear signals
                    self.control.clear_fall_detected()
                    self.control.clear_trigger_detected()
                    self.control.set_state(SystemState.IDLE)
                
                time.sleep(MAIN_PROCESSING_POLL_INTERVAL)
        except Exception as e:
            logger.error(f"Main processing thread error: {e}")
            self.control.set_state(SystemState.ERROR)
        finally:
            logger.info("Main processing thread stopped")
    
    def process_and_respond(self):
        """
        Process camera image, get distance, send to server, and respond
        """
        try:
            # Step 1: Get filtered distance measurement
            distance = self.tof_processor.get_filtered_minimum_distance()
            logger.info(f"Distance: {distance:.2f}m")
            
            # Step 2: Capture and encode image
            frame = self.camera.capture_frame()
            if frame is None:
                logger.error("Failed to capture frame")
                return
            
            image_bytes = self.camera.encode_frame(frame)
            if image_bytes is None:
                logger.error("Failed to encode frame")
                return
            
            logger.debug(f"Image captured and encoded: {len(image_bytes)} bytes")
            
            # Step 3: Send to server for object detection
            detection_result = self.client.send_image_for_detection(image_bytes)
            if detection_result is None:
                logger.error("Server detection failed")
                return
            
            # Step 4: Extract object label
            object_label = detection_result.get("label", "unknown")
            logger.info(f"Detected object: {object_label}")
            
            # Step 5: Generate and speak responses
            self.speak_response(distance, object_label)
        
        except Exception as e:
            logger.error(f"Error during processing: {e}")
    
    def speak_response(self, distance: float, object_label: str):
        """
        Generate and speak output messages
        
        Args:
            distance: Distance in meters
            object_label: Detected object name
        """
        try:
            # Construct messages
            distance_msg = f"Object is detected at {distance:.1f} meters"
            object_msg = f"{object_label} is detected in front of you"
            
            logger.info(f"Speaking: '{distance_msg}' and '{object_msg}'")
            
            # Synthesize and play (PLACEHOLDER: Actual audio playback needed)
            # In production:
            # 1. Synthesize distance message
            # 2. Play audio
            # 3. Synthesize object message
            # 4. Play audio
            
            audio_path_1 = self.tts.synthesize(distance_msg)
            if audio_path_1:
                self.tts.play_audio(audio_path_1)
            
            time.sleep(0.5)
            
            audio_path_2 = self.tts.synthesize(object_msg)
            if audio_path_2:
                self.tts.play_audio(audio_path_2)
        
        except Exception as e:
            logger.error(f"Error speaking response: {e}")
    
    def start_threads(self):
        """Start all worker threads"""
        logger.info("Starting worker threads...")
        
        # Fall detection thread (HIGH PRIORITY)
        self.thread_fall_detection = threading.Thread(
            target=self.thread_fall_detection_worker,
            daemon=True,
            name="FallDetection"
        )
        self.thread_fall_detection.start()
        
        # Voice listener thread
        self.thread_voice_listener = threading.Thread(
            target=self.thread_voice_listener_worker,
            daemon=True,
            name="VoiceListener"
        )
        self.thread_voice_listener.start()
        
        # Main processing thread
        self.thread_main_processing = threading.Thread(
            target=self.thread_main_processing_worker,
            daemon=True,
            name="MainProcessing"
        )
        self.thread_main_processing.start()
        
        logger.info("All worker threads started")
    
    def stop_threads(self):
        """Stop all worker threads"""
        logger.info("Stopping worker threads...")
        
        self.control.signal_shutdown()
        
        # Wait for threads to finish (with timeout)
        for thread in [self.thread_fall_detection, 
                      self.thread_voice_listener,
                      self.thread_main_processing]:
            if thread and thread.is_alive():
                thread.join(timeout=2.0)
        
        logger.info("All worker threads stopped")
    
    def shutdown(self):
        """Shutdown system gracefully"""
        logger.info("Shutting down system...")
        
        # Stop threads
        self.stop_threads()
        
        # Close hardware
        self.camera.close()
        self.tof_sensor.stop_ranging()
        
        logger.info("System shutdown complete")


def main():
    """Main entry point"""
    system = None
    
    try:
        # Create and initialize system
        system = EdgeSystem()
        
        # Initialize hardware
        if not system.initialize_hardware():
            logger.error("Hardware initialization failed")
            return 1
        
        # Start worker threads
        system.start_threads()
        
        # Keep main thread alive
        logger.info("System running. Press Ctrl+C to exit.")
        while not system.control.should_shutdown():
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return 1
    finally:
        if system:
            system.shutdown()
    
    logger.info("Program exiting")
    return 0


if __name__ == "__main__":
    sys.exit(main())
