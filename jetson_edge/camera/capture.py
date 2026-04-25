"""
Camera capture module using OpenCV
"""

import cv2
import logging
from typing import Optional, Tuple
import numpy as np
from config.settings import (
    CAMERA_DEVICE_ID, CAMERA_RESOLUTION, CAMERA_FPS, CAMERA_FRAME_SKIP
)

logger = logging.getLogger(__name__)


class CameraCapture:
    """
    OpenCV-based camera capture handler
    
    Provides:
    - Video stream initialization
    - Frame capture with FPS control
    - Frame resizing for efficient transmission
    - Resource cleanup
    """
    
    def __init__(self, device_id: int = CAMERA_DEVICE_ID, 
                 resolution: Tuple[int, int] = CAMERA_RESOLUTION,
                 fps: int = CAMERA_FPS):
        """
        Initialize camera
        
        Args:
            device_id: Camera device index (typically 0 for /dev/video0)
            resolution: Target resolution (width, height)
            fps: Target frames per second
        """
        self.device_id = device_id
        self.target_resolution = resolution
        self.target_fps = fps
        self.frame_skip = CAMERA_FRAME_SKIP
        self._frame_count = 0
        
        self.cap = None
        self._is_open = False
        
        logger.info(f"CameraCapture initialized for device {device_id}")
    
    def open(self) -> bool:
        """
        Open camera stream
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.device_id)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera device {self.device_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_resolution[1])
            self.cap.set(cv2.CAP_PROP_FPS, self.target_fps)
            
            self._is_open = True
            logger.info(f"Camera opened successfully at {self.target_resolution}")
            return True
        except Exception as e:
            logger.error(f"Exception opening camera: {e}")
            return False
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture single frame from camera
        
        Returns:
            Frame as numpy array (BGR format) or None if capture failed
        """
        if not self._is_open or self.cap is None:
            logger.warning("Camera not open")
            return None
        
        try:
            ret, frame = self.cap.read()
            
            if not ret:
                logger.warning("Failed to read frame from camera")
                return None
            
            # Apply frame skip to reduce processing load
            self._frame_count += 1
            if self._frame_count % self.frame_skip != 0:
                return None
            
            return frame
        except Exception as e:
            logger.error(f"Exception capturing frame: {e}")
            return None
    
    def resize_frame(self, frame: np.ndarray, 
                    size: Tuple[int, int] = CAMERA_RESOLUTION) -> np.ndarray:
        """
        Resize frame to specified dimensions
        
        Args:
            frame: Input frame (numpy array)
            size: Target size (width, height)
        
        Returns:
            Resized frame
        """
        try:
            resized = cv2.resize(frame, size, interpolation=cv2.INTER_LINEAR)
            return resized
        except Exception as e:
            logger.error(f"Failed to resize frame: {e}")
            return frame
    
    def encode_frame(self, frame: np.ndarray, quality: int = 80) -> Optional[bytes]:
        """
        Encode frame to JPEG bytes
        
        Args:
            frame: Input frame (numpy array)
            quality: JPEG quality (1-100)
        
        Returns:
            JPEG encoded bytes or None if encoding failed
        """
        try:
            success, buffer = cv2.imencode('.jpg', frame, 
                                          [cv2.IMWRITE_JPEG_QUALITY, quality])
            if success:
                return bytes(buffer)
            else:
                logger.warning("Failed to encode frame to JPEG")
                return None
        except Exception as e:
            logger.error(f"Exception encoding frame: {e}")
            return None
    
    def close(self):
        """Release camera resources"""
        try:
            if self.cap is not None:
                self.cap.release()
                self._is_open = False
                logger.info("Camera closed")
        except Exception as e:
            logger.error(f"Exception closing camera: {e}")
    
    def is_open(self) -> bool:
        """Check if camera is open"""
        return self._is_open
    
    def __del__(self):
        """Ensure camera is closed on object destruction"""
        self.close()
