"""
BLE device scanner implementation using bleak library.
"""

import asyncio
from typing import List, Dict, Any, Optional
from bleak import BleakScanner

from . import BLEScannerInterface


class BLEScanner(BLEScannerInterface):
    """BLE scanner implementation using bleak."""
    
    def __init__(self, config):
        self.config = config
        self.scanner: Optional[BleakScanner] = None
        self._scanning = False
        self._devices: List[Dict[str, Any]] = []
    
    async def start_scanning(self) -> None:
        """Start scanning for BLE devices."""
        if self._scanning:
            return
        
        self._scanning = True
        self.scanner = BleakScanner()
        
        # Set up detection callback
        self.scanner.register_detection_callback(self._device_detected)
        
        await self.scanner.start()
    
    async def stop_scanning(self) -> None:
        """Stop scanning for BLE devices."""
        if not self._scanning or not self.scanner:
            return
        
        self._scanning = False
        await self.scanner.stop()
        self.scanner = None
    
    def get_nearby_devices(self) -> List[Dict[str, Any]]:
        """Get list of nearby BLE devices."""
        return self._devices.copy()
    
    def _device_detected(self, device, advertisement_data):
        """Callback for when a device is detected."""
        device_info = {
            'name': device.name or 'Unknown',
            'address': device.address,
            'rssi': device.rssi,
            'metadata': device.metadata,
            'advertisement_data': advertisement_data
        }
        
        # Update or add device to the list
        existing_index = next((i for i, d in enumerate(self._devices) 
                              if d['address'] == device.address), None)
        
        if existing_index is not None:
            self._devices[existing_index] = device_info
        else:
            self._devices.append(device_info)