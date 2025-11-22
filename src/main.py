"""
Main entry point for the ZLock application.
"""

import asyncio
import logging
import signal
import sys
from typing import Optional

from .config import ConfigManager
from .ble import BLEScannerInterface
from .lock import LockManagerInterface
from .tray import SystemTrayApp


class ZLockApp:
    """Main application class for ZLock."""
    
    def __init__(self):
        self.config = ConfigManager()
        self.logger = self._setup_logging()
        self.scanner: Optional[BLEScannerInterface] = None
        self.lock_manager: Optional[LockManagerInterface] = None
        self.tray_app: Optional[SystemTrayApp] = None
        self._running = False
    
    def _setup_logging(self) -> logging.Logger:
        """Setup application logging."""
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout),
                logging.FileHandler('zlock.log')
            ]
        )
        
        return logging.getLogger(__name__)
    
    async def initialize(self) -> None:
        """Initialize application components."""
        self.logger.info("Initializing ZLock application...")
        
        # Initialize components here
        # self.scanner = BLEScanner(self.config)
        # self.lock_manager = WindowsLockManager(self.config)
        # self.tray_app = SystemTrayApp(self.config, self.scanner, self.lock_manager)
        
        self.logger.info("ZLock application initialized successfully")
    
    async def start(self) -> None:
        """Start the application."""
        if self._running:
            return
        
        await self.initialize()
        self._running = True
        
        self.logger.info("Starting ZLock application...")
        
        # Start system tray if enabled
        if self.config.enable_tray:
            # await self.tray_app.start()
            pass
        
        # Start BLE scanning
        if self.scanner:
            # await self.scanner.start_scanning()
            pass
        
        self.logger.info("ZLock application started")
    
    async def stop(self) -> None:
        """Stop the application gracefully."""
        if not self._running:
            return
        
        self.logger.info("Stopping ZLock application...")
        
        self._running = False
        
        # Stop components
        if self.scanner:
            # await self.scanner.stop_scanning()
            pass
        
        if self.tray_app:
            # await self.tray_app.stop()
            pass
        
        self.logger.info("ZLock application stopped")
    
    def setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            asyncio.create_task(self.stop())
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)


async def main() -> None:
    """Main application entry point."""
    app = ZLockApp()
    app.setup_signal_handlers()
    
    try:
        await app.start()
        
        # Keep the application running
        while app._running:
            await asyncio.sleep(1)
    
    except KeyboardInterrupt:
        app.logger.info("Received keyboard interrupt")
    
    except Exception as e:
        app.logger.error(f"Unexpected error: {e}")
    
    finally:
        await app.stop()


if __name__ == "__main__":
    asyncio.run(main())