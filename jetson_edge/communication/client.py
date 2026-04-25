"""
HTTP communication client for Jetson edge device
"""

import logging
import requests
from typing import Optional, Dict, Tuple
import numpy as np
from config.settings import (
    SERVER_HOST, SERVER_PORT, SERVER_DETECT_ENDPOINT,
    SERVER_TIMEOUT, JPEG_QUALITY
)

logger = logging.getLogger(__name__)


class EdgeClient:
    """
    HTTP client for communicating with laptop server
    
    Handles:
    - Image upload (multipart/form-data)
    - Response parsing
    - Error handling and retries
    """
    
    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT, 
                 timeout: int = SERVER_TIMEOUT):
        """
        Initialize client
        
        Args:
            host: Server hostname or IP
            port: Server port
            timeout: Request timeout in seconds
        """
        self.host = host
        self.port = port
        self.timeout = timeout
        self.base_url = f"http://{host}:{port}"
        
        logger.info(f"EdgeClient initialized for {self.base_url}")
    
    def send_image_for_detection(self, image_bytes: bytes) -> Optional[Dict]:
        """
        Send image to server for object detection
        
        Args:
            image_bytes: Image data as bytes (JPEG format)
        
        Returns:
            Dictionary with detection results or None if failed
            Expected response: {"label": "object_name"}
        """
        if not image_bytes:
            logger.warning("Empty image data")
            return None
        
        try:
            url = f"{self.base_url}{SERVER_DETECT_ENDPOINT}"
            
            files = {
                'image': ('frame.jpg', image_bytes, 'image/jpeg')
            }
            
            logger.debug(f"Sending image ({len(image_bytes)} bytes) to {url}")
            
            response = requests.post(
                url,
                files=files,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"Detection response: {result}")
                return result
            else:
                logger.error(f"Server returned status {response.status_code}: {response.text}")
                return None
        
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout (>{self.timeout}s)")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"Failed to connect to server at {self.base_url}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error sending image: {e}")
            return None
    
    def check_server_health(self) -> bool:
        """
        Check if server is reachable
        
        Returns:
            True if server is responding, False otherwise
        """
        try:
            url = f"{self.base_url}/health"
            response = requests.get(url, timeout=2)
            is_healthy = response.status_code == 200
            logger.info(f"Server health check: {'OK' if is_healthy else 'FAILED'}")
            return is_healthy
        except Exception as e:
            logger.warning(f"Server health check failed: {e}")
            return False
    
    def get_server_status(self) -> Optional[Dict]:
        """
        Get server status information
        
        Returns:
            Status dictionary or None if failed
        """
        try:
            url = f"{self.base_url}/status"
            response = requests.get(url, timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Status check failed: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Failed to get server status: {e}")
            return None
