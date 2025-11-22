"""
Windows lock/unlock functionality using Windows API.
"""

import asyncio
from typing import Optional, Callable

from . import LockManagerInterface, LockState


class WindowsLockManager(LockManagerInterface):
    """Windows-specific lock manager using Windows API."""
    
    def __init__(self, config):
        self.config = config
        self._current_state = LockState.UNLOCKED
        self._lock_callback: Optional[Callable] = None
    
    async def lock_system(self) -> bool:
        """Lock the Windows system."""
        try:
            import win32api
            import win32con
            import win32security
            
            # Lock the workstation
            win32api.LockWorkStation()
            self._current_state = LockState.LOCKED
            
            if self._lock_callback:
                self._lock_callback(LockState.LOCKED)
            
            return True
            
        except Exception as e:
            print(f"Error locking system: {e}")
            return False
    
    async def unlock_system(self) -> bool:
        """
        Unlock the Windows system.
        Note: Automatic unlocking is not typically possible for security reasons.
        This method is provided for completeness but may not work in practice.
        """
        try:
            # Windows doesn't provide a direct API for unlocking
            # This would typically require simulating user input or other mechanisms
            # For security reasons, automatic unlocking is generally not recommended
            print("Automatic unlocking is not supported for security reasons")
            return False
            
        except Exception as e:
            print(f"Error unlocking system: {e}")
            return False
    
    def get_current_state(self) -> LockState:
        """Get current system lock state."""
        try:
            import win32gui
            import win32con
            
            # Check if the workstation is locked by looking for the logon screen
            def callback(hwnd, extra):
                if win32gui.GetWindowText(hwnd) == "Windows Security":
                    extra.append(True)
                return True
            
            locked_windows = []
            win32gui.EnumWindows(callback, locked_windows)
            
            if locked_windows:
                self._current_state = LockState.LOCKED
            else:
                self._current_state = LockState.UNLOCKED
                
        except Exception:
            # If we can't determine the state, assume unlocked
            self._current_state = LockState.UNLOCKED
        
        return self._current_state
    
    def set_lock_callback(self, callback: Callable) -> None:
        """Set callback for lock state changes."""
        self._lock_callback = callback