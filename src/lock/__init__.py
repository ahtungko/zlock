"""
Windows lock/unlock functionality module.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional


class LockState(Enum):
    """Enum representing system lock state."""
    LOCKED = "locked"
    UNLOCKED = "unlocked"


class LockManagerInterface(ABC):
    """Abstract interface for system lock management."""
    
    @abstractmethod
    async def lock_system(self) -> bool:
        """Lock the Windows system."""
        pass
    
    @abstractmethod
    async def unlock_system(self) -> bool:
        """Unlock the Windows system."""
        pass
    
    @abstractmethod
    def get_current_state(self) -> LockState:
        """Get current system lock state."""
        pass
    
    @abstractmethod
    def set_lock_callback(self, callback) -> None:
        """Set callback for lock state changes."""
        pass


__all__ = [
    "LockState",
    "LockManagerInterface"
]