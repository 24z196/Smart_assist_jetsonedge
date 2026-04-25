"""
Fall detection module using accelerometer data
"""

import logging
from typing import Tuple, List
from collections import deque
from drivers.bmi323 import BMI323Accelerometer
from config.settings import (
    FALL_DETECTION_FREE_FALL_THRESHOLD,
    FALL_DETECTION_IMPACT_THRESHOLD,
    FALL_DETECTION_WINDOW_SIZE
)

logger = logging.getLogger(__name__)


class FallDetector:
    """
    Detects falls using accelerometer magnitude analysis
    
    Detection logic:
    1. Free fall: magnitude < 0.4g (nearly weightless)
    2. Impact: magnitude > 2.5g (sudden deceleration)
    3. Sequence: free fall followed by impact = fall event
    """
    
    def __init__(self, accelerometer: BMI323Accelerometer):
        """
        Initialize fall detector
        
        Args:
            accelerometer: BMI323 accelerometer instance
        """
        self.accelerometer = accelerometer
        self.magnitude_buffer: deque = deque(maxlen=FALL_DETECTION_WINDOW_SIZE)
        
        self.in_free_fall = False
        self.free_fall_start_idx = 0
        self.fall_detected = False
        
        logger.info("FallDetector initialized")
    
    def update(self) -> bool:
        """
        Update fall detection state with latest accelerometer reading
        
        Returns:
            True if fall detected, False otherwise
        """
        magnitude = self.accelerometer.get_magnitude()
        self.magnitude_buffer.append(magnitude)
        
        # Check for free fall condition
        if magnitude < FALL_DETECTION_FREE_FALL_THRESHOLD:
            if not self.in_free_fall:
                self.in_free_fall = True
                self.free_fall_start_idx = len(self.magnitude_buffer) - 1
                logger.debug("Free fall detected")
        else:
            # Exit free fall, check for impact
            if self.in_free_fall:
                self.in_free_fall = False
                
                # Check for impact within recent window
                if magnitude > FALL_DETECTION_IMPACT_THRESHOLD:
                    logger.warning("FALL EVENT DETECTED - Free fall followed by impact")
                    self.fall_detected = True
                    return True
        
        self.fall_detected = False
        return False
    
    def get_magnitude_history(self) -> List[float]:
        """
        Get acceleration magnitude history
        
        Returns:
            List of recent magnitudes
        """
        return list(self.magnitude_buffer)
    
    def get_current_magnitude(self) -> float:
        """
        Get current acceleration magnitude
        
        Returns:
            Current magnitude in g units
        """
        return self.accelerometer.get_magnitude()
    
    def is_in_free_fall(self) -> bool:
        """Check if currently in free fall state"""
        return self.in_free_fall
    
    def reset(self) -> None:
        """Reset fall detection state"""
        self.magnitude_buffer.clear()
        self.in_free_fall = False
        self.fall_detected = False
        logger.info("Fall detection state reset")
