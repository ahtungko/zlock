# Development Guide

This guide provides comprehensive information for developers working on the ZLock project.

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- Windows 10/11 (for testing)
- Bluetooth adapter with BLE support

### Development Environment Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-org/zlock.git
   cd zlock
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install Dependencies**
   ```bash
   # Install development dependencies
   pip install -r requirements-dev.txt
   
   # Install package in development mode
   pip install -e .
   ```

4. **Set Up Pre-commit Hooks**
   ```bash
   pre-commit install
   ```

5. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your development settings
   ```

## Project Architecture

### Core Components

1. **Main Application** (`src/main.py`)
   - Entry point and application lifecycle management
   - Async event loop setup and signal handling
   - Component initialization and coordination

2. **BLE Module** (`src/ble/`)
   - `scanner.py`: BLE device discovery using bleak
   - `rssi_handler.py`: RSSI signal processing and distance calculation
   - Abstract interfaces for testability and future extensions

3. **Lock Module** (`src/lock/`)
   - `windows_lock.py`: Windows API integration for system lock/unlock
   - `lock_manager.py`: High-level lock state management and business logic
   - Event-driven architecture for proximity-based actions

4. **Configuration Module** (`src/config/`)
   - `config.py`: Pydantic-based configuration models and loading
   - `settings.yaml`: Default configuration with environment variable overrides
   - Type-safe configuration with validation

5. **System Tray Module** (`src/tray/`)
   - `system_tray.py`: System tray interface using pystray
   - User interaction and status display

### Design Patterns

- **Interface Segregation**: Abstract interfaces for core components
- **Dependency Injection**: Configuration and components injected via constructors
- **Event-Driven Architecture**: Lock state changes trigger events
- **Observer Pattern**: System tray and other components observe lock state
- **Strategy Pattern**: Different RSSI calculation strategies can be implemented

## Development Workflow

### Code Style and Quality

We use several tools to maintain code quality:

1. **Black** - Code formatting
   ```bash
   black src/ tests/
   ```

2. **Flake8** - Linting
   ```bash
   flake8 src/ tests/
   ```

3. **MyPy** - Type checking
   ```bash
   mypy src/
   ```

4. **Pre-commit** - Automatic checks
   ```bash
   pre-commit run --all-files
   ```

### Testing

#### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_ble.py

# Run with verbose output
pytest -v

# Run only fast tests
pytest -m "not slow"
```

#### Writing Tests

- Use `pytest` and `pytest-asyncio` for async tests
- Mock external dependencies (Windows API, Bluetooth hardware)
- Follow the Arrange-Act-Assert pattern
- Test both success and failure cases
- Use descriptive test names

Example test structure:
```python
class TestBLEScanner:
    @pytest.fixture
    def mock_config(self):
        return Mock()
    
    @pytest.fixture
    def scanner(self, mock_config):
        return BLEScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_start_scanning(self, scanner):
        # Arrange
        scanner.scanner = AsyncMock()
        
        # Act
        await scanner.start_scanning()
        
        # Assert
        assert scanner._scanning is True
```

### Branch Strategy

- `main` - Stable, production-ready code
- `develop` - Integration branch for features
- `feature/*` - Feature development branches
- `hotfix/*` - Critical fixes for production

### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/) format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Build process or auxiliary tool changes

Examples:
```
feat(ble): add device filtering by MAC address

fix(lock): handle Windows API permission errors

docs(readme): update installation instructions
```

## Configuration Management

### Configuration Hierarchy

1. Default values in Pydantic models
2. `settings.yaml` file
3. Environment variables (highest priority)

### Adding New Configuration

1. Add field to appropriate Pydantic model in `src/config/config.py`
2. Add default value to `src/config/settings.yaml`
3. Add environment variable override in `_get_env_overrides()`
4. Update documentation

Example:
```python
# In Pydantic model
class BluetoothConfig(BaseModel):
    new_setting: str = Field(default="default_value", description="Description")

# In settings.yaml
bluetooth:
  new_setting: "yaml_value"

# In ConfigManager._get_env_overrides()
if os.getenv('NEW_SETTING'):
    overrides.setdefault('bluetooth', {})['new_setting'] = os.getenv('NEW_SETTING')
```

## Debugging

### Logging

- Configure log level in settings or via `LOG_LEVEL` environment variable
- Logs are written to both console and `zlock.log` file
- Use structured logging with appropriate log levels

### Common Debugging Scenarios

1. **BLE Issues**
   ```python
   import logging
   logger = logging.getLogger('bleak')
   logger.setLevel(logging.DEBUG)
   ```

2. **Windows API Issues**
   - Check Windows Event Viewer for system-level errors
   - Verify application has necessary permissions
   - Test Windows API calls in isolation

3. **Configuration Issues**
   - Use `ConfigManager.config` to inspect loaded configuration
   - Check environment variable overrides
   - Validate YAML syntax

### Development Tools

1. **IDE Configuration**
   - Configure Python interpreter to use virtual environment
   - Enable type checking and linting integrations
   - Set up test discovery and run configurations

2. **Debugging Async Code**
   - Use `await` statements in debug console
   - Enable asyncio debugging:
     ```python
     import asyncio
     asyncio.get_event_loop().set_debug(True)
     ```

## Performance Considerations

### BLE Scanning

- Limit scan frequency to balance responsiveness and battery usage
- Use RSSI smoothing to reduce false positives
- Implement device filtering to focus on trusted devices

### Memory Usage

- Use weak references for device objects to prevent memory leaks
- Limit the number of stored device records
- Clean up old device data periodically

### CPU Usage

- Use async/await for I/O operations
- Implement exponential backoff for retry operations
- Batch operations where possible

## Security Considerations

### Windows API Access

- Run with minimum required privileges
- Validate all inputs before Windows API calls
- Handle permission errors gracefully

### Bluetooth Security

- Validate MAC address format
- Use encrypted connections where available
- Implement device authentication

### Configuration Security

- Don't log sensitive configuration values
- Validate configuration ranges and formats
- Use secure defaults

## Release Process

1. **Version Bump**
   - Update version in `src/__init__.py`, `setup.py`, and `pyproject.toml`
   - Update CHANGELOG.md

2. **Quality Checks**
   ```bash
   # Run full test suite
   pytest --cov=src
   
   # Run all quality checks
   pre-commit run --all-files
   
   # Type checking
   mypy src/
   ```

3. **Build Package**
   ```bash
   python -m build
   ```

4. **Testing**
   - Test installation from built package
   - Test on clean Windows environment
   - Verify all functionality

5. **Release**
   - Create Git tag
   - Upload to PyPI
   - Create GitHub release

## Contributing Guidelines

### Before Contributing

1. Read this development guide
2. Set up development environment
3. Run existing tests to ensure everything works
4. Create an issue for your planned contribution

### Making Changes

1. Create feature branch from `develop`
2. Make changes with appropriate tests
3. Ensure all tests pass and code quality checks succeed
4. Update documentation as needed
5. Submit pull request with clear description

### Code Review Process

- All changes require code review
- Automated checks must pass
- At least one approval from maintainers
- Address all review feedback before merge

## Troubleshooting Development Issues

### Common Problems

1. **Import Errors**
   - Ensure virtual environment is activated
   - Run `pip install -e .` to install in development mode
   - Check PYTHONPATH if necessary

2. **Test Failures**
   - Check test isolation and mocking
   - Verify test data setup
   - Run tests with `-s` flag to see print statements

3. **Type Checking Errors**
   - Add type hints where missing
   - Use `# type: ignore` sparingly with explanations
   - Update mypy configuration if needed

4. **Windows API Issues**
   - Run as administrator if necessary
   - Check Windows version compatibility
   - Verify pywin32 installation

### Getting Help

1. Check existing issues and documentation
2. Ask questions in GitHub Discussions
3. Create detailed bug reports with:
   - Windows version
   - Python version
   - Steps to reproduce
   - Error messages and logs
   - Configuration used

## Resources

### Documentation

- [Python 3.9+ Documentation](https://docs.python.org/3/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [bleak Documentation](https://bleak.readthedocs.io/)
- [pystray Documentation](https://pystray.readthedocs.io/)

### Tools

- [Black Code Formatter](https://black.readthedocs.io/)
- [Flake8 Linter](https://flake8.pycqa.org/)
- [MyPy Type Checker](https://mypy.readthedocs.io/)
- [pytest Testing Framework](https://docs.pytest.org/)

### Windows Development

- [Windows API Documentation](https://docs.microsoft.com/en-us/windows/win32/api/)
- [pywin32 Documentation](https://github.com/mhammond/pywin32)
- [Windows Development Best Practices](https://docs.microsoft.com/en-us/windows/win32/apiindex/windows-api-list)