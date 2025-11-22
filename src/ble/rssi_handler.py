"""
RSSI signal processing and distance calculation.
"""

import math
from typing import Optional

from . import RSSIHandlerInterface


class RSSIHandler(RSSIHandlerInterface):
    """RSSI signal processor for distance calculation."""
    
    def __init__(self, config):
        self.config = config
        self._smoothed_rssi: Optional[float] = None
    
    def calculate_distance(self, rssi: float) -> float:
        """
        Calculate estimated distance based on RSSI.
        
        Uses the log-distance path loss model:
        distance = 10^((txPower - rssi) / (10 * n))
        
        Where:
        - txPower is the RSSI at 1 meter distance (typically -59 dBm)
        - n is the path loss exponent (typically 2-4 for indoor environments)
        """
        tx_power = -59  # RSSI at 1 meter
        path_loss_exponent = 2.0  # Indoor environment
        
        if rssi >= 0:
            return float('inf')
        
        try:
            distance = 10 ** ((tx_power - rssi) / (10 * path_loss_exponent))
            return max(0, distance)
        except (ValueError, ZeroDivisionError):
            return float('inf')
    
    def is_within_unlock_threshold(self, rssi: float) -> bool:
        """Check if device is within unlock distance."""
        # Apply smoothing if configured
        smoothed_rssi = self._apply_smoothing(rssi)
        return smoothed_rssi >= self.config.unlock_threshold
    
    def is_within_lock_threshold(self, rssi: float) -> bool:
        """Check if device is within lock distance."""
        # Apply smoothing if configured
        smoothed_rssi = self._apply_smoothing(rssi)
        return smoothed_rssi >= self.config.lock_threshold
    
    def _apply_smoothing(self, rssi: float) -> float:
        """Apply exponential moving average smoothing to RSSI values."""
        if self._smoothed_rssi is None:
            self._smoothed_rssi = rssi
        else:
            alpha = self.config.smoothing_factor
            self._smoothed_rssi = alpha * rssi + (1 - alpha) * self._smoothed_rssi
        
        return self._smoothed_rssi
    
    def reset_smoothing(self) -> None:
        """Reset the RSSI smoothing state."""
        self._smoothed_rssi = None