"""
System state management and control
"""

import logging
from typing import Optional
from enum import Enum
import threading

logger = logging.getLogger(__name__)


class SystemState(Enum):
    """System operational states"""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    FALL_DETECTED = "fall_detected"
    ERROR = "error"
    SHUTDOWN = "shutdown"


class SystemControl:
    """
    Central control hub for system state management
    
    Manages:
    - Overall system state
    - Emergency shutdown
    - Event signaling between threads
    - State transitions
    """
    
    def __init__(self):
        """Initialize system control"""
        self._state = SystemState.IDLE
        self._state_lock = threading.RLock()
        self._shutdown_event = threading.Event()
        self._fall_detected_event = threading.Event()
        self._trigger_detected_event = threading.Event()
        
        logger.info("SystemControl initialized")
    
    def get_state(self) -> SystemState:
        """
        Get current system state (thread-safe)
        
        Returns:
            Current SystemState
        """
        with self._state_lock:
            return self._state
    
    def set_state(self, state: SystemState) -> None:
        """
        Set system state (thread-safe)
        
        Args:
            state: New system state
        """
        with self._state_lock:
            old_state = self._state
            self._state = state
            logger.info(f"State transition: {old_state.value} -> {state.value}")
    
    def should_shutdown(self) -> bool:
        """Check if system should shutdown"""
        return self._shutdown_event.is_set()
    
    def signal_shutdown(self) -> None:
        """Signal all threads to shutdown"""
        logger.warning("Shutdown signal received")
        self._shutdown_event.set()
        self.set_state(SystemState.SHUTDOWN)
    
    def signal_fall_detected(self) -> None:
        """Signal that a fall has been detected"""
        logger.warning("Fall detection signal triggered")
        self._fall_detected_event.set()
        self.set_state(SystemState.FALL_DETECTED)
    
    def wait_fall_detected(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for fall detection signal
        
        Args:
            timeout: Maximum time to wait in seconds
        
        Returns:
            True if signal received, False if timeout
        """
        return self._fall_detected_event.wait(timeout)
    
    def clear_fall_detected(self) -> None:
        """Clear fall detection signal"""
        self._fall_detected_event.clear()
    
    def signal_trigger_detected(self) -> None:
        """Signal that trigger phrase has been detected"""
        logger.info("Trigger phrase detected signal triggered")
        self._trigger_detected_event.set()
    
    def wait_trigger_detected(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for trigger detection signal
        
        Args:
            timeout: Maximum time to wait in seconds
        
        Returns:
            True if signal received, False if timeout
        """
        return self._trigger_detected_event.wait(timeout)
    
    def clear_trigger_detected(self) -> None:
        """Clear trigger detection signal"""
        self._trigger_detected_event.clear()
    
    def reset(self) -> None:
        """Reset all signals and state"""
        with self._state_lock:
            self._state = SystemState.IDLE
        self._shutdown_event.clear()
        self._fall_detected_event.clear()
        self._trigger_detected_event.clear()
        logger.info("System state reset")
