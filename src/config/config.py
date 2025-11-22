"""
Configuration management for ZLock using Pydantic models.
"""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional

import yaml
from pydantic import BaseModel, Field, validator


class BluetoothConfig(BaseModel):
    """Bluetooth scanning configuration."""
    scan_interval: int = Field(default=5, description="Scanning interval in seconds")
    scan_timeout: int = Field(default=10, description="Scanning timeout in seconds")
    adapter_name: Optional[str] = Field(default=None, description="Specific Bluetooth adapter to use")


class RSSIConfig(BaseModel):
    """RSSI distance threshold configuration."""
    unlock_threshold: int = Field(default=-60, description="RSSI threshold for unlocking (dBm)")
    lock_threshold: int = Field(default=-75, description="RSSI threshold for locking (dBm)")
    smoothing_factor: float = Field(default=0.3, description="RSSI smoothing factor (0-1)")
    
    @validator('unlock_threshold')
    def unlock_must_be_stronger(cls, v, values):
        if 'lock_threshold' in values and v > values['lock_threshold']:
            raise ValueError('Unlock threshold must be stronger (lower dBm) than lock threshold')
        return v
    
    @validator('smoothing_factor')
    def smoothing_factor_range(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Smoothing factor must be between 0 and 1')
        return v


class DeviceConfig(BaseModel):
    """Trusted device configuration."""
    name: str = Field(..., description="Device name")
    mac_address: str = Field(..., description="Device MAC address")
    enabled: bool = Field(default=True, description="Whether this device is enabled")
    
    @validator('mac_address')
    def validate_mac(cls, v):
        import re
        if not re.match(r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$', v):
            raise ValueError('Invalid MAC address format')
        return v.upper()


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field(default="INFO", description="Log level")
    file_path: str = Field(default="zlock.log", description="Log file path")
    max_size_mb: int = Field(default=10, description="Maximum log file size in MB")
    backup_count: int = Field(default=3, description="Number of backup log files")
    
    @validator('level')
    def valid_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'Log level must be one of: {valid_levels}')
        return v.upper()


class Config(BaseModel):
    """Main configuration model."""
    bluetooth: BluetoothConfig = Field(default_factory=BluetoothConfig)
    rssi: RSSIConfig = Field(default_factory=RSSIConfig)
    devices: List[DeviceConfig] = Field(default_factory=list, description="List of trusted devices")
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    enable_tray: bool = Field(default=True, description="Enable system tray")


class ConfigManager:
    """Configuration manager that handles loading and validation."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or self._get_default_config_path()
        self._config: Optional[Config] = None
        self._load_config()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        # Try to find settings.yaml in various locations
        possible_paths = [
            Path.cwd() / "settings.yaml",
            Path(__file__).parent / "settings.yaml",
            Path.home() / ".zlock" / "settings.yaml"
        ]
        
        for path in possible_paths:
            if path.exists():
                return str(path)
        
        # Default to the one next to this file
        return str(Path(__file__).parent / "settings.yaml")
    
    def _load_config(self) -> None:
        """Load configuration from file and environment variables."""
        config_data = {}
        
        # Load from YAML file if it exists
        if Path(self.config_path).exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = yaml.safe_load(f) or {}
            except Exception as e:
                print(f"Error loading configuration from {self.config_path}: {e}")
        
        # Override with environment variables
        env_overrides = self._get_env_overrides()
        self._merge_config(config_data, env_overrides)
        
        # Create configuration object
        try:
            self._config = Config(**config_data)
        except Exception as e:
            print(f"Error validating configuration: {e}")
            print("Using default configuration...")
            self._config = Config()
    
    def _get_env_overrides(self) -> Dict[str, Any]:
        """Get configuration overrides from environment variables."""
        overrides = {}
        
        # Bluetooth settings
        if os.getenv('SCAN_INTERVAL'):
            overrides.setdefault('bluetooth', {})['scan_interval'] = int(os.getenv('SCAN_INTERVAL'))
        if os.getenv('SCAN_TIMEOUT'):
            overrides.setdefault('bluetooth', {})['scan_timeout'] = int(os.getenv('SCAN_TIMEOUT'))
        
        # RSSI settings
        if os.getenv('RSSI_UNLOCK_THRESHOLD'):
            overrides.setdefault('rssi', {})['unlock_threshold'] = int(os.getenv('RSSI_UNLOCK_THRESHOLD'))
        if os.getenv('RSSI_LOCK_THRESHOLD'):
            overrides.setdefault('rssi', {})['lock_threshold'] = int(os.getenv('RSSI_LOCK_THRESHOLD'))
        
        # Logging settings
        if os.getenv('LOG_LEVEL'):
            overrides.setdefault('logging', {})['level'] = os.getenv('LOG_LEVEL')
        
        # General settings
        if os.getenv('ENABLE_TRAY'):
            overrides['enable_tray'] = os.getenv('ENABLE_TRAY').lower() in ('true', '1', 'yes')
        
        return overrides
    
    def _merge_config(self, base: Dict[str, Any], updates: Dict[str, Any]) -> None:
        """Recursively merge configuration dictionaries."""
        for key, value in updates.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    @property
    def config(self) -> Config:
        """Get the configuration object."""
        return self._config
    
    # Convenience properties for common settings
    @property
    def scan_interval(self) -> int:
        return self.config.bluetooth.scan_interval
    
    @property
    def unlock_threshold(self) -> int:
        return self.config.rssi.unlock_threshold
    
    @property
    def lock_threshold(self) -> int:
        return self.config.rssi.lock_threshold
    
    @property
    def log_level(self) -> str:
        return self.config.logging.level
    
    @property
    def enable_tray(self) -> bool:
        return self.config.enable_tray
    
    @property
    def trusted_devices(self) -> List[DeviceConfig]:
        return self.config.devices