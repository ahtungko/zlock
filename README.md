# ZLock

ZLock is a Bluetooth proximity unlock system for Windows that automatically locks and unlocks your computer based on the proximity of your trusted Bluetooth devices.

## Features

- **Automatic Lock/Unlock**: Automatically locks your Windows PC when you walk away and unlocks it when you return
- **Bluetooth Low Energy (BLE) Support**: Uses modern BLE technology for efficient device scanning
- **Configurable Distance Thresholds**: Fine-tune the unlock/lock distance based on your environment
- **System Tray Integration**: Easy control and status monitoring through the system tray
- **Multiple Device Support**: Add multiple trusted devices (phones, watches, etc.)
- **Secure Design**: Built with security best practices in mind

## System Requirements

- **Operating System**: Windows 10 or Windows 11
- **Python**: Python 3.9 or higher
- **Bluetooth**: Bluetooth 4.0+ with BLE support
- **Hardware**: Windows-compatible computer with Bluetooth adapter

## Installation

### Option 1: Install from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/your-org/zlock.git
   cd zlock
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # or
   source venv/bin/activate  # On Linux/Mac
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install in development mode:
   ```bash
   pip install -e .
   ```

### Option 2: Install from PyPI (when published)

```bash
pip install zlock
```

## Quick Start

1. **Configure Your Devices**: Edit `src/config/settings.yaml` to add your trusted Bluetooth devices:
   ```yaml
   devices:
     - name: "My Phone"
       mac_address: "AA:BB:CC:DD:EE:FF"
       enabled: true
   ```

2. **Configure Environment Variables** (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your preferred settings
   ```

3. **Run ZLock**:
   ```bash
   python -m src.main
   ```
   
   Or using the installed command:
   ```bash
   zlock
   ```

4. **System Tray**: ZLock will appear in your system tray, allowing you to:
   - View current status
   - Manually lock/unlock
   - Access settings
   - Exit the application

## Configuration

### Settings File

The main configuration is stored in `src/config/settings.yaml`:

```yaml
# Bluetooth scanning configuration
bluetooth:
  scan_interval: 5          # How often to scan (seconds)
  scan_timeout: 10          # Scan duration (seconds)

# RSSI distance thresholds
rssi:
  unlock_threshold: -60      # Signal strength for unlocking (dBm)
  lock_threshold: -75        # Signal strength for locking (dBm)
  smoothing_factor: 0.3      # RSSI smoothing (0-1)

# Trusted devices
devices:
  - name: "Device Name"
    mac_address: "AA:BB:CC:DD:EE:FF"
    enabled: true

# Logging
logging:
  level: "INFO"
  file_path: "zlock.log"

# General settings
enable_tray: true           # Show system tray icon
```

### Environment Variables

You can override configuration using environment variables:

```bash
LOG_LEVEL=DEBUG
SCAN_INTERVAL=3
RSSI_UNLOCK_THRESHOLD=-65
RSSI_LOCK_THRESHOLD=-80
ENABLE_TRAY=true
```

## Project Structure

```
zlock/
├── src/
│   ├── main.py                 # Application entry point
│   ├── ble/                    # Bluetooth scanning functionality
│   │   ├── scanner.py          # BLE device scanner
│   │   └── rssi_handler.py     # RSSI signal processing
│   ├── lock/                   # Windows lock/unlock functionality
│   │   ├── windows_lock.py     # Windows API integration
│   │   └── lock_manager.py     # Lock state management
│   ├── config/                 # Configuration management
│   │   ├── config.py           # Configuration models and loading
│   │   └── settings.yaml       # Default configuration
│   └── tray/                   # System tray interface
│       └── system_tray.py      # System tray application
├── tests/                      # Test suite
├── requirements.txt            # Runtime dependencies
├── requirements-dev.txt        # Development dependencies
├── setup.py                   # Package configuration
├── pyproject.toml             # Modern Python project config
└── README.md                  # This file
```

## Development

### Setting Up Development Environment

1. Clone the repository and create a virtual environment as described in installation.

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

3. Install pre-commit hooks:
   ```bash
   pre-commit install
   ```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_ble.py
```

### Code Quality Tools

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Troubleshooting

### Common Issues

1. **Bluetooth Not Found**: Ensure your Bluetooth adapter is enabled and supports BLE.
2. **Device Not Detected**: Check that your device is discoverable and not connected to another system.
3. **Permission Issues**: Run ZLock as administrator if you encounter permission errors.
4. **Distance Thresholds**: Adjust RSSI thresholds based on your environment and signal strength.

### Logs

Check `zlock.log` for detailed error messages and debugging information.

## Security Considerations

- ZLock requires Windows API access to lock/unlock your system
- Ensure your trusted devices are secure and properly paired
- Consider using strong authentication on your Bluetooth devices
- Regularly review your trusted device list

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

Please read [DEVELOPMENT.md](DEVELOPMENT.md) for detailed development guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/your-org/zlock/issues)
- **Documentation**: [ZLock Documentation](https://zlock.readthedocs.io/)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/zlock/discussions)

## Acknowledgments

- [bleak](https://github.com/hbldh/bleak) - Bluetooth Low Energy platform library
- [pystray](https://github.com/moses-palmer/pystray) - System tray library
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation library