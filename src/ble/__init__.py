"""
BLE (Bluetooth Low Energy) scanning and device management module.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import asyncio


class BLEScannerInterface(ABC):
    """Abstract interface for BLE scanners."""
    
    @abstractmethod
    async def start_scanning(self) -> None:
        """Start scanning for BLE devices."""
        pass
    
    @abstractmethod
    async def stop_scanning(self) -> None:
        """Stop scanning for BLE devices."""
        pass
    
    @abstractmethod
    def get_nearby_devices(self) -> List[Dict[str, Any]]:
        """Get list of nearby BLE devices."""
        pass


class RSSIHandlerInterface(ABC):
    """Abstract interface for RSSI signal processing."""
    
    @abstractmethod
    def calculate_distance(self, rssi: float) -> float:
        """Calculate estimated distance based on RSSI."""
        pass
    
    @abstractmethod
    def is_within_unlock_threshold(self, rssi: float) -> bool:
        """Check if device is within unlock distance."""
        pass
    
    @abstractmethod
    def is_within_lock_threshold(self, rssi: float) -> bool:
        """Check if device is within lock distance."""
        pass


__all__ = [
    "BLEScannerInterface",
    "RSSIHandlerInterface"
]