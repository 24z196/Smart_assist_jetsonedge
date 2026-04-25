"""
ToF sensor data processing module
"""

import logging
from typing import List, Optional
from collections import deque
from drivers.vl53l5cx import VL53L5CXSensor
from config.settings import (
    DISTANCE_FILTER_WINDOW_SIZE,
    DISTANCE_FILTER_MIN_RANGE,
    DISTANCE_FILTER_MAX_RANGE
)

logger = logging.getLogger(__name__)


class DistanceFilter:
    """
    Median filter for distance measurements
    Reduces sensor noise and outliers
    """
    
    def __init__(self, window_size: int = DISTANCE_FILTER_WINDOW_SIZE):
        """
        Initialize distance filter
        
        Args:
            window_size: Number of samples for median calculation
        """
        self.window_size = window_size
        self.distance_buffer: deque = deque(maxlen=window_size)
        logger.info(f"DistanceFilter initialized with window size {window_size}")
    
    def add_measurement(self, distance: float) -> None:
        """Add distance measurement to buffer"""
        self.distance_buffer.append(distance)
    
    def get_filtered_distance(self) -> float:
        """
        Get filtered distance using median
        
        Returns:
            Median of buffered distances or 0 if buffer empty
        """
        if not self.distance_buffer:
            return 0.0
        
        sorted_distances = sorted(list(self.distance_buffer))
        if len(sorted_distances) == 1:
            return sorted_distances[0]
        
        n = len(sorted_distances)
        if n % 2 == 0:
            # Even number of samples: average of two middle values
            return (sorted_distances[n//2 - 1] + sorted_distances[n//2]) / 2.0
        else:
            # Odd number of samples: middle value
            return sorted_distances[n//2]
    
    def clear(self) -> None:
        """Clear filter buffer"""
        self.distance_buffer.clear()


class ToFSensorProcessor:
    """
    Process ToF sensor grid data to extract useful distance measurements
    """
    
    def __init__(self, sensor: VL53L5CXSensor):
        """
        Initialize processor
        
        Args:
            sensor: VL53L5CX sensor instance
        """
        self.sensor = sensor
        self.filter = DistanceFilter()
        logger.info("ToFSensorProcessor initialized")
    
    def get_minimum_distance(self) -> float:
        """
        Get minimum distance from sensor grid
        Useful for detecting obstacles in front of device
        
        Returns:
            Minimum valid distance in meters
        """
        grid = self.sensor.get_distance_grid()
        
        valid_distances = []
        for row in grid:
            for distance in row:
                if DISTANCE_FILTER_MIN_RANGE <= distance <= DISTANCE_FILTER_MAX_RANGE:
                    valid_distances.append(distance)
        
        if valid_distances:
            return min(valid_distances)
        return DISTANCE_FILTER_MAX_RANGE
    
    def get_filtered_minimum_distance(self) -> float:
        """
        Get filtered minimum distance (recommended for use)
        
        Returns:
            Median-filtered minimum distance
        """
        min_dist = self.get_minimum_distance()
        self.filter.add_measurement(min_dist)
        return self.filter.get_filtered_distance()
    
    def get_average_distance(self) -> float:
        """
        Get average distance from valid grid points
        
        Returns:
            Average distance in meters
        """
        grid = self.sensor.get_distance_grid()
        
        valid_distances = []
        for row in grid:
            for distance in row:
                if DISTANCE_FILTER_MIN_RANGE <= distance <= DISTANCE_FILTER_MAX_RANGE:
                    valid_distances.append(distance)
        
        if valid_distances:
            return sum(valid_distances) / len(valid_distances)
        return DISTANCE_FILTER_MAX_RANGE
    
    def get_grid_stats(self) -> dict:
        """
        Get statistics about current grid
        
        Returns:
            Dictionary with min, max, avg distances and valid point count
        """
        grid = self.sensor.get_distance_grid()
        
        valid_distances = []
        for row in grid:
            for distance in row:
                if DISTANCE_FILTER_MIN_RANGE <= distance <= DISTANCE_FILTER_MAX_RANGE:
                    valid_distances.append(distance)
        
        if valid_distances:
            return {
                "min": min(valid_distances),
                "max": max(valid_distances),
                "avg": sum(valid_distances) / len(valid_distances),
                "valid_points": len(valid_distances),
                "total_points": 64
            }
        else:
            return {
                "min": 0.0,
                "max": 0.0,
                "avg": 0.0,
                "valid_points": 0,
                "total_points": 64
            }
