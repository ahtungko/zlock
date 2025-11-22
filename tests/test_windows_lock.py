"""
Tests for Windows lock functionality.
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock

from src.lock.windows_lock import WindowsLockManager
from src.lock.lock_manager import LockManager, LockEvent, LockEventType
from src.lock import LockState


class TestWindowsLockManager:
    """Test cases for Windows lock manager."""
    
    @pytest.fixture
    def mock_config(self):
        """Mock configuration object."""
        return Mock()
    
    @pytest.fixture
    def lock_manager(self, mock_config):
        """Create Windows lock manager instance."""
        return WindowsLockManager(mock_config)
    
    @pytest.mark.asyncio
    async def test_lock_system_success(self, lock_manager):
        """Test successful system locking."""
        with patch('src.lock.windows_lock.win32api.LockWorkStation') as mock_lock:
            mock_lock.return_value = None
            
            result = await lock_manager.lock_system()
            assert result is True
            assert lock_manager.get_current_state() == LockState.LOCKED
            mock_lock.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_lock_system_failure(self, lock_manager):
        """Test failed system locking."""
        with patch('src.lock.windows_lock.win32api.LockWorkStation') as mock_lock:
            mock_lock.side_effect = Exception("Lock failed")
            
            result = await lock_manager.lock_system()
            assert result is False
    
    @pytest.mark.asyncio
    async def test_unlock_system(self, lock_manager):
        """Test system unlocking."""
        result = await lock_manager.unlock_system()
        # Unlock should return False as it's not supported for security
        assert result is False
    
    def test_get_current_state(self, lock_manager):
        """Test getting current lock state."""
        with patch('src.lock.windows_lock.win32gui.EnumWindows') as mock_enum:
            # Test locked state
            mock_enum.side_effect = lambda callback, extra: extra.append(True)
            state = lock_manager.get_current_state()
            assert state == LockState.LOCKED
            
            # Test unlocked state
            mock_enum.side_effect = lambda callback, extra: None
            state = lock_manager.get_current_state()
            assert state == LockState.UNLOCKED
    
    def test_lock_callback(self, lock_manager):
        """Test lock callback functionality."""
        callback_called = False
        
        def test_callback(state):
            nonlocal callback_called
            callback_called = True
            assert state == LockState.LOCKED
        
        lock_manager.set_lock_callback(test_callback)
        
        # Simulate callback being called
        if lock_manager._lock_callback:
            lock_manager._lock_callback(LockState.LOCKED)
        
        assert callback_called


class TestLockManager:
    """Test cases for high-level lock manager."""
    
    @pytest.fixture
    def mock_config(self):
        """Mock configuration object."""
        config = Mock()
        config.unlock_threshold = -60
        config.lock_threshold = -75
        config.trusted_devices = [
            Mock(mac_address="AA:BB:CC:DD:EE:FF", enabled=True),
            Mock(mac_address="11:22:33:44:55:66", enabled=False)
        ]
        return config
    
    @pytest.fixture
    def mock_windows_lock(self):
        """Mock Windows lock manager."""
        mock_lock = Mock()
        mock_lock.lock_system = AsyncMock(return_value=True)
        mock_lock.unlock_system = AsyncMock(return_value=False)
        return mock_lock
    
    @pytest.fixture
    def lock_manager(self, mock_config, mock_windows_lock):
        """Create lock manager instance."""
        return LockManager(mock_config, mock_windows_lock)
    
    @pytest.mark.asyncio
    async def test_lock_system(self, lock_manager, mock_windows_lock):
        """Test locking the system."""
        result = await lock_manager.lock_system()
        assert result is True
        assert lock_manager.get_current_state() == LockState.LOCKED
        mock_windows_lock.lock_system.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_unlock_system(self, lock_manager, mock_windows_lock):
        """Test unlocking the system."""
        result = await lock_manager.unlock_system()
        assert result is False  # Windows unlock not supported
        mock_windows_lock.unlock_system.assert_called_once()
    
    def test_trusted_device_addresses(self, lock_manager):
        """Test getting trusted device addresses."""
        addresses = lock_manager._get_trusted_device_addresses()
        assert "AA:BB:CC:DD:EE:FF" in addresses
        assert "11:22:33:44:55:66" not in addresses
    
    def test_has_nearby_trusted_devices(self, lock_manager):
        """Test checking for nearby trusted devices."""
        # No devices nearby
        assert lock_manager._has_nearby_trusted_devices() is False
        
        # Add trusted device
        lock_manager._nearby_devices.add("AA:BB:CC:DD:EE:FF")
        assert lock_manager._has_nearby_trusted_devices() is True
        
        # Add untrusted device
        lock_manager._nearby_devices.add("99:88:77:66:55:44")
        assert lock_manager._has_nearby_trusted_devices() is True
        
        # Remove trusted device
        lock_manager._nearby_devices.discard("AA:BB:CC:DD:EE:FF")
        assert lock_manager._has_nearby_trusted_devices() is False
    
    @pytest.mark.asyncio
    async def test_on_device_detected_unlock(self, lock_manager, mock_windows_lock):
        """Test device detection triggering unlock."""
        # Set initial state to locked
        lock_manager._current_state = LockState.LOCKED
        
        # Mock callback
        callback_events = []
        def callback(event):
            callback_events.append(event)
        lock_manager.set_lock_callback(callback)
        
        # Detect trusted device with strong signal
        await lock_manager.on_device_detected("AA:BB:CC:DD:EE:FF", -50)
        
        # Should trigger unlock
        mock_windows_lock.unlock_system.assert_called_once()
        assert len(callback_events) == 1
        assert callback_events[0].event_type == LockEventType.DEVICE_APPROACHED
    
    @pytest.mark.asyncio
    async def test_on_device_lost_lock(self, lock_manager, mock_windows_lock):
        """Test device loss triggering lock."""
        # Set initial state to unlocked and add nearby device
        lock_manager._current_state = LockState.UNLOCKED
        lock_manager._nearby_devices.add("AA:BB:CC:DD:EE:FF")
        
        # Mock callback
        callback_events = []
        def callback(event):
            callback_events.append(event)
        lock_manager.set_lock_callback(callback)
        
        # Lose device
        await lock_manager.on_device_lost("AA:BB:CC:DD:EE:FF")
        
        # Should trigger lock after delay
        assert "AA:BB:CC:DD:EE:FF" not in lock_manager._nearby_devices
        # Note: In real test, we'd need to handle the asyncio.sleep delay


if __name__ == "__main__":
    pytest.main([__file__])