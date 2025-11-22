"""
Tests for BLE functionality.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from src.ble.scanner import BLEScanner
from src.ble.rssi_handler import RSSIHandler


class TestBLEScanner:
    """Test cases for BLE scanner."""
    
    @pytest.fixture
    def mock_config(self):
        """Mock configuration object."""
        config = Mock()
        config.bluetooth.scan_interval = 5
        config.bluetooth.scan_timeout = 10
        return config
    
    @pytest.fixture
    def scanner(self, mock_config):
        """Create BLE scanner instance."""
        return BLEScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_start_scanning(self, scanner):
        """Test starting BLE scanning."""
        # Mock bleak scanner
        scanner.scanner = AsyncMock()
        
        await scanner.start_scanning()
        assert scanner._scanning is True
    
    @pytest.mark.asyncio
    async def test_stop_scanning(self, scanner):
        """Test stopping BLE scanning."""
        # Set up scanner as running
        scanner._scanning = True
        scanner.scanner = AsyncMock()
        
        await scanner.stop_scanning()
        assert scanner._scanning is False
    
    def test_get_nearby_devices(self, scanner):
        """Test getting nearby devices."""
        test_devices = [
            {'name': 'Test Device', 'address': 'AA:BB:CC:DD:EE:FF', 'rssi': -60}
        ]
        scanner._devices = test_devices
        
        devices = scanner.get_nearby_devices()
        assert devices == test_devices
        # Ensure it returns a copy
        assert devices is not scanner._devices


class TestRSSIHandler:
    """Test cases for RSSI handler."""
    
    @pytest.fixture
    def mock_config(self):
        """Mock configuration object."""
        config = Mock()
        config.rssi.unlock_threshold = -60
        config.rssi.lock_threshold = -75
        config.rssi.smoothing_factor = 0.3
        return config
    
    @pytest.fixture
    def rssi_handler(self, mock_config):
        """Create RSSI handler instance."""
        return RSSIHandler(mock_config)
    
    def test_calculate_distance(self, rssi_handler):
        """Test distance calculation from RSSI."""
        # Strong signal should result in small distance
        distance = rssi_handler.calculate_distance(-30)
        assert distance < 1.0
        
        # Weak signal should result in larger distance
        distance = rssi_handler.calculate_distance(-90)
        assert distance > 10.0
        
        # Invalid RSSI should return infinity
        distance = rssi_handler.calculate_distance(10)
        assert distance == float('inf')
    
    def test_is_within_unlock_threshold(self, rssi_handler):
        """Test unlock threshold check."""
        # Strong signal should be within threshold
        assert rssi_handler.is_within_unlock_threshold(-50) is True
        
        # Weak signal should not be within threshold
        assert rssi_handler.is_within_unlock_threshold(-70) is False
        
        # Signal at threshold should be within
        assert rssi_handler.is_within_unlock_threshold(-60) is True
    
    def test_is_within_lock_threshold(self, rssi_handler):
        """Test lock threshold check."""
        # Strong signal should be within threshold
        assert rssi_handler.is_within_lock_threshold(-50) is True
        
        # Very weak signal should not be within threshold
        assert rssi_handler.is_within_lock_threshold(-80) is False
        
        # Signal at threshold should be within
        assert rssi_handler.is_within_lock_threshold(-75) is True
    
    def test_smoothing(self, rssi_handler):
        """Test RSSI smoothing functionality."""
        # First reading should be used as-is
        smoothed = rssi_handler._apply_smoothing(-60)
        assert smoothed == -60
        
        # Second reading should be smoothed
        smoothed = rssi_handler._apply_smoothing(-50)
        assert smoothed > -60 and smoothed < -50
        
        # Test reset
        rssi_handler.reset_smoothing()
        smoothed = rssi_handler._apply_smoothing(-70)
        assert smoothed == -70


if __name__ == "__main__":
    pytest.main([__file__])