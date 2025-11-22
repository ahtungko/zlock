"""
Lock state management and coordination.
"""

import asyncio
from typing import Optional, Set
from enum import Enum

from . import LockManagerInterface, LockState


class LockEventType(Enum):
    """Types of lock events."""
    DEVICE_APPROACHED = "device_approached"
    DEVICE_DEPARTED = "device_departed"
    MANUAL_LOCK = "manual_lock"
    MANUAL_UNLOCK = "manual_unlock"


class LockEvent:
    """Represents a lock state change event."""
    
    def __init__(self, event_type: LockEventType, device_address: Optional[str] = None):
        self.event_type = event_type
        self.device_address = device_address
        self.timestamp = asyncio.get_event_loop().time()


class LockManager(LockManagerInterface):
    """High-level lock manager that coordinates locking logic."""
    
    def __init__(self, config, windows_lock_manager):
        self.config = config
        self.windows_lock = windows_lock_manager
        self._current_state = LockState.UNLOCKED
        self._nearby_devices: Set[str] = set()
        self._lock_callback: Optional[callable] = None
        self._auto_lock_enabled = True
        self._auto_unlock_enabled = True
    
    async def lock_system(self) -> bool:
        """Lock the system."""
        if await self.windows_lock.lock_system():
            self._current_state = LockState.LOCKED
            if self._lock_callback:
                self._lock_callback(LockEvent(LockEventType.MANUAL_LOCK))
            return True
        return False
    
    async def unlock_system(self) -> bool:
        """Unlock the system."""
        if await self.windows_lock.unlock_system():
            self._current_state = LockState.UNLOCKED
            if self._lock_callback:
                self._lock_callback(LockEvent(LockEventType.MANUAL_UNLOCK))
            return True
        return False
    
    def get_current_state(self) -> LockState:
        """Get current system lock state."""
        return self._current_state
    
    def set_lock_callback(self, callback) -> None:
        """Set callback for lock state changes."""
        self._lock_callback = callback
    
    async def on_device_detected(self, device_address: str, rssi: float) -> None:
        """Handle device detection events."""
        # Check if device should trigger unlock
        if (self._auto_unlock_enabled and 
            device_address in self._get_trusted_device_addresses() and
            rssi >= self.config.unlock_threshold and
            self._current_state == LockState.LOCKED):
            
            await self.unlock_system()
            self._lock_callback(LockEvent(LockEventType.DEVICE_APPROACHED, device_address))
    
    async def on_device_lost(self, device_address: str) -> None:
        """Handle device loss events."""
        # Remove device from nearby devices
        self._nearby_devices.discard(device_address)
        
        # Check if we should lock the system
        if (self._auto_lock_enabled and
            not self._has_nearby_trusted_devices() and
            self._current_state == LockState.UNLOCKED):
            
            # Add a delay before locking to avoid false positives
            await asyncio.sleep(5)
            
            if not self._has_nearby_trusted_devices():
                await self.lock_system()
                self._lock_callback(LockEvent(LockEventType.DEVICE_DEPARTED, device_address))
    
    def _get_trusted_device_addresses(self) -> Set[str]:
        """Get set of trusted device MAC addresses."""
        return {device.mac_address for device in self.config.trusted_devices if device.enabled}
    
    def _has_nearby_trusted_devices(self) -> bool:
        """Check if any trusted devices are nearby."""
        trusted_addresses = self._get_trusted_device_addresses()
        return bool(self._nearby_devices.intersection(trusted_addresses))
    
    def set_auto_lock_enabled(self, enabled: bool) -> None:
        """Enable or disable automatic locking."""
        self._auto_lock_enabled = enabled
    
    def set_auto_unlock_enabled(self, enabled: bool) -> None:
        """Enable or disable automatic unlocking."""
        self._auto_unlock_enabled = enabled